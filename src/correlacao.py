import numpy as np


class Correlacao2D:
    """Correlação e convolução 2D não normalizadas no domínio do espaço (do zero)."""

    @staticmethod
    def _preparar(imagem, kernel):
        img = np.asarray(imagem, dtype=np.float64)
        h = np.asarray(kernel, dtype=np.float64)

        if h.ndim != 2 or h.size == 0:
            raise ValueError("kernel deve ser uma matriz 2D não vazia.")
        if img.ndim == 3 and img.shape[2] == 4:
            img = img[:, :, :3]
        if img.ndim not in (2, 3):
            raise ValueError("imagem deve ser 2D (cinza) ou 3D (H, W, C).")

        return img, h

    @staticmethod
    def zero_padding(imagem_2d, kh, kw):
        """Cria moldura manual de zeros (sem np.pad) com âncora em (kh//2, kw//2)."""
        altura, largura = imagem_2d.shape
        pad_top, pad_left = kh // 2, kw // 2

        padded = np.zeros((altura + kh - 1, largura + kw - 1), dtype=np.float64)
        padded[pad_top : pad_top + altura, pad_left : pad_left + largura] = imagem_2d
        return padded

    @classmethod
    def _correlacionar_canal_didatica(cls, canal, kernel):
        """Laços explícitos por pixel (i, j) e elemento do kernel (u, v)."""
        altura, largura = canal.shape
        kh, kw = kernel.shape
        padded = cls.zero_padding(canal, kh, kw)
        saida = np.zeros((altura, largura), dtype=np.float64)

        for i in range(altura):
            for j in range(largura):
                soma = 0.0
                for u in range(kh):
                    for v in range(kw):
                        soma += kernel[u, v] * padded[i + u, j + v]
                saida[i, j] = soma
        return saida

    @classmethod
    def _correlacionar_canal_rapida(cls, canal, kernel):
        """Laços sobre os deslocamentos (u, v) do kernel somando fatias deslocadas."""
        altura, largura = canal.shape
        kh, kw = kernel.shape
        padded = cls.zero_padding(canal, kh, kw)
        saida = np.zeros((altura, largura), dtype=np.float64)

        for u in range(kh):
            for v in range(kw):
                saida += kernel[u, v] * padded[u : u + altura, v : v + largura]
        return saida

    @classmethod
    def correlacionar(cls, imagem, kernel, didatica=False):
        """Aplica correlação 2D não normalizada com zero padding; retorna float64."""
        img, h = cls._preparar(imagem, kernel)
        fn = cls._correlacionar_canal_didatica if didatica else cls._correlacionar_canal_rapida

        if img.ndim == 2:
            return fn(img, h)

        canais = [fn(img[:, :, c], h) for c in range(img.shape[2])]
        return np.stack(canais, axis=2)

    @classmethod
    def convolucionar(cls, imagem, kernel, didatica=False):
        """Convolução 2D via correlação com o kernel rotacionado em 180°."""
        h_rot = np.asarray(kernel, dtype=np.float64)[::-1, ::-1]
        return cls.correlacionar(imagem, h_rot, didatica=didatica)
