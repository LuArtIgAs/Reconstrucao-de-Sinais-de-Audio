"""Filtros espaciais de alto nível (média, Gaussiano, Sobel, Laplaciano).

Fachada fina sobre :class:`~src.correlacao.Correlacao2D`: cada método só
escolhe o kernel certo. É a interface que o Requisito 2 usa para reaproveitar
o Requisito 1.
"""

import numpy as np

from .correlacao import Correlacao2D
from .imagem import ManipuladorImagem
from .kernels import Kernels


class FiltroEspacial:
    """Filtros espaciais de alto nível apoiados em Correlacao2D (prontos para o Requisito 2)."""

    def __init__(self, didatica: bool = False) -> None:
        """
        Args:
            didatica: Se True, todas as correlações usam a versão com laços
                explícitos (lenta, mas espelha a fórmula).
        """
        self.didatica = didatica

    def aplicar(self, imagem: np.ndarray, kernel: np.ndarray) -> np.ndarray:
        """Correlaciona ``imagem`` com um kernel arbitrário; retorna float64."""
        return Correlacao2D.correlacionar(imagem, kernel, didatica=self.didatica)

    def media(self, imagem: np.ndarray, altura: int = 3, largura: int | None = None) -> np.ndarray:
        """Suavização por média ``altura x largura`` (quadrada se ``largura`` for None)."""
        return self.aplicar(imagem, Kernels.media(altura, largura))

    def gaussiano(self, imagem: np.ndarray, tamanho: int = 5, sigma: float = 1.0) -> np.ndarray:
        """Suavização Gaussiana ``tamanho x tamanho`` com desvio ``sigma``."""
        return self.aplicar(imagem, Kernels.gaussiano(tamanho, sigma))

    def sobel(self, imagem: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Gradiente de Sobel sobre a imagem em escala de cinza.

        Bordas são uma propriedade da intensidade, não da cor, por isso a
        imagem é convertida para cinza antes.

        Returns:
            ``(gx, gy, magnitude)`` em float64, com ``magnitude = sqrt(gx² + gy²)``.
        """
        cinza = ManipuladorImagem.para_cinza(imagem)
        gx = self.aplicar(cinza, Kernels.sobel_x())
        gy = self.aplicar(cinza, Kernels.sobel_y())
        magnitude = np.hypot(gx, gy)
        return gx, gy, magnitude

    def laplaciano(self, imagem: np.ndarray) -> np.ndarray:
        """Resposta do Laplaciano (float64, com sinal) sobre a imagem em escala de cinza."""
        cinza = ManipuladorImagem.para_cinza(imagem)
        return self.aplicar(cinza, Kernels.laplaciano())
