"""Pacote do trabalho de PDI: reconstrução de sinais de áudio a partir de imagens.

Requisito 1 (correlação 2D do zero):
    kernels.py    -> Kernels           (fábrica de máscaras)
    correlacao.py -> Correlacao2D      (correlação/convolução com zero padding manual)
    imagem.py     -> ManipuladorImagem (E/S de imagens e conversões)
    filtros.py    -> FiltroEspacial    (média, Gaussiano, Sobel, Laplaciano)

Requisito 2 (pipeline de reconstrução de áudio):
    segmentacao.py       -> SegmentadorGraficos, RoiGrafico         (Etapas 1–2)
    extracao_audio.py    -> ExtratorSinalAudio, SinalReconstruido   (Etapas 3–5)
    analise_espectral.py -> AnalisadorAudio                         (figuras e métricas)
"""

from .analise_espectral import AnalisadorAudio
from .correlacao import Correlacao2D
from .extracao_audio import ExtratorSinalAudio, SinalReconstruido
from .filtros import FiltroEspacial
from .imagem import ManipuladorImagem
from .kernels import Kernels
from .segmentacao import RoiGrafico, SegmentadorGraficos

__all__ = [
    "Correlacao2D",
    "Kernels",
    "ManipuladorImagem",
    "FiltroEspacial",
    "RoiGrafico",
    "SegmentadorGraficos",
    "SinalReconstruido",
    "ExtratorSinalAudio",
    "AnalisadorAudio",
]
