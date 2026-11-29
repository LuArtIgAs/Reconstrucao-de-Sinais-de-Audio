"""Requisito 2: reconstrói os 3 áudios cardíacos a partir de Figure1.png.

Uso::

    python reconstruir_audio.py

Pipeline (cada etapa vive em um módulo de ``src/``)::

    Figure1.png
      │  Etapas 1–2  SegmentadorGraficos.segmentar        -> 3 ROIs com a curva isolada
      │  Etapas 3–5  ExtratorSinalAudio.processar (x3)    -> sinal 1D, 5 kHz, .wav
      ▼  Relatório   AnalisadorAudio.gerar_relatorio_artefatos -> figuras + métricas JSON
    resultados/requisito2/
"""

from pathlib import Path

from src import (
    AnalisadorAudio,
    ExtratorSinalAudio,
    ManipuladorImagem,
    SegmentadorGraficos,
)
from src.analise_espectral import MetricasSinal
from src.extracao_audio import SinalReconstruido

RAIZ_PROJETO = Path(__file__).resolve().parent

# Parâmetros exigidos pela especificação do trabalho.
TAXA_AMOSTRAGEM_HZ = 5000


class PipelineRequisito2:
    """Orquestra o pipeline automatizado completo de reconstrução de áudio de Figure1.png."""

    def __init__(self, caminho_figura: str | Path | None = None, dir_saida: str | Path | None = None) -> None:
        """
        Args:
            caminho_figura: Imagem de entrada. Padrão: ``Figure1.png`` na raiz do projeto.
            dir_saida: Pasta de resultados. Padrão: ``resultados/requisito2``.
        """
        self.caminho_figura = (
            RAIZ_PROJETO / "Figure1.png" if caminho_figura is None else Path(caminho_figura)
        )
        self.dir_saida = (
            RAIZ_PROJETO / "resultados" / "requisito2" if dir_saida is None else Path(dir_saida)
        )
        self.segmentador = SegmentadorGraficos()
        self.extrator = ExtratorSinalAudio(
            fs=TAXA_AMOSTRAGEM_HZ, tamanho_gauss=3, sigma_gauss=0.8, ganho_pico=0.95
        )
        self.analisador = AnalisadorAudio()

    def executar(self) -> tuple[list[SinalReconstruido], list[MetricasSinal]]:
        """Roda o pipeline de ponta a ponta e imprime um resumo no terminal.

        Returns:
            ``(resultados, metricas)``: um :class:`SinalReconstruido` e um
            dicionário de métricas por gráfico, na ordem Normal, Still, VSD.
        """
        imagem_rgb = ManipuladorImagem.carregar(self.caminho_figura, modo="RGB")

        # Etapas 1–2: segmentação das ROIs e limpeza da curva.
        rois = self.segmentador.segmentar(imagem_rgb)

        # Etapas 3–5: filtragem, extração 1D, reamostragem e gravação do .wav.
        dir_wav = self.dir_saida / "audio"
        resultados = [self.extrator.processar(roi, dir_wav=dir_wav) for roi in rois]

        # Relatório: imagens intermediárias, comparativos e métricas.
        metricas, caminho_json = self.analisador.gerar_relatorio_artefatos(
            imagem_rgb, resultados, self.dir_saida
        )

        print(f"[OK] Pipeline Requisito 2 concluído para {self.caminho_figura} {imagem_rgb.shape}")
        print(f"     Áudios WAV salvos em: {dir_wav}/")
        print(f"     Métricas salvas em:   {caminho_json}")
        print()
        self._imprimir_tabela_resumo(metricas)

        return resultados, metricas

    @staticmethod
    def _imprimir_tabela_resumo(metricas: list[MetricasSinal]) -> None:
        """Tabela com as principais métricas de cada sinal (geometria, aderência e sístole)."""
        # Formato de cada coluna: '<N' alinha à esquerda em N caracteres, '>N' à direita,
        # '.Kf' mostra K casas decimais. Cabeçalho e linhas usam as mesmas larguras.
        cabecalho = [
            f"{'Sinal':<12}",
            f"{'Plot (px)':<11}",
            f"{'Dur (s)':>7}",
            f"{'Ader(%)':>8}",
            f"{'Faixa (%)':<17}",
            f"{'RMS Sis':>8}",
            f"{'Pico Sis':>9}",
            f"{'E[90-170]':>10}",
            f"{'E[170-500]':>11}",
        ]
        print(" ".join(cabecalho))
        print("-" * 102)

        for m in metricas:
            tamanho_plot = f"{m['largura_plot_px']}x{m['altura_plot_px']:<6}"
            faixa = f"[{m['amplitude_min_pct']:5.1f}, {m['amplitude_max_pct']:5.1f}]"
            colunas = [
                f"{m['rotulo']:<12}",
                tamanho_plot,
                f"{m['duracao_s']:>7.3f}",
                f"{m['taxa_aderencia_mascara_pct']:>8.1f}",
                f"{faixa:<17}",
                f"{m['rms_sistole_pct']:>7.2f}%",
                f"{m['freq_pico_sistole_hz']:>7.1f}Hz",
                f"{m['energia_sistole_90_170hz_pct']:>9.1f}%",
                f"{m['energia_sistole_170_500hz_pct']:>10.1f}%",
            ]
            print(" ".join(colunas))


if __name__ == "__main__":
    PipelineRequisito2().executar()
