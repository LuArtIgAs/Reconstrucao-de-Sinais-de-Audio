from pathlib import Path
import wave
import numpy as np

from reconstruir_audio import PipelineRequisito2, RAIZ_PROJETO
from src import (
    AnalisadorAudio,
    Correlacao2D,
    ExtratorSinalAudio,
    ManipuladorImagem,
    RoiGrafico,
    SegmentadorGraficos,
)


class ValidadorRequisito2:
    """Valida todas as etapas do pipeline automatizado, os arquivos WAV e os achados espectrais."""

    def __init__(self, dir_saida=None):
        self.dir_saida = (
            RAIZ_PROJETO / "resultados" / "requisito2" if dir_saida is None else Path(dir_saida)
        )

    def validar_sinal_sintetico(self):
        """Valida remoção de rótulo azul, interpolação de oclusão interna, frequência e amplitude."""
        altura, largura = 220, 601
        y_zero, px_100, duracao_s = 110.0, 100.0, 0.500
        freq_real, amp_real = 120.0, 0.50

        plot = np.full((altura, largura, 3), 255, dtype=np.uint8)
        # Grade acromática (cinza) e eixo horizontal preto y = 0
        for y_g in (35, 60, 85, 135, 160, 185):
            plot[y_g, :] = [200, 200, 200]
        plot[int(y_zero), :] = [0, 0, 0]

        # Senoide azul contínua (espessura ~3 px)
        xs = np.arange(largura)
        t_px = np.linspace(0.0, duracao_s, largura, endpoint=True)
        ys_curva = y_zero - amp_real * px_100 * np.sin(2.0 * np.pi * freq_real * t_px)
        for x in range(largura):
            y0 = int(round(ys_curva[x]))
            y1 = int(round(ys_curva[min(x + 1, largura - 1)]))
            lo, hi = max(1, min(y0, y1) - 1), min(altura - 2, max(y0, y1) + 1)
            plot[lo : hi + 1, x] = [20, 50, 220]

        # Oclusão interna real (6 px de barra preta apagando totalmente a curva no meio)
        plot[:, 297:303] = [0, 0, 0]
        # Rótulo azul isolado no canto superior (simula 'S1'/'SM' da mesma cor da curva)
        plot[10:24, 40:60] = [20, 50, 220]

        seg = SegmentadorGraficos()
        mapa_azul = seg._proeminencia_azul(plot)
        mask_curva, mask_textos, mapa_limpo = seg._remover_textos_e_ruidos(mapa_azul)
        assert mask_textos.sum() >= 200, f"Rótulo azul sintético não removido: {mask_textos.sum()}"

        roi = RoiGrafico(
            nome="sintetico",
            rotulo="Sintético 120 Hz",
            t_inicio=0.0,
            t_fim=duracao_s,
            bbox_plot=(0, altura - 1, 0, largura - 1),
            roi_painel=plot,
            roi_plot=plot,
            y_zero=y_zero,
            px_por_100pct=px_100,
            dx_grade=60.0,
            n_intervalos_tempo=10,
            duracao_s=duracao_s,
            mapa_azul=mapa_azul,
            mascara_curva=mask_curva,
            mascara_textos_removidos=mask_textos,
            mapa_curva_limpa=mapa_limpo,
        )
        res = ExtratorSinalAudio(fs=5000).processar(roi)

        assert len(res.colunas_interpoladas) >= 4, (
            f"Oclusão interna não interpolada: {res.colunas_interpoladas}"
        )
        freqs, mag = AnalisadorAudio._espectro_fft(res.sinal_5khz_fisico, res.fs)
        freq_est = float(freqs[int(np.argmax(mag))])
        assert abs(freq_est - freq_real) <= 2.0, f"Frequência estimada {freq_est} Hz != {freq_real} Hz"

        amp_est = float(np.percentile(np.abs(res.sinal_5khz_fisico), 99))
        assert abs(amp_est - amp_real) <= 0.05, f"Amplitude estimada {amp_est:.3f} != {amp_real}"
        assert abs(float(np.mean(res.sinal_5khz_fisico))) < 1e-6

        # Verifica guarda contra grade horizontal incompleta (apenas 5 linhas em vez de 6 intervalos)
        painel_incompleto = np.full((220, 700, 3), 255, dtype=np.uint8)
        painel_incompleto[:, 30] = [100, 100, 100]
        painel_incompleto[:, 690] = [100, 100, 100]
        for y_g in (55, 85, 115, 145, 175):  # apenas 4 intervalos (falta +75% e -75%)
            painel_incompleto[y_g, 30:691] = [180, 180, 180]
        try:
            seg._detectar_area_util(painel_incompleto)
            raise AssertionError("Deveria rejeitar grade horizontal com menos de 6 intervalos.")
        except RuntimeError:
            pass

        # Regressões adicionais do interrogate: alta frequência (300 Hz), topo plano, oclusão na borda, RGBA e FFT/ZCR
        ext = ExtratorSinalAudio(fs=5000)
        # 1. Alta frequência (300 Hz): amplitude preservada sem inflar meia_espessura
        plot_hf = np.full((altura, 667, 3), 255, dtype=np.uint8)
        t_hf = np.linspace(0.0, duracao_s, 667, endpoint=True)
        ys_hf = y_zero - amp_real * px_100 * np.sin(2.0 * np.pi * 300.0 * t_hf)
        for x in range(667):
            a, b = int(round(ys_hf[x])), int(round(ys_hf[min(x + 1, 666)]))
            plot_hf[max(1, min(a, b) - 1) : min(altura - 2, max(a, b) + 2), x] = [20, 50, 220]
        ma_hf = seg._proeminencia_azul(plot_hf)
        mc_hf, mt_hf, ml_hf = seg._remover_textos_e_ruidos(ma_hf)
        res_hf = ext.processar(
            RoiGrafico("hf", "hf", 0.0, duracao_s, (0, altura - 1, 0, 666), plot_hf, plot_hf, y_zero, px_100, 66.6, 10, duracao_s, ma_hf, mc_hf, mt_hf, ml_hf)
        )
        assert abs(float(np.percentile(np.abs(res_hf.sinal_5khz_fisico), 99)) - amp_real) <= 0.05

        # 2. Pico de topo plano (sem entalhe central) e oclusão de 6 px perto da borda (<15%)
        plot_flat = np.full((220, 200, 3), 255, dtype=np.uint8)
        plot_flat[109:112, :] = [20, 50, 220]
        plot_flat[30:112, 98:103] = [20, 50, 220]
        ma_f = seg._proeminencia_azul(plot_flat)
        mc_f, mt_f, ml_f = seg._remover_textos_e_ruidos(ma_f)
        res_f = ext.processar(
            RoiGrafico("flat", "flat", 0.0, 0.5, (0, 219, 0, 199), plot_flat, plot_flat, 110.0, 100.0, 20.0, 10, 0.5, ma_f, mc_f, mt_f, ml_f)
        )
        assert abs(res_f.y_extraido[100] - 31.0) <= 1.5, f"Entalhe no topo plano: {res_f.y_extraido[98:103]}"

        plot_edge = plot.copy()
        plot_edge[:, 60:66] = [0, 0, 0]
        mc_e, _, _ = seg._remover_textos_e_ruidos(seg._proeminencia_azul(plot_edge))
        assert mc_e[:, :60].sum() > 500, "Segmento válido à esquerda de oclusão na borda foi descartado."

        # 3. RGBA e margem lateral deslocada em Figure1.png
        img_rgba = ManipuladorImagem.carregar(RAIZ_PROJETO / "Figure1.png", modo="RGBA")
        assert len(seg.segmentar(img_rgba)) == 3
        img_rgb = img_rgba[:, :, :3]
        img_shift = np.full((img_rgb.shape[0], img_rgb.shape[1] + 20, 3), 255, dtype=np.uint8)
        img_shift[:, 20:, :] = img_rgb
        assert len(seg.segmentar(img_shift)) == 3

        # 4. FFT DC/Nyquist, ZCR sem falsos cruzamentos em <=0 e métricas em nome custom / sinal curto
        _, m_test = AnalisadorAudio._espectro_fft(0.5 + 0.3 * np.cos(np.pi * np.arange(2500)), 5000)
        assert abs(m_test[0] - 0.5) < 1e-6 and abs(m_test[-1] - 0.3) < 1e-6
        assert AnalisadorAudio._contar_cruzamentos_zero(np.array([-1.0, 0.0, -1.0, 0.0, -1.0])) == 0
        m_custom = AnalisadorAudio().calcular_metricas(res_hf)
        assert abs(m_custom["freq_pico_ciclo_hz"] - 300.0) <= 2.0

        print("[OK] Teste sintético e regressões validados (120/300 Hz, oclusões, topo plano, RGBA, FFT/ZCR).")

    def executar(self):
        self.validar_sinal_sintetico()

        # 1. Monitora que Correlacao2D (Requisito 1) é realmente invocada durante o pipeline
        chamadas_corr = {"n": 0}
        original_corr = Correlacao2D.correlacionar.__func__

        @classmethod
        def corr_rastreada(cls, imagem, kernel, didatica=False):
            chamadas_corr["n"] += 1
            return original_corr(cls, imagem, kernel, didatica=didatica)

        Correlacao2D.correlacionar = corr_rastreada
        try:
            pipeline = PipelineRequisito2(dir_saida=self.dir_saida)
            resultados, metricas = pipeline.executar()
        finally:
            Correlacao2D.correlacionar = classmethod(original_corr)

        # Cada gráfico chama: 1x Gaussiano + 2x Sobel (Gx, Gy) + 1x Laplaciano = 4 chamadas -> 12 no total
        assert chamadas_corr["n"] >= 12, f"Esperadas >=12 chamadas a Correlacao2D, obteve {chamadas_corr['n']}"
        print(f"\n[OK] Uso efetivo da Correlação 2D (Requisito 1): {chamadas_corr['n']} chamadas executadas.")

        # 2. Validação da segmentação de ROIs e remoção de elementos gráficos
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

        # 3. Validação dos 3 arquivos .wav (PCM 16 bits, mono, 5000 Hz, 2500 amostras)
        for nome in ("normal", "still", "vsd"):
            wav_path = self.dir_saida / "audio" / f"{nome}.wav"
            assert wav_path.exists(), f"Arquivo WAV ausente: {wav_path}"
            with wave.open(str(wav_path), "rb") as w:
                assert w.getnchannels() == 1, f"{nome}.wav não é mono"
                assert w.getsampwidth() == 2, f"{nome}.wav não é 16 bits"
                assert w.getframerate() == 5000, f"{nome}.wav não está em 5000 Hz"
                assert w.getnframes() == 2500, f"{nome}.wav deve ter 2500 amostras, tem {w.getnframes()}"
                dados = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2")
            assert np.max(np.abs(dados)) >= 30000, f"{nome}.wav com amplitude muito baixa"
            assert abs(float(np.mean(dados))) < 20.0, f"{nome}.wav com offset DC residual alto"
        print("[OK] Arquivos WAV (normal.wav, still.wav, vsd.wav) validados: 5000 Hz, 16 bits PCM, mono, 2500 amostras.")

        # 4. Validação acústica/fisiológica frente ao artigo de referência (Tomas et al., 2011)
        m_norm, m_still, m_vsd = por_nome["normal"], por_nome["still"], por_nome["vsd"]
        # Still: tom musical de banda estreita em 90–170 Hz
        assert 90.0 <= m_still["freq_pico_sistole_hz"] <= 170.0, f"Pico sistólico de Still fora de 90-170 Hz: {m_still['freq_pico_sistole_hz']}"
        assert m_still["energia_sistole_90_170hz_pct"] >= 75.0, "Still deveria concentrar energia sistólica em 90-170 Hz"
        assert m_still["energia_sistole_170_500hz_pct"] <= 10.0, "Still deveria ter pouca energia acima de 170 Hz"

        # VSD: sopro sistólico intenso e de banda larga (forte energia > 170 Hz)
        assert m_vsd["rms_sistole_pct"] > 3.0 * m_norm["rms_sistole_pct"], "VSD deveria ter RMS sistólico muito maior que Normal"
        assert m_vsd["energia_sistole_170_500hz_pct"] >= 35.0, "VSD deveria ter forte energia banda larga (170-500 Hz)"
        assert m_vsd["centroide_espectral_sistole_hz"] > m_still["centroide_espectral_sistole_hz"]

        # Normal: sístole silenciosa (menor RMS sistólico)
        assert m_norm["rms_sistole_pct"] < m_still["rms_sistole_pct"] < m_vsd["rms_sistole_pct"]
        print("[OK] Assinaturas temporais e espectrais coerentes com o artigo (Normal, Still 90-170 Hz, VSD banda larga).")

        # 5. Verificação da existência das figuras intermediárias e comparativas
        esperados = [
            self.dir_saida / "figuras_relatorio" / "01_segmentacao_rois.png",
            self.dir_saida / "figuras_relatorio" / "02_comparativo_formas_onda.png",
            self.dir_saida / "figuras_relatorio" / "03_comparativo_fft.png",
            self.dir_saida / "figuras_relatorio" / "04_comparativo_espectrogramas.png",
            self.dir_saida / "metricas_reconstrucao.json",
        ]
        for nome in ("normal", "still", "vsd"):
            esperados.append(self.dir_saida / "intermediarias" / nome / "09_pipeline_completo.png")
        for arq in esperados:
            assert arq.exists(), f"Artefato esperado ausente: {arq}"
        print("[OK] Todos os artefatos visuais intermediários e comparativos foram gerados com sucesso.")


if __name__ == "__main__":
    ValidadorRequisito2().executar()
