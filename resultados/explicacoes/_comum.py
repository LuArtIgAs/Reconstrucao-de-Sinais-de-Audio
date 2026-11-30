"""Utilitários compartilhados pelos scripts ``gerar_imagens.py`` de cada pasta.

Cada pasta de explicação importa este módulo para:
- achar a raiz do projeto e importar ``src``;
- carregar as imagens de teste e rodar as etapas do pipeline (com cache);
- salvar figuras matplotlib de forma padronizada.
"""

from functools import lru_cache
from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

RAIZ = Path(__file__).resolve().parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from src import (  # noqa: E402
    AnalisadorAudio,
    Correlacao2D,
    ExtratorSinalAudio,
    FiltroEspacial,
    Kernels,
    ManipuladorImagem,
    SegmentadorGraficos,
)

CORES_SINAIS = {"normal": "#1d4ed8", "still": "#0f766e", "vsd": "#b91c1c"}
NOMES = ["normal", "still", "vsd"]

__all__ = [
    "RAIZ", "plt", "np", "salvar", "figura", "shapes", "shapes_cinza", "segmentar", "processar",
    "extrator", "analisador", "Correlacao2D", "ExtratorSinalAudio", "FiltroEspacial", "Kernels",
    "ManipuladorImagem", "SegmentadorGraficos", "AnalisadorAudio", "CORES_SINAIS", "NOMES",
    "anotar_matriz", "recorte_shapes", "testpat", "cabecalho",
]


def salvar(fig, pasta: Path, nome: str) -> None:
    """Grava a figura em ``pasta/nome`` com DPI fixo e fecha."""
    fig.savefig(Path(pasta) / nome, dpi=130, bbox_inches="tight")
    plt.close(fig)
    print("gerado:", Path(pasta).name + "/" + nome)


@lru_cache(maxsize=None)
def figura() -> np.ndarray:
    """``Figure1.png`` em RGB uint8."""
    return ManipuladorImagem.carregar(RAIZ / "Figure1.png")


@lru_cache(maxsize=None)
def shapes() -> np.ndarray:
    """``Shapes.png`` em RGB uint8 (imagem de teste do Requisito 1)."""
    return ManipuladorImagem.carregar(RAIZ / "Shapes.png")


@lru_cache(maxsize=None)
def testpat() -> np.ndarray:
    """``testpat.1k.color2.tif`` em RGB uint8 (padrão de teste colorido 1024x1024)."""
    return ManipuladorImagem.carregar(RAIZ / "testpat.1k.color2.tif")


def shapes_cinza() -> np.ndarray:
    return ManipuladorImagem.para_cinza(shapes())


def recorte_shapes(tam: int = 160) -> np.ndarray:
    """Recorte central de Shapes em cinza (deixa os efeitos dos filtros visíveis)."""
    c = shapes_cinza()
    h, w = c.shape
    y0, x0 = max(0, h // 2 - tam // 2), max(0, w // 2 - tam // 2)
    return c[y0:y0 + tam, x0:x0 + tam]


@lru_cache(maxsize=None)
def segmentar():
    """As 3 ROIs de ``Figure1.png`` (saída de ``SegmentadorGraficos.segmentar``)."""
    return SegmentadorGraficos().segmentar(figura())


def extrator() -> ExtratorSinalAudio:
    """Mesmos parâmetros de ``reconstruir_audio.py``."""
    return ExtratorSinalAudio(fs=5000, tamanho_gauss=3, sigma_gauss=0.8, ganho_pico=0.95)


@lru_cache(maxsize=None)
def processar():
    """Os 3 ``SinalReconstruido`` (sem gravar .wav)."""
    ext = extrator()
    return tuple(ext.processar(r) for r in segmentar())


def analisador() -> AnalisadorAudio:
    return AnalisadorAudio()


def anotar_matriz(ax, m: np.ndarray, fmt: str = "{:.2f}", cmap: str = "coolwarm", vlim=None, fonte=10):
    """Desenha uma matriz pequena como heatmap com o valor escrito em cada célula."""
    if vlim is None:
        v = float(np.max(np.abs(m))) or 1.0
        vlim = (-v, v)
    ax.imshow(m, cmap=cmap, vmin=vlim[0], vmax=vlim[1])
    for (i, j), val in np.ndenumerate(m):
        ax.text(j, i, fmt.format(val), ha="center", va="center", fontsize=fonte,
                color="black", weight="bold")
    ax.set_xticks(range(m.shape[1]))
    ax.set_yticks(range(m.shape[0]))


def cabecalho(arquivo: str) -> Path:
    """Pasta onde o script ``arquivo`` (``__file__``) está; é onde as imagens são salvas."""
    return Path(arquivo).resolve().parent
