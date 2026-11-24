import numpy as np

from .correlacao import Correlacao2D
from .imagem import ManipuladorImagem
from .kernels import Kernels


class FiltroEspacial:
    """Filtros espaciais de alto nível apoiados em Correlacao2D (prontos para o Requisito 2)."""

    def __init__(self, didatica=False):
        self.didatica = didatica

    def aplicar(self, imagem, kernel):
        return Correlacao2D.correlacionar(imagem, kernel, didatica=self.didatica)

    def media(self, imagem, altura=3, largura=None):
        return self.aplicar(imagem, Kernels.media(altura, largura))

    def gaussiano(self, imagem, tamanho=5, sigma=1.0):
        return self.aplicar(imagem, Kernels.gaussiano(tamanho, sigma))

    def sobel(self, imagem):
        """Retorna (gx, gy, magnitude) em float64 sobre a imagem em escala de cinza."""
        cinza = ManipuladorImagem.para_cinza(imagem)
        gx = self.aplicar(cinza, Kernels.sobel_x())
        gy = self.aplicar(cinza, Kernels.sobel_y())
        magnitude = np.hypot(gx, gy)
        return gx, gy, magnitude

    def laplaciano(self, imagem, diagonal=False):
        """Retorna resposta do Laplaciano em float64 sobre a imagem em escala de cinza."""
        cinza = ManipuladorImagem.para_cinza(imagem)
        return self.aplicar(cinza, Kernels.laplaciano(diagonal=diagonal))
