"""Fábrica de kernels (máscaras) 2D usados nos Requisitos 1 e 2.

Todos os kernels são devolvidos como ``np.ndarray`` float64, prontos para serem
passados a :class:`~src.correlacao.Correlacao2D`.
"""

import numpy as np


class Kernels:
    """Fábrica de máscaras (kernels) 2D para testes do Requisito 1 e pipeline do Requisito 2."""

    # ------------------------------------------------------------------
    # Validação
    # ------------------------------------------------------------------
    @staticmethod
    def _eh_inteiro(valor: object) -> bool:
        """Retorna True se ``valor`` for inteiro (Python ou NumPy).

        ``bool`` é subclasse de ``int`` em Python, então é excluído
        explicitamente para que ``Kernels.media(True)`` não seja aceito.
        """
        return isinstance(valor, (int, np.integer)) and not isinstance(valor, bool)

    @classmethod
    def _validar_impar_positivo(cls, tamanho: int, nome: str) -> None:
        """Lança ``ValueError`` se ``tamanho`` não for um inteiro ímpar positivo.

        Kernels quadrados centrados precisam de lado ímpar para que exista um
        pixel central bem definido (a âncora).
        """
        if not cls._eh_inteiro(tamanho) or tamanho < 1 or tamanho % 2 == 0:
            raise ValueError(f"tamanho {nome} deve ser inteiro ímpar positivo.")

    # ------------------------------------------------------------------
    # Kernels passa-baixa / identidade (soma dos pesos = 1)
    # ------------------------------------------------------------------
    @classmethod
    def identidade(cls, tamanho: int = 3) -> np.ndarray:
        """Kernel que devolve a própria imagem: 1 no centro e 0 no resto.

        Args:
            tamanho: Lado do kernel quadrado (inteiro ímpar positivo).

        Raises:
            ValueError: Se ``tamanho`` não for inteiro ímpar positivo.
        """
        cls._validar_impar_positivo(tamanho, "da identidade")
        h = np.zeros((tamanho, tamanho), dtype=np.float64)
        h[tamanho // 2, tamanho // 2] = 1.0
        return h

    @classmethod
    def media(cls, altura: int = 3, largura: int | None = None) -> np.ndarray:
        """Kernel de média (box filter) ``altura x largura``.

        Aceita dimensões pares e retangulares (ex.: 1x5), pois a correlação
        trata a âncora de kernels pares.

        Args:
            altura: Número de linhas do kernel.
            largura: Número de colunas; se ``None``, usa ``altura`` (kernel quadrado).

        Raises:
            ValueError: Se alguma dimensão não for inteiro positivo.
        """
        largura = altura if largura is None else largura
        if not cls._eh_inteiro(altura) or not cls._eh_inteiro(largura) or altura < 1 or largura < 1:
            raise ValueError("dimensões do kernel devem ser inteiros positivos.")
        return np.full((altura, largura), 1.0 / (altura * largura), dtype=np.float64)

    @classmethod
    def gaussiano(cls, tamanho: int = 3, sigma: float = 1.0) -> np.ndarray:
        """Kernel Gaussiano 2D normalizado (soma dos pesos = 1).

        Args:
            tamanho: Lado do kernel quadrado (inteiro ímpar positivo).
            sigma: Desvio padrão em pixels (finito e > 0).

        Raises:
            ValueError: Se ``tamanho`` ou ``sigma`` forem inválidos.
        """
        cls._validar_impar_positivo(tamanho, "do gaussiano")
        sigma_f = float(sigma)
        if not np.isfinite(sigma_f) or sigma_f <= 0.0:
            raise ValueError("sigma deve ser finito e positivo.")

        denom = 2.0 * (sigma_f**2)
        # Um sigma minúsculo (ex.: 1e-200) é válido, mas sigma**2 sofre underflow
        # para 0.0 e a exponencial viraria 0/0 = NaN. No limite sigma -> 0 a
        # Gaussiana tende ao impulso, então devolvemos a identidade.
        if denom == 0.0:
            return cls.identidade(tamanho)

        raio = tamanho // 2
        eixo = np.arange(-raio, raio + 1, dtype=np.float64)
        xx, yy = np.meshgrid(eixo, eixo)
        h = np.exp(-(xx**2 + yy**2) / denom)
        return h / np.sum(h)

    # ------------------------------------------------------------------
    # Kernels derivativos (soma dos pesos = 0)
    # ------------------------------------------------------------------
    @staticmethod
    def sobel_x() -> np.ndarray:
        """Sobel horizontal: responde a bordas verticais (variação ao longo de x)."""
        return np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], dtype=np.float64)

    @staticmethod
    def sobel_y() -> np.ndarray:
        """Sobel vertical: responde a bordas horizontais (variação ao longo de y)."""
        return np.array([[-1, -2, -1], [0, 0, 0], [1, 2, 1]], dtype=np.float64)

    @staticmethod
    def laplaciano() -> np.ndarray:
        """Laplaciano de 4 vizinhos: aproximação discreta da segunda derivada."""
        return np.array([[0, 1, 0], [1, -4, 1], [0, 1, 0]], dtype=np.float64)
