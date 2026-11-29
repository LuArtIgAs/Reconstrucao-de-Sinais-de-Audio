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
        if img.ndim == 3 and img.shape[2] == 0:
            raise ValueError("imagem 3D deve possuir ao menos 1 canal.")

        return img, h

    @staticmethod
    def zero_padding(imagem_2d, kh, kw, pad_top=None, pad_left=None):
        """Cria moldura manual de zeros (sem np.pad) com âncora padrão em (kh//2, kw//2)."""
        altura, largura = imagem_2d.shape
        pad_top = kh // 2 if pad_top is None else pad_top
        pad_left = kw // 2 if pad_left is None else pad_left

        padded = np.zeros((altura + kh - 1, largura + kw - 1), dtype=np.float64)
        padded[pad_top : pad_top + altura, pad_left : pad_left + largura] = imagem_2d
        return padded

    @classmethod
    def _correlacionar_canal_didatica(cls, canal, kernel, pad_top=None, pad_left=None):
        """Laços explícitos por pixel (i, j) e elemento do kernel (u, v)."""
        altura, largura = canal.shape
        kh, kw = kernel.shape
        padded = cls.zero_padding(canal, kh, kw, pad_top=pad_top, pad_left=pad_left)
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
    def _correlacionar_canal_rapida(cls, canal, kernel, pad_top=None, pad_left=None):
        """Laços sobre os deslocamentos (u, v) do kernel somando fatias deslocadas."""
        altura, largura = canal.shape
        kh, kw = kernel.shape
        padded = cls.zero_padding(canal, kh, kw, pad_top=pad_top, pad_left=pad_left)
        saida = np.zeros((altura, largura), dtype=np.float64)

        for u in range(kh):
            for v in range(kw):
                saida += kernel[u, v] * padded[u : u + altura, v : v + largura]
        return saida

    @classmethod
    def _executar(cls, img, h, didatica=False, pad_top=None, pad_left=None):
        # 1. Escolhe qual implementação usar
        if didatica:
            fn = cls._correlacionar_canal_didatica
        else:
            fn = cls._correlacionar_canal_rapida

        # 2. Se for escala de cinza (H, W), aplica direto
        if img.ndim == 2:
            return fn(img, h, pad_top=pad_top, pad_left=pad_left)

        # 3. Se for colorida (H, W, C), filtra cada canal separadamente
        canais = []
        num_canais = img.shape[2]  # ex: 3 para RGB
        for c in range(num_canais):
            canal_2d = img[:, :, c]
            canal_filtrado = fn(canal_2d, h, pad_top=pad_top, pad_left=pad_left)
            canais.append(canal_filtrado)

        # 4. Remonta a imagem 3D (H, W, C)
        return np.stack(canais, axis=2)

    @classmethod
    def correlacionar(cls, imagem, kernel, didatica=False):
        """Aplica correlação 2D não normalizada com zero padding; retorna float64."""
        img, h = cls._preparar(imagem, kernel)
        return cls._executar(img, h, didatica=didatica)

    @classmethod
    def convolucionar(cls, imagem, kernel, didatica=False):
        """Convolução 2D via correlação com kernel rotacionado em 180° e âncora ajustada para kernels pares."""
        img, h = cls._preparar(imagem, kernel)
        kh, kw = h.shape
        return cls._executar(
            img,
            h[::-1, ::-1],
            didatica=didatica,
            pad_top=(kh - 1) // 2,
            pad_left=(kw - 1) // 2,
        )
