"""Requisito 2 — análise e relatório: figuras intermediárias, métricas e espectros.

Não altera os sinais; só mede e desenha. Gera:

- ``intermediarias/<sinal>/``: uma imagem por etapa do pipeline (01 a 09);
- ``figuras_relatorio/``: comparativos entre os 3 sinais (ROIs, formas de
  onda, FFT, espectrogramas);
- ``metricas_reconstrucao.json``: métricas geométricas, temporais e espectrais
  (esquema em :class:`MetricasSinal`).

As faixas de frequência seguem o artigo de referência (Tomas et al., 2011):
o sopro de Still é um tom de banda estreita em 90–170 Hz, e o sopro de VSD
tem energia de banda larga acima de 170 Hz.
"""

import json
from pathlib import Path
from typing import TypedDict

import matplotlib

matplotlib.use("Agg")  # Backend sem janela: gera arquivos mesmo sem display.
import matplotlib.pyplot as plt  # noqa: E402  (precisa vir depois do matplotlib.use)
import numpy as np
from matplotlib.figure import Figure
from scipy.signal import spectrogram

from .extracao_audio import SinalReconstruido
from .imagem import ManipuladorImagem

# ----------------------------------------------------------------------
# Constantes de análise
# ----------------------------------------------------------------------
# Somado ao denominador das frações de energia para nunca dividir por zero.
EPS_ENERGIA = 1e-12
# Frequência mínima na busca do pico: ignora as componentes de baixíssima
# frequência (variações lentas da forma de onda), para que o pico reflita o
# conteúdo tonal do sinal.
FREQ_MIN_PICO_CICLO_HZ = 30.0
FREQ_MIN_PICO_SISTOLE_HZ = 40.0

# Bandas (Hz) usadas nas frações de energia.
BANDA_BAIXA = (10.0, 80.0)    # Baixas frequências
BANDA_STILL = (90.0, 170.0)   # Tom musical de Still
BANDA_VSD = (170.0, 500.0)    # Sopro de banda larga do VSD

# Visualização
DPI_FIGURAS = 160
FREQ_MAX_PLOT_HZ = 600.0
COR_PADRAO = "#1d4ed8"
COR_DIAG_CURVA = [25, 65, 210]     # Azul: pixels mantidos como curva
COR_DIAG_TEXTO = [220, 38, 38]     # Vermelho: pixels removidos como texto

# Espectrograma (STFT): janela de 160 amostras = 32 ms a 5 kHz, com 90% de
# sobreposição para um eixo de tempo suave.
STFT_NPERSEG = 160
STFT_NOVERLAP = 144
STFT_NFFT = 512
STFT_FAIXA_DINAMICA_DB = 45.0


def _limitar(valor: int, minimo: int, maximo: int) -> int:
    """Prende ``valor`` no intervalo ``[minimo, maximo]``."""
    return max(minimo, min(valor, maximo))


class MetricasSinal(TypedDict):
    """Esquema de uma entrada de ``metricas_reconstrucao.json`` (uma por sinal)."""

    # Identificação e geometria
    nome: str
    rotulo: str
    intervalo_tempo_s: list[float]
    duracao_s: float
    largura_plot_px: int
    altura_plot_px: int
    n_intervalos_grade: int
    dx_grade_px: float
    y_zero_px: float
    px_por_100pct: float
    pixels_curva: int
    pixels_textos_removidos: int
    colunas_interpoladas: list[int]
    taxa_aderencia_mascara_pct: float
    # Áudio
    fs_hz: int
    n_amostras_wav: int
    amplitude_min_pct: float
    amplitude_max_pct: float
    # Ciclo completo
    rms_ciclo_pct: float
    rms_sistole_pct: float
    zcr_ciclo_hz: float
    zcr_sistole_hz: float
    freq_pico_ciclo_hz: float
    centroide_espectral_ciclo_hz: float
    energia_ciclo_10_80hz_pct: float
    energia_ciclo_90_170hz_pct: float
    energia_ciclo_170_500hz_pct: float
    # Janela sistólica
    janela_sistole_s: list[float]
    freq_pico_sistole_hz: float
    centroide_espectral_sistole_hz: float
    energia_sistole_10_80hz_pct: float
    energia_sistole_90_170hz_pct: float
    energia_sistole_170_500hz_pct: float
    # PCM
    pcm_min: int
    pcm_max: int
    dc_offset_pcm: float


class AnalisadorAudio:
    """Gera imagens intermediárias do pipeline, métricas quantitativas e análises espectrais."""

    # Janelas aproximadas da sístole (entre fim de S1 e início de S2) em segundos relativos ao gráfico.
    # É nesse trecho que os 3 casos diferem: silêncio (Normal), tom de 90–170 Hz
    # (Still) e sopro de banda larga (VSD).
    JANELA_SISTOLE_S = {
        "normal": (0.160, 0.355),
        "still": (0.165, 0.345),
        "vsd": (0.115, 0.355),
    }

    CORES_SINAIS = {
        "normal": "#1d4ed8",
        "still": "#0f766e",
        "vsd": "#b91c1c",
    }

    # ==================================================================
    # Utilitários de processamento de sinal
    # ==================================================================
    @staticmethod
    def _espectro_fft(sinal: np.ndarray, fs: float) -> tuple[np.ndarray, np.ndarray]:
        """Espectro de amplitude unilateral com janela de Hann.

        Normalizado para que uma senoide de amplitude A apareça com pico ≈ A
        (e um nível DC de valor A apareça como A no bin 0), independente do
        tamanho do sinal.

        Returns:
            ``(frequencias_hz, magnitude)``. Arrays vazios se o sinal for vazio.
        """
        n = len(sinal)
        if n == 0:
            return np.array([], dtype=np.float64), np.array([], dtype=np.float64)
        janela = np.hanning(n)
        soma_janela = float(np.sum(janela))
        freqs = np.fft.rfftfreq(n, d=1.0 / fs)
        # np.hanning(1) == [0]: janela degenerada, sem energia.
        if soma_janela <= 0.0:
            return freqs, np.zeros_like(freqs)
        # Fator 2: a rfft guarda só metade do espectro; dividir pela soma da
        # janela compensa a atenuação que ela introduz.
        espectro = np.abs(np.fft.rfft(sinal * janela)) * (2.0 / soma_janela)
        # Bins DC (k=0) e Nyquist (quando n é par) não têm par conjugado -> metade do ganho.
        espectro[0] *= 0.5
        if n % 2 == 0:
            espectro[-1] *= 0.5
        return freqs, espectro

    @staticmethod
    def _contar_cruzamentos_zero(sinal: np.ndarray) -> int:
        """Conta trocas reais de sinal, ignorando amostras exatamente iguais a zero.

        Ex.: ``[-1, 0, -1]`` não cruza zero (só encosta), então retorna 0.
        """
        nao_zero = np.asarray(sinal, dtype=np.float64)
        nao_zero = nao_zero[nao_zero != 0.0]
        if len(nao_zero) < 2:
            return 0
        return int(np.sum(np.diff(np.signbit(nao_zero))))

    @staticmethod
    def _freq_pico(freqs: np.ndarray, mag: np.ndarray, f_min: float) -> float:
        """Frequência de maior magnitude a partir de ``f_min``; 0.0 se não houver energia."""
        if len(freqs) == 0:
            return 0.0
        acima_do_minimo = freqs >= f_min
        if not np.any(acima_do_minimo):
            return 0.0

        freqs_candidatas = freqs[acima_do_minimo]
        mag_candidatas = mag[acima_do_minimo]
        if float(np.max(mag_candidatas)) <= 1e-12:
            return 0.0  # Espectro todo nulo: não há pico de verdade.

        indice_do_pico = int(np.argmax(mag_candidatas))
        return float(freqs_candidatas[indice_do_pico])

    @staticmethod
    def _centroide_espectral(freqs: np.ndarray, energia: np.ndarray, energia_total: float) -> float:
        """Média das frequências ponderada pela energia (o "centro de massa" do espectro)."""
        if len(freqs) == 0:
            return 0.0
        return float(np.sum(freqs * energia) / energia_total)

    @staticmethod
    def _rms_pct(sinal: np.ndarray) -> float:
        """Valor RMS (raiz da média dos quadrados) em % do fundo de escala; 0.0 se vazio."""
        if len(sinal) == 0:
            return 0.0
        return float(np.sqrt(np.mean(sinal**2)) * 100.0)

    @classmethod
    def _zcr_hz(cls, sinal: np.ndarray, duracao_s: float) -> float:
        """Taxa de cruzamentos por zero, em Hz.

        Uma senoide de f Hz cruza o zero 2f vezes por segundo, daí a divisão por 2.
        """
        if duracao_s <= 0.0:
            return 0.0
        return float(cls._contar_cruzamentos_zero(sinal) / (2.0 * duracao_s))

    @staticmethod
    def _fracao_banda(
        freqs: np.ndarray, energia: np.ndarray, banda: tuple[float, float], energia_total: float
    ) -> float:
        """Percentual da energia total contida em ``[f_min, f_max)``."""
        if len(freqs) == 0:
            return 0.0
        f_min, f_max = banda
        mascara = (freqs >= f_min) & (freqs < f_max)
        return float(np.sum(energia[mascara]) / energia_total * 100.0)

    def _janela_sistole(self, resultado: SinalReconstruido) -> tuple[float, float]:
        """Janela sistólica ``(t0, t1)`` em s; sinais desconhecidos usam o trecho inteiro."""
        return self.JANELA_SISTOLE_S.get(resultado.roi.nome, (0.0, resultado.roi.duracao_s))

    def _recortar_sistole(self, resultado: SinalReconstruido) -> np.ndarray:
        """Trecho de ``sinal_5khz_fisico`` dentro da janela sistólica.

        Os índices são limitados a ``[0, len(sinal)]`` e o fim nunca fica antes
        do início, então uma janela fora do sinal devolve um array vazio em vez
        de quebrar.
        """
        sinal = resultado.sinal_5khz_fisico
        fs = resultado.fs
        t_inicio, t_fim = self._janela_sistole(resultado)

        # Segundos -> índice de amostra (amostra n acontece em n / fs segundos).
        amostra_inicio = int(round(t_inicio * fs))
        amostra_fim = int(round(t_fim * fs))

        inicio = _limitar(amostra_inicio, 0, len(sinal))
        fim = _limitar(amostra_fim, inicio, len(sinal))
        return sinal[inicio:fim]

    # ==================================================================
    # Métricas
    # ==================================================================
    def calcular_metricas(self, resultado: SinalReconstruido) -> MetricasSinal:
        """Calcula métricas temporais e espectrais do ciclo completo e da janela sistólica.

        - RMS: intensidade média (em % do fundo de escala do gráfico).
        - ZCR (taxa de cruzamentos por zero, em Hz): estimativa grosseira da
          frequência dominante; sopros elevam a ZCR.
        - Pico e centroide espectral: onde está a energia no eixo de frequência.
        - Frações de energia por banda: assinatura de cada patologia.
        """
        roi = resultado.roi
        fs = resultado.fs
        sinal = resultado.sinal_5khz_fisico

        # --- Ciclo completo ---------------------------------------------
        freqs_ciclo, mag_ciclo = self._espectro_fft(sinal, fs)
        energia_ciclo = mag_ciclo**2
        energia_total_ciclo = float(np.sum(energia_ciclo)) + EPS_ENERGIA
        duracao_ciclo_s = max(float(roi.duracao_s), 1e-12)

        # --- Sístole isolada (onde ocorrem o silêncio Normal, o sopro de Still e o sopro VSD) ---
        janela_sistole = self._janela_sistole(resultado)
        sistole = self._recortar_sistole(resultado)
        duracao_sistole_s = len(sistole) / float(fs)
        freqs_sistole, mag_sistole = self._espectro_fft(sistole, fs)
        energia_sistole = mag_sistole**2
        energia_total_sistole = float(np.sum(energia_sistole)) + EPS_ENERGIA

        def pct_banda_ciclo(banda: tuple[float, float]) -> float:
            return round(self._fracao_banda(freqs_ciclo, energia_ciclo, banda, energia_total_ciclo), 2)

        def pct_banda_sistole(banda: tuple[float, float]) -> float:
            return round(self._fracao_banda(freqs_sistole, energia_sistole, banda, energia_total_sistole), 2)

        freq_pico_ciclo = self._freq_pico(freqs_ciclo, mag_ciclo, FREQ_MIN_PICO_CICLO_HZ)
        freq_pico_sistole = self._freq_pico(freqs_sistole, mag_sistole, FREQ_MIN_PICO_SISTOLE_HZ)
        centroide_ciclo = self._centroide_espectral(freqs_ciclo, energia_ciclo, energia_total_ciclo)
        centroide_sistole = self._centroide_espectral(freqs_sistole, energia_sistole, energia_total_sistole)

        # A ordem das chaves define a ordem no JSON.
        return {
            "nome": roi.nome,
            "rotulo": roi.rotulo,
            "intervalo_tempo_s": [roi.t_inicio, roi.t_fim],
            "duracao_s": round(roi.duracao_s, 4),
            "largura_plot_px": int(roi.roi_plot.shape[1]),
            "altura_plot_px": int(roi.roi_plot.shape[0]),
            "n_intervalos_grade": int(roi.n_intervalos_tempo),
            "dx_grade_px": round(roi.dx_grade, 2),
            "y_zero_px": round(roi.y_zero, 2),
            "px_por_100pct": round(roi.px_por_100pct, 2),
            "pixels_curva": int(roi.mascara_curva.sum()),
            "pixels_textos_removidos": int(roi.mascara_textos_removidos.sum()),
            "colunas_interpoladas": [int(c) for c in resultado.colunas_interpoladas],
            "taxa_aderencia_mascara_pct": round(resultado.taxa_aderencia_mascara * 100.0, 2),
            "fs_hz": int(fs),
            "n_amostras_wav": int(len(resultado.pcm_int16)),
            "amplitude_min_pct": round(float(resultado.sinal_percentual.min() * 100.0), 2),
            "amplitude_max_pct": round(float(resultado.sinal_percentual.max() * 100.0), 2),
            "rms_ciclo_pct": round(self._rms_pct(sinal), 2),
            "rms_sistole_pct": round(self._rms_pct(sistole), 2),
            "zcr_ciclo_hz": round(self._zcr_hz(sinal, duracao_ciclo_s), 1),
            "zcr_sistole_hz": round(self._zcr_hz(sistole, duracao_sistole_s), 1),
            "freq_pico_ciclo_hz": round(freq_pico_ciclo, 1),
            "centroide_espectral_ciclo_hz": round(centroide_ciclo, 1),
            "energia_ciclo_10_80hz_pct": pct_banda_ciclo(BANDA_BAIXA),
            "energia_ciclo_90_170hz_pct": pct_banda_ciclo(BANDA_STILL),
            "energia_ciclo_170_500hz_pct": pct_banda_ciclo(BANDA_VSD),
            "janela_sistole_s": list(janela_sistole),
            "freq_pico_sistole_hz": round(freq_pico_sistole, 1),
            "centroide_espectral_sistole_hz": round(centroide_sistole, 1),
            "energia_sistole_10_80hz_pct": pct_banda_sistole(BANDA_BAIXA),
            "energia_sistole_90_170hz_pct": pct_banda_sistole(BANDA_STILL),
            "energia_sistole_170_500hz_pct": pct_banda_sistole(BANDA_VSD),
            "pcm_min": int(resultado.pcm_int16.min()),
            "pcm_max": int(resultado.pcm_int16.max()),
            "dc_offset_pcm": round(float(np.mean(resultado.pcm_int16)), 4),
        }

    # ==================================================================
    # Utilitários de visualização
    # ==================================================================
    def _cor(self, nome: str) -> str:
        """Cor fixa de cada sinal, para ser reconhecível em todas as figuras."""
        return self.CORES_SINAIS.get(nome, COR_PADRAO)

    @staticmethod
    def _imagem_diagnostico_textos(resultado: SinalReconstruido) -> np.ndarray:
        """RGB branco com a curva mantida em azul e os textos removidos em vermelho."""
        roi = resultado.roi
        diag_rgb = np.full_like(roi.roi_plot, 255, dtype=np.uint8)
        diag_rgb[roi.mascara_curva] = COR_DIAG_CURVA
        diag_rgb[roi.mascara_textos_removidos] = COR_DIAG_TEXTO
        return diag_rgb

    @staticmethod
    def _salvar_figura(fig: Figure, caminho: str | Path) -> None:
        """Grava a figura (criando a pasta) e libera a memória do matplotlib."""
        Path(caminho).parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(caminho, dpi=DPI_FIGURAS)
        plt.close(fig)

    # ==================================================================
    # Figuras por sinal (intermediárias)
    # ==================================================================
    def salvar_intermediarias(self, resultado: SinalReconstruido, dir_saida: str | Path) -> Path:
        """Salva as imagens de cada etapa de um sinal em ``intermediarias/<nome>/``.

        Returns:
            A pasta criada.
        """
        roi = resultado.roi
        pasta = Path(dir_saida) / "intermediarias" / roi.nome
        pasta.mkdir(parents=True, exist_ok=True)

        # Etapa 1: ROI original do painel e área útil do gráfico.
        ManipuladorImagem.salvar(roi.roi_painel, pasta / "01_roi_painel.png", modo="clip")
        ManipuladorImagem.salvar(roi.roi_plot, pasta / "02_roi_plot.png", modo="clip")

        # Etapa 2a: remoção de grade e eixos por proeminência azul (textos azuis ainda visíveis).
        ManipuladorImagem.salvar(roi.mapa_azul, pasta / "03_sem_grid_eixos.png", modo="abs_norm")

        # Etapa 2b: diagnóstico visual da remoção de textos (curva em azul, textos removidos em vermelho).
        ManipuladorImagem.salvar(
            self._imagem_diagnostico_textos(resultado), pasta / "04_mascara_curva_vs_textos.png", modo="clip"
        )

        # Etapa 2c: mapa limpo da curva (sem grade, eixos nem rótulos).
        ManipuladorImagem.salvar(roi.mapa_curva_limpa, pasta / "05_curva_limpa.png", modo="abs_norm")

        # Etapa 3: filtros espaciais do Requisito 1 sobre a curva limpa.
        ManipuladorImagem.salvar(resultado.mapa_suavizado, pasta / "06_gaussiano_req1.png", modo="abs_norm")
        ManipuladorImagem.salvar(resultado.sobel_magnitude, pasta / "07_sobel_magnitude_req1.png", modo="abs_norm")
        ManipuladorImagem.salvar(resultado.laplaciano, pasta / "08_laplaciano_req1.png", modo="abs_norm")

        # Etapa 4: sobreposição da curva 1D extraída sobre a ROI original + figura resumo do pipeline.
        self._plotar_pipeline_sinal(resultado, pasta / "09_pipeline_completo.png")
        return pasta

    def _plotar_pipeline_sinal(self, res: SinalReconstruido, caminho: str | Path) -> None:
        """Figura-resumo com 6 painéis empilhados, um por etapa do pipeline."""
        roi = res.roi
        fig, axes = plt.subplots(6, 1, figsize=(11, 13), constrained_layout=True)
        fig.suptitle(
            f"Pipeline Automatizado — {roi.rotulo} ({roi.t_inicio:.3f}–{roi.t_fim:.3f} s)",
            fontsize=13,
            fontweight="bold",
        )
        ax_roi, ax_azul, ax_textos, ax_sobel, ax_sobreposicao, ax_sinal = axes

        # 1. ROI recortada + linha de zero calibrada.
        ax_roi.imshow(roi.roi_plot)
        ax_roi.axhline(roi.y_zero, color="lime", lw=0.8, ls="--", alpha=0.8, label="y = 0 detectado")
        ax_roi.set_title("1. ROI segmentada automaticamente (com linha y = 0 calibrada)")
        ax_roi.legend(loc="upper right", fontsize=8)
        ax_roi.axis("off")

        # 2. Remoção de grade e eixos (proeminência azul).
        ax_azul.imshow(roi.mapa_azul, cmap="magma")
        ax_azul.set_title("2. Remoção de grade e eixos (proeminência azul — textos azuis ainda presentes)")
        ax_azul.axis("off")

        # 3. Remoção de textos azuis (componentes conexos).
        ax_textos.imshow(self._imagem_diagnostico_textos(res))
        ax_textos.set_title("3. Remoção de textos/rótulos por componentes conexos (azul = curva, vermelho = removido)")
        ax_textos.axis("off")

        # 4. Filtragem espacial do Requisito 1 (Gaussiano + Sobel).
        ax_sobel.imshow(res.sobel_magnitude, cmap="inferno")
        ax_sobel.set_title("4. Filtragem espacial do Requisito 1 (Gaussiano 3×3 + Magnitude de Sobel)")
        ax_sobel.axis("off")

        # 5. Sobreposição da curva 1D extraída sobre a ROI original.
        xs = np.arange(roi.roi_plot.shape[1])
        ax_sobreposicao.imshow(roi.roi_plot)
        ax_sobreposicao.plot(xs, res.y_extraido, color="#ef4444", lw=1.1, label="Curva 1D extraída")
        ax_sobreposicao.set_title(
            f"5. Validação visual: sobreposição da curva extraída (aderência à máscara: {res.taxa_aderencia_mascara * 100:.1f}%)"
        )
        ax_sobreposicao.legend(loc="upper right", fontsize=8)
        ax_sobreposicao.axis("off")

        # 6. Sinal 1D reamostrado, no tempo absoluto do áudio original.
        t_abs = roi.t_inicio + res.t_audio
        ax_sinal.plot(t_abs, res.sinal_5khz_fisico * 100.0, color=self._cor(roi.nome), lw=1.0)
        ax_sinal.axhline(0.0, color="#64748b", lw=0.7, ls=":")
        ax_sinal.set_xlim(roi.t_inicio, roi.t_fim)
        ax_sinal.set_ylim(-100, 100)
        ax_sinal.set_xlabel("Tempo (s)")
        ax_sinal.set_ylabel("Amplitude (%)")
        ax_sinal.set_title(f"6. Sinal reconstruído e reamostrado ({res.fs} Hz, {len(res.pcm_int16)} amostras, 16 bits PCM)")
        ax_sinal.grid(True, alpha=0.3)

        self._salvar_figura(fig, caminho)

    # ==================================================================
    # Figuras comparativas (os 3 sinais juntos)
    # ==================================================================
    def salvar_visao_geral_segmentacao(
        self, imagem_rgb: np.ndarray, resultados: list[SinalReconstruido], caminho: str | Path
    ) -> None:
        """Mostra Figure1.png original com as 3 ROIs detectadas automaticamente destacadas."""
        fig, ax = plt.subplots(figsize=(7.5, 9.2), constrained_layout=True)
        ax.imshow(imagem_rgb)
        for res in resultados:
            y0, y1, x0, x1 = res.roi.bbox_plot
            cor = self._cor(res.roi.nome)
            ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, edgecolor=cor, lw=2.2))
            ax.text(
                x0 + 6,
                y0 + 16,
                f"{res.roi.rotulo} [{x1 - x0 + 1}×{y1 - y0 + 1} px | {res.roi.duracao_s:.3f} s]",
                color="white",
                fontsize=8.5,
                fontweight="bold",
                bbox=dict(facecolor=cor, edgecolor="none", alpha=0.85, pad=2.5),
            )
        ax.set_title("Segmentação Automática das ROIs em Figure1.png (legenda inferior descartada)")
        ax.axis("off")
        self._salvar_figura(fig, caminho)

    def salvar_comparativo_formas_onda(self, resultados: list[SinalReconstruido], caminho: str | Path) -> None:
        """Formas de onda reconstruídas, uma por linha, com a janela sistólica destacada."""
        fig, axes = plt.subplots(3, 1, figsize=(11, 7.5), sharex=True, constrained_layout=True)
        fig.suptitle(
            "Comparativo das Formas de Onda Reconstruídas (fs = 5.000 Hz, 2.500 amostras)",
            fontsize=13,
            fontweight="bold",
        )

        for ax, res in zip(axes, resultados):
            cor = self._cor(res.roi.nome)
            t0, t1 = self._janela_sistole(res)
            ax.axvspan(t0, t1, color=cor, alpha=0.09, label=f"Janela sistólica ({t0:.3f}–{t1:.3f} s)")
            ax.plot(res.t_audio, res.sinal_5khz_fisico * 100.0, color=cor, lw=1.0)
            ax.axhline(0.0, color="#64748b", lw=0.7, ls=":")
            ax.set_ylim(-100, 100)
            ax.set_ylabel("Amplitude (%)")
            ax.set_title(
                f"{res.roi.rotulo} — Trecho original [{res.roi.t_inicio:.3f}, {res.roi.t_fim:.3f}] s | "
                f"Pico: [{res.sinal_percentual.min()*100:.1f}%, {res.sinal_percentual.max()*100:.1f}%]"
            )
            ax.grid(True, alpha=0.3)
            ax.legend(loc="upper right", fontsize=8.5)

        axes[-1].set_xlabel("Tempo relativo no trecho extraído (s)")
        axes[-1].set_xlim(0.0, max(r.roi.duracao_s for r in resultados))
        self._salvar_figura(fig, caminho)

    def salvar_analise_espectral(
        self, resultados: list[SinalReconstruido], caminho_fft: str | Path, caminho_spec: str | Path
    ) -> None:
        """Gera os comparativos de FFT (ciclo completo × sístole) e os espectrogramas STFT."""
        self._salvar_comparativo_fft(resultados, caminho_fft)
        self._salvar_espectrogramas(resultados, caminho_spec)

    def _salvar_comparativo_fft(self, resultados: list[SinalReconstruido], caminho: str | Path) -> None:
        """FFT lado a lado: ciclo completo (esquerda) e só a sístole (direita)."""
        fig, (ax_ciclo, ax_sistole) = plt.subplots(1, 2, figsize=(12.5, 4.8), constrained_layout=True)
        fig.suptitle("Análise Espectral (FFT) dos Sinais Reconstruídos (fs = 5.000 Hz)", fontsize=13, fontweight="bold")

        # Faixas de referência do artigo, desenhadas antes das curvas (ficam ao fundo).
        for ax in (ax_ciclo, ax_sistole):
            ax.axvspan(*BANDA_STILL, color="#0f766e", alpha=0.10, label="Faixa Still (90–170 Hz)")
            ax.axvspan(*BANDA_VSD, color="#b91c1c", alpha=0.06, label="Faixa alta VSD (170–500 Hz)")

        for res in resultados:
            cor = self._cor(res.roi.nome)
            freqs_ciclo, mag_ciclo = self._espectro_fft(res.sinal_5khz_fisico, res.fs)
            ax_ciclo.plot(freqs_ciclo, mag_ciclo, color=cor, lw=1.4, label=res.roi.rotulo)

            freqs_sistole, mag_sistole = self._espectro_fft(self._recortar_sistole(res), res.fs)
            ax_sistole.plot(freqs_sistole, mag_sistole, color=cor, lw=1.5, label=res.roi.rotulo)

        ax_ciclo.set_title("Ciclo Cardíaco Completo (0,500 s)")
        ax_sistole.set_title("Apenas Sístole (entre S1 e S2)")
        for ax in (ax_ciclo, ax_sistole):
            ax.set_xlim(0, FREQ_MAX_PLOT_HZ)
            ax.set_xlabel("Frequência (Hz)")
            ax.set_ylabel("Magnitude espectral (escala física)")
            ax.grid(True, alpha=0.3)
            ax.legend(loc="upper right", fontsize=8.5)

        self._salvar_figura(fig, caminho)

    def _salvar_espectrogramas(self, resultados: list[SinalReconstruido], caminho: str | Path) -> None:
        """Espectrogramas STFT em dB (análogos à Figura 2 do artigo de referência)."""
        fig, axes = plt.subplots(3, 1, figsize=(11, 8.2), sharex=True, constrained_layout=True)
        fig.suptitle("Espectrogramas (STFT) dos Áudios Reconstruídos (0–600 Hz)", fontsize=13, fontweight="bold")

        for ax, res in zip(axes, resultados):
            f_stft, t_stft, sxx = spectrogram(
                res.sinal_5khz_fisico,
                fs=res.fs,
                window="hann",
                nperseg=STFT_NPERSEG,
                noverlap=STFT_NOVERLAP,
                nfft=STFT_NFFT,
                mode="psd",
            )
            ate_freq_max = f_stft <= FREQ_MAX_PLOT_HZ
            sxx_db = 10.0 * np.log10(sxx[ate_freq_max, :] + 1e-12)
            # Escala de cor relativa ao máximo de cada sinal: mostra os 45 dB
            # mais fortes e não deixa o ruído de fundo dominar a imagem.
            vmax = float(np.max(sxx_db))
            im = ax.pcolormesh(
                t_stft,
                f_stft[ate_freq_max],
                sxx_db,
                shading="gouraud",
                cmap="turbo",
                vmin=vmax - STFT_FAIXA_DINAMICA_DB,
                vmax=vmax,
            )
            # Limites da faixa de Still.
            ax.axhline(BANDA_STILL[0], color="white", lw=0.6, ls="--", alpha=0.6)
            ax.axhline(BANDA_STILL[1], color="white", lw=0.6, ls="--", alpha=0.6)
            ax.set_ylabel("Freq. (Hz)")
            ax.set_title(f"{res.roi.rotulo} — Densidade espectral de potência (dB)")
            fig.colorbar(im, ax=ax, pad=0.01, label="dB")

        axes[-1].set_xlabel("Tempo relativo (s)")
        axes[-1].set_xlim(0.0, max(r.roi.duracao_s for r in resultados))
        self._salvar_figura(fig, caminho)

    # ==================================================================
    # Ponto de entrada do relatório
    # ==================================================================
    def gerar_relatorio_artefatos(
        self, imagem_rgb: np.ndarray, resultados: list[SinalReconstruido], dir_saida: str | Path
    ) -> tuple[list[MetricasSinal], Path]:
        """Salva todas as figuras intermediárias, os comparativos espectrais e as métricas JSON.

        Returns:
            ``(lista_de_metricas, caminho_do_json)``.
        """
        base = Path(dir_saida)
        base.mkdir(parents=True, exist_ok=True)

        metricas = []
        for res in resultados:
            self.salvar_intermediarias(res, base)
            metricas.append(self.calcular_metricas(res))

        figuras = base / "figuras_relatorio"
        self.salvar_visao_geral_segmentacao(imagem_rgb, resultados, figuras / "01_segmentacao_rois.png")
        self.salvar_comparativo_formas_onda(resultados, figuras / "02_comparativo_formas_onda.png")
        self.salvar_analise_espectral(
            resultados,
            figuras / "03_comparativo_fft.png",
            figuras / "04_comparativo_espectrogramas.png",
        )

        caminho_json = base / "metricas_reconstrucao.json"
        caminho_json.write_text(json.dumps(metricas, indent=2, ensure_ascii=False), encoding="utf-8")
        return metricas, caminho_json
