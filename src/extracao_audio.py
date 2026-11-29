from dataclasses import dataclass
from pathlib import Path
import wave
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import distance_transform_edt

from .filtros import FiltroEspacial
from .segmentacao import RoiGrafico


@dataclass
class SinalReconstruido:
    """Resultado completo das Etapas 3, 4 e 5 para um subgráfico cardíaco."""

    roi: RoiGrafico
    mapa_suavizado: np.ndarray       # Resultado da correlação Gaussiana (Req. 1)
    sobel_magnitude: np.ndarray      # Magnitude de borda via Sobel (Req. 1)
    laplaciano: np.ndarray           # Resposta do Laplaciano (Req. 1)
    y_extraido: np.ndarray           # Curva 1D (px) com refinamento de extremos
    colunas_interpoladas: np.ndarray # Índices x preenchidos por interpolação de oclusões
    sinal_percentual: np.ndarray     # Sinal 1D na escala física do gráfico (% / 100)
    fs: int                          # Frequência de amostragem (5000 Hz)
    t_audio: np.ndarray              # Eixo temporal reamostrado (2500 amostras)
    sinal_5khz_fisico: np.ndarray    # Sinal reamostrado em escala física (sem ganho individual)
    pcm_int16: np.ndarray            # Amostras quantizadas em PCM 16 bits assinalado
    taxa_aderencia_mascara: float    # Fração de pontos extraídos que caem na curva azul real


class ExtratorSinalAudio:
    """Etapas 3, 4 e 5 do Requisito 2: filtragem (Req. 1), extração 1D, reamostragem e WAV."""

    def __init__(
        self,
        fs=5000,
        tamanho_gauss=3,
        sigma_gauss=0.8,
        ganho_pico=0.95,
        didatica=False,
    ):
        self.fs = int(fs)
        self.tamanho_gauss = int(tamanho_gauss)
        self.sigma_gauss = float(sigma_gauss)
        self.ganho_pico = float(ganho_pico)
        self.filtro = FiltroEspacial(didatica=didatica)

    def filtrar_estrutura(self, mapa_curva_limpa):
        """Etapa 3: aplica suavização Gaussiana e detecção de bordas (Sobel/Laplaciano) do Req. 1."""
        mapa_suavizado = self.filtro.gaussiano(
            mapa_curva_limpa, tamanho=self.tamanho_gauss, sigma=self.sigma_gauss
        )
        _, _, mag = self.filtro.sobel(mapa_suavizado)
        lap = self.filtro.laplaciano(mapa_suavizado)
        return mapa_suavizado, mag, lap

    @staticmethod
    def _extremos_plato(valores: np.ndarray, tol: float = 1e-6):
        """Identifica máximos e mínimos locais tratando corretamente platôs (topos planos)."""
        n = len(valores)
        eh_min = np.zeros(n, dtype=bool)
        eh_max = np.zeros(n, dtype=bool)
        i = 0
        while i < n:
            j = i
            while j + 1 < n and abs(valores[j + 1] - valores[i]) <= tol:
                j += 1
            if i > 0 and j < n - 1:
                if valores[i] < valores[i - 1] - tol and valores[j] < valores[j + 1] - tol:
                    eh_min[i : j + 1] = True
                elif valores[i] > valores[i - 1] + tol and valores[j] > valores[j + 1] + tol:
                    eh_max[i : j + 1] = True
            i = j + 1
        return eh_min, eh_max

    def extrair_curva_1d(self, roi: RoiGrafico, mapa_suavizado: np.ndarray):
        """Extrai y(x) por centroide ponderado + refinamento de picos/vales e interpola oclusões."""
        altura, largura = mapa_suavizado.shape
        ys_idx = np.arange(altura, dtype=np.float64)

        y_cent = np.full(largura, np.nan, dtype=np.float64)
        y_top = np.full(largura, np.nan, dtype=np.float64)
        y_bot = np.full(largura, np.nan, dtype=np.float64)

        for x in range(largura):
            ativos = np.where(roi.mascara_curva[:, x])[0]
            if len(ativos) > 0:
                y_top[x] = float(ativos[0])
                y_bot[x] = float(ativos[-1])

                # Restringe o centroide à envoltória da coluna suavizada (com pequena folga de 1 px)
                i0 = max(0, int(ativos[0]) - 1)
                i1 = min(altura, int(ativos[-1]) + 2)
                pesos = np.maximum(mapa_suavizado[i0:i1, x], 0.0)
                soma = float(pesos.sum())
                if soma > 1e-9:
                    y_cent[x] = float(np.dot(ys_idx[i0:i1], pesos) / soma)

        colunas_interp = np.where(np.isnan(y_cent))[0]
        xs = np.arange(largura, dtype=np.float64)
        validos_c = ~np.isnan(y_cent)
        y_cent_interp = np.interp(xs, xs[validos_c], y_cent[validos_c])

        validos_tb = ~np.isnan(y_top)
        y_top_interp = np.interp(xs, xs[validos_tb], y_top[validos_tb])
        y_bot_interp = np.interp(xs, xs[validos_tb], y_bot[validos_tb])

        # Estima meia espessura geométrica real do traço via transformada de distância euclidiana
        # (invariante à inclinação da curva, evitando superestimativa em frequências altas de VSD).
        edt = distance_transform_edt(roi.mascara_curva)
        raios_col = edt.max(axis=0)
        raios_ativos = raios_col[raios_col > 0]
        meia_espessura = max(float(np.percentile(raios_ativos, 25)) - 1.0, 1.0) if len(raios_ativos) else 1.0

        # Refinamento de extremos: em colunas verticais que correspondem a um ponto de virada
        # (inclusive picos/vales de topo plano), ajusta o centroide para a borda externa do traço.
        min_c, max_c = self._extremos_plato(y_cent_interp)
        min_top, _ = self._extremos_plato(y_top_interp)
        _, max_bot = self._extremos_plato(y_bot_interp)

        y_ref = y_cent_interp.copy()
        for x in range(1, largura - 1):
            extensao = y_bot_interp[x] - y_top_interp[x]
            if extensao <= 2.0 * meia_espessura + 2.0:
                continue

            eh_pico = bool(min_c[x] or (min_top[x] and y_cent_interp[x] < roi.y_zero))
            eh_vale = bool(max_c[x] or (max_bot[x] and y_cent_interp[x] > roi.y_zero))

            if eh_pico and not eh_vale:
                y_ref[x] = min(y_cent_interp[x], y_top_interp[x] + meia_espessura)
            elif eh_vale and not eh_pico:
                y_ref[x] = max(y_cent_interp[x], y_bot_interp[x] - meia_espessura)

        # Mede aderência dos pontos extraídos à máscara real da curva azul
        valid_cols = np.where(roi.mascara_curva.any(axis=0))[0]
        acertos = sum(
            bool(roi.mascara_curva[int(np.clip(round(y_ref[x]), 0, altura - 1)), x]) for x in valid_cols
        )
        taxa_aderencia = acertos / max(len(valid_cols), 1)

        return y_ref, colunas_interp, taxa_aderencia

    def reamostrar_e_quantizar(self, roi: RoiGrafico, y_extraido: np.ndarray):
        """Etapa 4: converte pixels para escala física, remove DC, reamostra para 5 kHz e quantiza 16 bits."""
        largura = len(y_extraido)
        # Inverte eixo Y (em imagem cresce para baixo) e normaliza pela escala vertical do gráfico
        sinal_fisico = (roi.y_zero - y_extraido) / roi.px_por_100pct
        sinal_fisico = sinal_fisico - float(np.mean(sinal_fisico))

        t_pixels = np.linspace(0.0, roi.duracao_s, largura, endpoint=True)
        n_amostras = int(round(roi.duracao_s * self.fs))
        t_audio = np.linspace(0.0, roi.duracao_s, n_amostras, endpoint=False)

        # PCHIP preserva monotonicidade local e evita overshoot artificial (efeito Gibbs) em S1/S2
        interpolador = PchipInterpolator(t_pixels, sinal_fisico)
        sinal_5k_fisico = interpolador(t_audio)
        sinal_5k_fisico = sinal_5k_fisico - float(np.mean(sinal_5k_fisico))

        pico = float(np.max(np.abs(sinal_5k_fisico)))
        if pico < 1e-12:
            sinal_5k_norm = np.zeros_like(sinal_5k_fisico)
        else:
            sinal_5k_norm = self.ganho_pico * (sinal_5k_fisico / pico)

        pcm_int16 = np.clip(np.round(sinal_5k_norm * 32767.0), -32768, 32767).astype(np.int16)
        return sinal_fisico, t_audio, sinal_5k_fisico, pcm_int16

    @staticmethod
    def salvar_wav(pcm_int16: np.ndarray, caminho, fs=5000):
        """Etapa 5: grava arquivo .wav em PCM 16 bits, canal único (mono), 5.000 Hz."""
        destino = Path(caminho)
        destino.parent.mkdir(parents=True, exist_ok=True)
        dados = np.asarray(pcm_int16, dtype="<i2")  # little-endian signed 16-bit PCM

        with wave.open(str(destino), "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)  # 16 bits = 2 bytes
            wav.setframerate(int(fs))
            wav.writeframes(dados.tobytes())
        return destino

    def processar(self, roi: RoiGrafico, dir_wav=None):
        """Executa Etapas 3, 4 e 5 completas para uma ROI."""
        mapa_suav, mag, lap = self.filtrar_estrutura(roi.mapa_curva_limpa)
        y_ref, cols_interp, aderencia = self.extrair_curva_1d(roi, mapa_suav)
        sig_pct, t_aud, sig_5k_fis, pcm = self.reamostrar_e_quantizar(roi, y_ref)

        if dir_wav is not None:
            self.salvar_wav(pcm, Path(dir_wav) / f"{roi.nome}.wav", fs=self.fs)

        return SinalReconstruido(
            roi=roi,
            mapa_suavizado=mapa_suav,
            sobel_magnitude=mag,
            laplaciano=lap,
            y_extraido=y_ref,
            colunas_interpoladas=cols_interp,
            sinal_percentual=sig_pct,
            fs=self.fs,
            t_audio=t_aud,
            sinal_5khz_fisico=sig_5k_fis,
            pcm_int16=pcm,
            taxa_aderencia_mascara=aderencia,
        )
