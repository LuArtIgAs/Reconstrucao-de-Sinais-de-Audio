from pathlib import Path
from src import AnalisadorAudio, ExtratorSinalAudio, ManipuladorImagem, SegmentadorGraficos

RAIZ_PROJETO = Path(__file__).resolve().parent


class PipelineRequisito2:
    """Orquestra o pipeline automatizado completo de reconstrução de áudio de Figure1.png."""

    def __init__(self, caminho_figura=None, dir_saida=None):
        self.caminho_figura = (
            RAIZ_PROJETO / "Figure1.png" if caminho_figura is None else Path(caminho_figura)
        )
        self.dir_saida = (
            RAIZ_PROJETO / "resultados" / "requisito2" if dir_saida is None else Path(dir_saida)
        )
        self.segmentador = SegmentadorGraficos()
        self.extrator = ExtratorSinalAudio(fs=5000, tamanho_gauss=3, sigma_gauss=0.8, ganho_pico=0.95)
        self.analisador = AnalisadorAudio()

    def executar(self):
        imagem_rgb = ManipuladorImagem.carregar(self.caminho_figura, modo="RGB")
        rois = self.segmentador.segmentar(imagem_rgb)

        dir_wav = self.dir_saida / "audio"
        resultados = [self.extrator.processar(roi, dir_wav=dir_wav) for roi in rois]
        metricas, caminho_json = self.analisador.gerar_relatorio_artefatos(
            imagem_rgb, resultados, self.dir_saida
        )

        print(f"[OK] Pipeline Requisito 2 concluído para {self.caminho_figura} {imagem_rgb.shape}")
        print(f"     Áudios WAV salvos em: {dir_wav}/")
        print(f"     Métricas salvas em:   {caminho_json}")
        print()
        print(
            f"{'Sinal':<12} {'Plot (px)':<11} {'Dur (s)':>7} {'Ader(%)':>8} "
            f"{'Faixa (%)':<17} {'RMS Sis':>8} {'Pico Sis':>9} {'E[90-170]':>10} {'E[170-500]':>11}"
        )
        print("-" * 102)
        for m in metricas:
            faixa = f"[{m['amplitude_min_pct']:5.1f}, {m['amplitude_max_pct']:5.1f}]"
            print(
                f"{m['rotulo']:<12} {m['largura_plot_px']}x{m['altura_plot_px']:<6} "
                f"{m['duracao_s']:>7.3f} {m['taxa_aderencia_mascara_pct']:>8.1f} "
                f"{faixa:<17} {m['rms_sistole_pct']:>7.2f}% {m['freq_pico_sistole_hz']:>7.1f}Hz "
                f"{m['energia_sistole_90_170hz_pct']:>9.1f}% {m['energia_sistole_170_500hz_pct']:>10.1f}%"
            )

        return resultados, metricas


if __name__ == "__main__":
    PipelineRequisito2().executar()
