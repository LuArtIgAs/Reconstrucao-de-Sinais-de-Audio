import numpy as np


class Kernels:
    """Fábrica de máscaras (kernels) 2D para testes do Requisito 1 e pipeline do Requisito 2."""

    @staticmethod
    def identidade(tamanho=3):
        if tamanho < 1 or tamanho % 2 == 0:
            raise ValueError("tamanho da identidade deve ser ímpar positivo.")
        h = np.zeros((tamanho, tamanho), dtype=np.float64)
        h[tamanho // 2, tamanho // 2] = 1.0
        return h

    @staticmethod
    def media(altura=3, largura=None):
        largura = altura if largura is None else largura
        if altura < 1 or largura < 1:
            raise ValueError("dimensões do kernel devem ser positivas.")
        return np.full((altura, largura), 1.0 / (altura * largura), dtype=np.float64)

    @staticmethod
    def gaussiano(tamanho=3, sigma=1.0):
        if tamanho < 1 or tamanho % 2 == 0:
            raise ValueError("tamanho do gaussiano deve ser ímpar positivo.")
        if sigma <= 0:
            raise ValueError("sigma deve ser positivo.")
        raio = tamanho // 2
        eixo = np.arange(-raio, raio + 1, dtype=np.float64)
        xx, yy = np.meshgrid(eixo, eixo)
        h = np.exp(-(xx**2 + yy**2) / (2.0 * sigma**2))
        return h / np.sum(h)

    @staticmethod
    def sobel_x():
        return np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], dtype=np.float64)

    @staticmethod
    def sobel_y():
        return np.array([[-1, -2, -1], [0, 0, 0], [1, 2, 1]], dtype=np.float64)

    @staticmethod
    def laplaciano(diagonal=False):
        if diagonal:
            return np.array([[1, 1, 1], [1, -8, 1], [1, 1, 1]], dtype=np.float64)
        return np.array([[0, 1, 0], [1, -4, 1], [0, 1, 0]], dtype=np.float64)
