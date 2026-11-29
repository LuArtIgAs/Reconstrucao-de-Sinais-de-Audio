"""Validação do Requisito 2 (pipeline de reconstrução de áudio).

Uso::

    python testar_requisito2.py

Duas partes:

1. ``validar_sinal_sintetico``: gráficos sintéticos com resposta conhecida
   (senoides de 120 Hz e 300 Hz, oclusões, rótulos azuis, topo plano). Como
   a frequência e a amplitude reais são conhecidas, dá para medir o erro de
   cada etapa isoladamente.
2. ``executar``: roda o pipeline real em ``Figure1.png`` e verifica que o
   Requisito 1 é de fato usado, a segmentação e a calibração, o formato dos
   ``.wav``, as assinaturas espectrais do artigo e a geração das figuras.
"""

import wave
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path

import numpy as np

from reconstruir_audio import RAIZ_PROJETO, PipelineRequisito2
from src import (
    AnalisadorAudio,
    Correlacao2D,
    ExtratorSinalAudio,
    ManipuladorImagem,
    RoiGrafico,
    SegmentadorGraficos,
)

# Cor usada para desenhar curvas e rótulos sintéticos (azul como em Figure1.png).
AZUL_CURVA = [20, 50, 220]
NOMES_SINAIS = ("normal", "still", "vsd")


# ----------------------------------------------------------------------
# Helpers para montar gráficos sintéticos
# ----------------------------------------------------------------------
def _desenhar_senoide(
    plot: np.ndarray, freq_hz: float, amp: float, y_zero: float, px_100: float, duracao_s: float
) -> np.ndarray:
    """Desenha (in-place) uma senoide azul contínua, com traço de ~3 px, sobre ``plot``.

    Cada coluna é preenchida verticalmente até a próxima amostra, para que o
    traço não fique com buracos em trechos íngremes.

    Returns:
        O próprio ``plot``, para encadear.
    """
    altura, largura = plot.shape[:2]
    t_px = np.linspace(0.0, duracao_s, largura, endpoint=True)
    ys_curva = y_zero - amp * px_100 * np.sin(2.0 * np.pi * freq_hz * t_px)
    for x in range(largura):
        y0 = int(round(ys_curva[x]))
        y1 = int(round(ys_curva[min(x + 1, largura - 1)]))
        lo, hi = max(1, min(y0, y1) - 1), min(altura - 2, max(y0, y1) + 1)
        plot[lo : hi + 1, x] = AZUL_CURVA
    return plot


def _roi_sintetica(
    seg: SegmentadorGraficos,
    nome: str,
    plot: np.ndarray,
    y_zero: float,
    px_100: float,
    dx_grade: float,
    duracao_s: float,
) -> RoiGrafico:
    """Passa ``plot`` pela Etapa 2 (limpeza) e embrulha o resultado numa RoiGrafico.

    Pula a Etapa 1 (detecção da grade), informando a calibração diretamente:
    o objetivo é testar as etapas seguintes com valores exatos.
    """
    altura, largura = plot.shape[:2]
    mapa_azul = seg._proeminencia_azul(plot)
    mascara_curva, mascara_textos, mapa_limpo = seg._remover_textos_e_ruidos(mapa_azul)
    return RoiGrafico(
        nome=nome,
        rotulo=nome,
        t_inicio=0.0,
        t_fim=duracao_s,
        bbox_plot=(0, altura - 1, 0, largura - 1),
        roi_painel=plot,
        roi_plot=plot,
        y_zero=y_zero,
        px_por_100pct=px_100,
        dx_grade=dx_grade,
        n_intervalos_tempo=10,
        duracao_s=duracao_s,
        mapa_azul=mapa_azul,
        mascara_curva=mascara_curva,
        mascara_textos_removidos=mascara_textos,
        mapa_curva_limpa=mapa_limpo,
    )


def _esperar_runtime_error(funcao: Callable[[], object], mensagem: str) -> None:
    """Falha com ``mensagem`` se ``funcao()`` NÃO lançar ``RuntimeError``."""
    try:
        funcao()
    except RuntimeError:
        return
    raise AssertionError(mensagem)


@contextmanager
def _contar_chamadas_correlacao() -> Iterator[dict[str, int]]:
    """Conta quantas vezes ``Correlacao2D.correlacionar`` é chamado dentro do bloco ``with``.

    Troca temporariamente o método por uma versão que incrementa um contador e
    depois chama o original. Ao sair do bloco (mesmo com erro), o método
    original é restaurado.

    Uso::

        with _contar_chamadas_correlacao() as contador:
            ...
        print(contador["n"])
    """
    contador = {"n": 0}
    funcao_original = Correlacao2D.correlacionar.__func__  # a função "crua", sem o classmethod

    def correlacionar_rastreado(cls, imagem, kernel, didatica=False):
        contador["n"] += 1
        return funcao_original(cls, imagem, kernel, didatica=didatica)

    Correlacao2D.correlacionar = classmethod(correlacionar_rastreado)
    try:
        yield contador
    finally:
        Correlacao2D.correlacionar = classmethod(funcao_original)


def _amplitude_robusta(sinal: np.ndarray) -> float:
    """Amplitude pelo percentil 99 de ``|sinal|``, robusta a um ou outro pico espúrio."""
    return float(np.percentile(np.abs(sinal), 99))


class ValidadorRequisito2:
    """Valida todas as etapas do pipeline automatizado, os arquivos WAV e os achados espectrais."""

    def __init__(self, dir_saida: str | Path | None = None) -> None:
        self.dir_saida = (
            RAIZ_PROJETO / "resultados" / "requisito2" if dir_saida is None else Path(dir_saida)
        )

    # ------------------------------------------------------------------
    # Parte 1 — testes sintéticos (resposta conhecida)
    # ------------------------------------------------------------------
    def validar_sinal_sintetico(self) -> None:
        """Valida remoção de rótulo azul, interpolação de oclusão interna, frequência e amplitude."""
        altura, largura = 220, 601
        y_zero, px_100, duracao_s = 110.0, 100.0, 0.500
        freq_real, amp_real = 120.0, 0.50
        seg = SegmentadorGraficos()
        ext = ExtratorSinalAudio(fs=5000)

        # --- Caso base: senoide de 120 Hz com grade, eixo, oclusão e rótulo ---
        plot = np.full((altura, largura, 3), 255, dtype=np.uint8)
        # Grade acromática (cinza) e eixo horizontal preto y = 0: devem sumir na Etapa 2.
        # São desenhados ANTES da curva, que fica por cima, como no gráfico real.
        for y_g in (35, 60, 85, 135, 160, 185):
            plot[y_g, :] = [200, 200, 200]
        plot[int(y_zero), :] = [0, 0, 0]
        _desenhar_senoide(plot, freq_real, amp_real, y_zero, px_100, duracao_s)
        # Oclusão interna real (6 px de barra preta apagando totalmente a curva no meio).
        plot[:, 297:303] = [0, 0, 0]
        # Rótulo azul isolado no canto superior (simula 'S1'/'SM' da mesma cor da curva).
        plot[10:24, 40:60] = AZUL_CURVA

        roi = _roi_sintetica(seg, "sintetico", plot, y_zero, px_100, dx_grade=60.0, duracao_s=duracao_s)
        assert roi.mascara_textos_removidos.sum() >= 200, (
            f"Rótulo azul sintético não removido: {roi.mascara_textos_removidos.sum()}"
        )

        res = ext.processar(roi)
        assert len(res.colunas_interpoladas) >= 4, (
            f"Oclusão interna não interpolada: {res.colunas_interpoladas}"
        )
        freqs, mag = AnalisadorAudio._espectro_fft(res.sinal_5khz_fisico, res.fs)
        freq_est = float(freqs[int(np.argmax(mag))])
        assert abs(freq_est - freq_real) <= 2.0, f"Frequência estimada {freq_est} Hz != {freq_real} Hz"

        amp_est = _amplitude_robusta(res.sinal_5khz_fisico)
        assert abs(amp_est - amp_real) <= 0.05, f"Amplitude estimada {amp_est:.3f} != {amp_real}"
        assert abs(float(np.mean(res.sinal_5khz_fisico))) < 1e-6  # DC removido

        # --- Guarda contra grade horizontal incompleta -------------------
        # Só 5 linhas (4 intervalos) em vez de 7 (6 intervalos, de +75% a -75%):
        # aceitar isso calibraria a amplitude errada sem aviso.
        painel_incompleto = np.full((220, 700, 3), 255, dtype=np.uint8)
        painel_incompleto[:, 30] = [100, 100, 100]
        painel_incompleto[:, 690] = [100, 100, 100]
        for y_g in (55, 85, 115, 145, 175):  # falta +75% e -75%
            painel_incompleto[y_g, 30:691] = [180, 180, 180]
        _esperar_runtime_error(
            lambda: seg._detectar_area_util(painel_incompleto),
            "Deveria rejeitar grade horizontal com menos de 6 intervalos.",
        )

        # --- Regressões ---------------------------------------------------
        # 1. Alta frequência (300 Hz): amplitude preservada sem inflar meia_espessura.
        plot_hf = np.full((altura, 667, 3), 255, dtype=np.uint8)
        _desenhar_senoide(plot_hf, 300.0, amp_real, y_zero, px_100, duracao_s)
        roi_hf = _roi_sintetica(seg, "hf", plot_hf, y_zero, px_100, dx_grade=66.6, duracao_s=duracao_s)
        res_hf = ext.processar(roi_hf)
        assert abs(_amplitude_robusta(res_hf.sinal_5khz_fisico) - amp_real) <= 0.05

        # 2a. Pico de topo plano: linha de base em y≈110 + coluna de 5 px subindo até y=30.
        #     O ponto extraído no topo deve ficar na borda externa (≈31), sem "entalhe" no meio.
        plot_flat = np.full((220, 200, 3), 255, dtype=np.uint8)
        plot_flat[109:112, :] = AZUL_CURVA
        plot_flat[30:112, 98:103] = AZUL_CURVA
        roi_flat = _roi_sintetica(seg, "flat", plot_flat, y_zero=110.0, px_100=100.0, dx_grade=20.0, duracao_s=0.5)
        res_flat = ext.processar(roi_flat)
        y_no_topo = res_flat.y_extraido[100]  # coluna central da coluna azul (98..102)
        assert abs(y_no_topo - 31.0) <= 1.5, f"Entalhe no topo plano: {res_flat.y_extraido[98:103]}"

        # 2b. Oclusão de 6 px perto da borda esquerda (<15% da largura): o pedaço à
        #     esquerda é estreito, mas é curva e não pode ser descartado como texto.
        plot_borda = plot.copy()
        plot_borda[:, 60:66] = [0, 0, 0]
        mapa_azul_borda = seg._proeminencia_azul(plot_borda)
        mascara_curva_borda, _, _ = seg._remover_textos_e_ruidos(mapa_azul_borda)
        pixels_antes_da_oclusao = mascara_curva_borda[:, :60].sum()
        assert pixels_antes_da_oclusao > 500, "Segmento válido à esquerda de oclusão na borda foi descartado."

        # 3. Robustez de Figure1.png: entrada RGBA e margem branca extra à esquerda.
        img_rgba = ManipuladorImagem.carregar(RAIZ_PROJETO / "Figure1.png", modo="RGBA")
        assert len(seg.segmentar(img_rgba)) == 3
        img_rgb = img_rgba[:, :, :3]
        img_deslocada = np.full((img_rgb.shape[0], img_rgb.shape[1] + 20, 3), 255, dtype=np.uint8)
        img_deslocada[:, 20:, :] = img_rgb
        assert len(seg.segmentar(img_deslocada)) == 3

        # 4. FFT: DC e Nyquist com a escala certa.
        #    cos(pi*n) = +1, -1, +1, ... oscila exatamente na frequência de Nyquist.
        n = np.arange(2500)
        sinal_dc_mais_nyquist = 0.5 + 0.3 * np.cos(np.pi * n)
        _, magnitude = AnalisadorAudio._espectro_fft(sinal_dc_mais_nyquist, 5000)
        assert abs(magnitude[0] - 0.5) < 1e-6   # bin DC
        assert abs(magnitude[-1] - 0.3) < 1e-6  # bin de Nyquist
        #    ZCR: tocar o zero sem trocar de sinal não é cruzamento.
        sinal_que_so_encosta_no_zero = np.array([-1.0, 0.0, -1.0, 0.0, -1.0])
        assert AnalisadorAudio._contar_cruzamentos_zero(sinal_que_so_encosta_no_zero) == 0
        #    Métricas funcionam para um nome fora de JANELA_SISTOLE_S.
        metricas_hf = AnalisadorAudio().calcular_metricas(res_hf)
        assert abs(metricas_hf["freq_pico_ciclo_hz"] - 300.0) <= 2.0

        print("[OK] Teste sintético e regressões validados (120/300 Hz, oclusões, topo plano, RGBA, FFT/ZCR).")

    # ------------------------------------------------------------------
    # Parte 2 — pipeline real em Figure1.png
    # ------------------------------------------------------------------
    def executar(self) -> None:
        """Roda os testes sintéticos e depois o pipeline real, validando cada saída."""
        self.validar_sinal_sintetico()

        # 1. Monitora que Correlacao2D (Requisito 1) é realmente invocada durante o pipeline.
        with _contar_chamadas_correlacao() as contador:
            pipeline = PipelineRequisito2(dir_saida=self.dir_saida)
            resultados, metricas = pipeline.executar()
        n_chamadas = contador["n"]

        # Cada gráfico chama: 1x Gaussiano + 2x Sobel (Gx, Gy) + 1x Laplaciano = 4 chamadas -> 12 no total.
        assert n_chamadas >= 12, f"Esperadas >=12 chamadas a Correlacao2D, obteve {n_chamadas}"
        print(f"\n[OK] Uso efetivo da Correlação 2D (Requisito 1): {n_chamadas} chamadas executadas.")

        # 2. Validação da segmentação de ROIs e remoção de elementos gráficos.
        assert len(resultados) == 3
        por_nome = {m["nome"]: m for m in metricas}
        for res in resultados:
            roi = res.roi
            assert roi.duracao_s == 0.500, f"Duração inesperada para {roi.nome}: {roi.duracao_s}"
            assert roi.n_intervalos_tempo == 10
            assert 650 <= roi.roi_plot.shape[1] <= 680
            assert roi.mascara_textos_removidos.sum() > 200, f"Textos azuis não removidos em {roi.nome}"
            assert res.taxa_aderencia_mascara >= 0.98, f"Aderência baixa em {roi.nome}: {res.taxa_aderencia_mascara}"
        print("[OK] Segmentação das 3 ROIs, calibração de 0,500 s e remoção de grade/eixos/textos validadas.")

        # 3. Validação dos 3 arquivos .wav (PCM 16 bits, mono, 5000 Hz, 2500 amostras).
        for nome in NOMES_SINAIS:
            self._validar_wav(self.dir_saida / "audio" / f"{nome}.wav", nome)
        print("[OK] Arquivos WAV (normal.wav, still.wav, vsd.wav) validados: 5000 Hz, 16 bits PCM, mono, 2500 amostras.")

        # 4. Validação acústica/fisiológica frente ao artigo de referência (Tomas et al., 2011).
        # m_* = dicionário de métricas de cada sinal.
        m_norm, m_still, m_vsd = por_nome["normal"], por_nome["still"], por_nome["vsd"]
        # Still: tom musical de banda estreita em 90–170 Hz.
        assert 90.0 <= m_still["freq_pico_sistole_hz"] <= 170.0, (
            f"Pico sistólico de Still fora de 90-170 Hz: {m_still['freq_pico_sistole_hz']}"
        )
        assert m_still["energia_sistole_90_170hz_pct"] >= 75.0, "Still deveria concentrar energia sistólica em 90-170 Hz"
        assert m_still["energia_sistole_170_500hz_pct"] <= 10.0, "Still deveria ter pouca energia acima de 170 Hz"

        # VSD: sopro sistólico intenso e de banda larga (forte energia > 170 Hz).
        assert m_vsd["rms_sistole_pct"] > 3.0 * m_norm["rms_sistole_pct"], "VSD deveria ter RMS sistólico muito maior que Normal"
        assert m_vsd["energia_sistole_170_500hz_pct"] >= 35.0, "VSD deveria ter forte energia banda larga (170-500 Hz)"
        assert m_vsd["centroide_espectral_sistole_hz"] > m_still["centroide_espectral_sistole_hz"]

        # Normal: sístole silenciosa (menor RMS sistólico).
        assert m_norm["rms_sistole_pct"] < m_still["rms_sistole_pct"] < m_vsd["rms_sistole_pct"]
        print("[OK] Assinaturas temporais e espectrais coerentes com o artigo (Normal, Still 90-170 Hz, VSD banda larga).")

        # 5. Verificação da existência das figuras intermediárias e comparativas.
        figuras = self.dir_saida / "figuras_relatorio"
        esperados = [
            figuras / "01_segmentacao_rois.png",
            figuras / "02_comparativo_formas_onda.png",
            figuras / "03_comparativo_fft.png",
            figuras / "04_comparativo_espectrogramas.png",
            self.dir_saida / "metricas_reconstrucao.json",
        ]
        esperados += [self.dir_saida / "intermediarias" / nome / "09_pipeline_completo.png" for nome in NOMES_SINAIS]
        for arq in esperados:
            assert arq.exists(), f"Artefato esperado ausente: {arq}"
        print("[OK] Todos os artefatos visuais intermediários e comparativos foram gerados com sucesso.")

    @staticmethod
    def _validar_wav(wav_path: Path, nome: str) -> None:
        """Confere formato (mono, 16 bits, 5 kHz, 2500 amostras), volume e ausência de DC."""
        assert wav_path.exists(), f"Arquivo WAV ausente: {wav_path}"
        with wave.open(str(wav_path), "rb") as w:
            assert w.getnchannels() == 1, f"{nome}.wav não é mono"
            assert w.getsampwidth() == 2, f"{nome}.wav não é 16 bits"
            assert w.getframerate() == 5000, f"{nome}.wav não está em 5000 Hz"
            assert w.getnframes() == 2500, f"{nome}.wav deve ter 2500 amostras, tem {w.getnframes()}"
            dados = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2")
        # ganho_pico = 0.95 -> pico ≈ 31130; abaixo de 30000 a normalização falhou.
        assert np.max(np.abs(dados)) >= 30000, f"{nome}.wav com amplitude muito baixa"
        assert abs(float(np.mean(dados))) < 20.0, f"{nome}.wav com offset DC residual alto"


if __name__ == "__main__":
    ValidadorRequisito2().executar()
