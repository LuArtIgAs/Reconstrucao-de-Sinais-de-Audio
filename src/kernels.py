import numpy as np


class Kernels:
    """Fábrica de máscaras (kernels) 2D para testes do Requisito 1 e pipeline do Requisito 2."""

    @staticmethod
    def _eh_inteiro(valor):
        return isinstance(valor, (int, np.integer)) and not isinstance(valor, bool)

    @classmethod
    def identidade(cls, tamanho=3):
        if not cls._eh_inteiro(tamanho) or tamanho < 1 or tamanho % 2 == 0:
            raise ValueError("tamanho da identidade deve ser inteiro ímpar positivo.")
        h = np.zeros((tamanho, tamanho), dtype=np.float64)
        h[tamanho // 2, tamanho // 2] = 1.0
        return h

    @classmethod
    def media(cls, altura=3, largura=None):
        largura = altura if largura is None else largura
        if not cls._eh_inteiro(altura) or not cls._eh_inteiro(largura) or altura < 1 or largura < 1:
            raise ValueError("dimensões do kernel devem ser inteiros positivos.")
        return np.full((altura, largura), 1.0 / (altura * largura), dtype=np.float64)

    @classmethod
    def gaussiano(cls, tamanho=3, sigma=1.0):
        if not cls._eh_inteiro(tamanho) or tamanho < 1 or tamanho % 2 == 0:
            raise ValueError("tamanho do gaussiano deve ser inteiro ímpar positivo.")
        sigma_f = float(sigma)
        if not np.isfinite(sigma_f) or sigma_f <= 0.0:
            raise ValueError("sigma deve ser finito e positivo.")
        denom = 2.0 * (sigma_f**2)
        if denom == 0.0:
            return cls.identidade(tamanho)
        raio = tamanho // 2
        eixo = np.arange(-raio, raio + 1, dtype=np.float64)
        xx, yy = np.meshgrid(eixo, eixo)
        h = np.exp(-(xx**2 + yy**2) / denom)
        return h / np.sum(h)

    @staticmethod
    def sobel_x():
        return np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], dtype=np.float64)

    @staticmethod
    def sobel_y():
        return np.array([[-1, -2, -1], [0, 0, 0], [1, 2, 1]], dtype=np.float64)

    @staticmethod
    def laplaciano():
        return np.array([[0, 1, 0], [1, -4, 1], [0, 1, 0]], dtype=np.float64)
