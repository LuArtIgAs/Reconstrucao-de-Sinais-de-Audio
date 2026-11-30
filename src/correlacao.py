"""
Requisito 1: correlação e convolução 2D implementadas do zero.
"""

import numpy as np


class Correlacao2D:
    """Correlação e convolução 2D não normalizadas no domínio do espaço (do zero)."""

    @staticmethod
    def _preparar(imagem: np.ndarray, kernel: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Converte imagem e kernel para float64 e valida as formas.

        Imagens RGBA perdem o canal alfa: transparência não é intensidade e
        não deve ser filtrada.
        """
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
    def zero_padding(
        imagem_2d: np.ndarray,
        kh: int,
        kw: int,
        pad_top: int | None = None,
        pad_left: int | None = None,
    ) -> np.ndarray:
        """Moldura de zeros em volta da imagem

        A matriz resultante tem ``(H + kh - 1, W + kw - 1)``: é o tamanho
        mínimo para o kernel visitar todos os pixels da imagem original e a
        saída manter o mesmo tamanho da entrada.

        imagem_2d: Canal único ``(H, W)``.
        kh, kw: Altura e largura do kernel.
        pad_top, pad_left: Quantos zeros ficam acima / à esquerda. O padrão
        ``(kh // 2, kw // 2)`` coloca a âncora no centro do kernel; para
        kernels pares a âncora fica no centro "inferior-direito".
        Matriz float64 com a imagem copiada para dentro da moldura.
        """

        altura, largura = imagem_2d.shape
        pad_top = kh // 2 if pad_top is None else pad_top
        pad_left = kw // 2 if pad_left is None else pad_left

        padded = np.zeros((altura + kh - 1, largura + kw - 1), dtype=np.float64)
        padded[pad_top : pad_top + altura, pad_left : pad_left + largura] = imagem_2d
        return padded

    @classmethod
    def _correlacionar_canal_didatica(
        cls,
        canal: np.ndarray,
        kernel: np.ndarray,
        pad_top: int | None = None,
        pad_left: int | None = None,
    ) -> np.ndarray:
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
    def _correlacionar_canal_rapida(
        cls,
        canal: np.ndarray,
        kernel: np.ndarray,
        pad_top: int | None = None,
        pad_left: int | None = None,
    ) -> np.ndarray:
        """
        Em vez de percorrer cada pixel, percorre cada peso ``h(u, v)`` (só
        ``kh·kw`` iterações) e soma, de uma vez, a imagem inteira deslocada de
        ``(u, v)`` multiplicada por esse peso.
        O NumPy faz a parte pesada.
        """
        altura, largura = canal.shape
        kh, kw = kernel.shape
        padded = cls.zero_padding(canal, kh, kw, pad_top=pad_top, pad_left=pad_left)
        saida = np.zeros((altura, largura), dtype=np.float64)

        for u in range(kh):
            for v in range(kw):
                saida += kernel[u, v] * padded[u : u + altura, v : v + largura]
        return saida

    @classmethod
    def _executar(
        cls,
        img: np.ndarray,
        h: np.ndarray,
        didatica: bool = False,
        pad_top: int | None = None,
        pad_left: int | None = None,
    ) -> np.ndarray:
        """Aplica a correlação em imagem cinza ``(H, W)`` ou colorida ``(H, W, C)``.

        Imagens coloridas são filtradas canal a canal, de forma independente.
        """
        correlacionar_canal = (
            cls._correlacionar_canal_didatica if didatica else cls._correlacionar_canal_rapida
        )

        if img.ndim == 2:
            return correlacionar_canal(img, h, pad_top=pad_top, pad_left=pad_left)

        num_canais = img.shape[2]
        canais_filtrados = [
            correlacionar_canal(img[:, :, c], h, pad_top=pad_top, pad_left=pad_left)
            for c in range(num_canais)
        ]
        return np.stack(canais_filtrados, axis=2)

    @classmethod
    def correlacionar(cls, imagem: np.ndarray, kernel: np.ndarray, didatica: bool = False) -> np.ndarray:
        """Correlação 2D não normalizada com zero padding.

        imagem: Matriz 2D (cinza), 3D RGB ou RGBA (o alfa é descartado).
        kernel: Matriz 2D não vazia, de qualquer tamanho (inclusive par ou
            maior que a imagem).
        didatica: Se True, usa a versão com 4 laços explícitos (lenta).

        Matriz float64 com a mesma altura/largura da imagem (sem recorte de
        faixa: valores negativos ou acima de 255 são preservados).
        """
        img, h = cls._preparar(imagem, kernel)
        return cls._executar(img, h, didatica=didatica)

    @classmethod
    def convolucionar(cls, imagem: np.ndarray, kernel: np.ndarray, didatica: bool = False) -> np.ndarray:
        """Convolução 2D = correlação com o kernel rotacionado em 180°.

        Ao girar um kernel de tamanho par, o centro "inferior-direito" vira
        "superior-esquerdo". Por isso o padding passa a ser ``(k - 1) // 2``
        em vez de ``k // 2``
        """
        img, h = cls._preparar(imagem, kernel)
        kh, kw = h.shape
        kernel_rotacionado_180 = h[::-1, ::-1]
        return cls._executar(
            img,
            kernel_rotacionado_180,
            didatica=didatica,
            pad_top=(kh - 1) // 2,
            pad_left=(kw - 1) // 2,
        )
