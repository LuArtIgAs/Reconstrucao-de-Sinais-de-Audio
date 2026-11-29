"""Entrada e saída de imagens: carregar, converter para cinza e exportar com segurança.

Toda a matemática do projeto trabalha em float64. Este módulo faz a ponte
entre arquivos de imagem (uint8) e essas matrizes.
"""

from pathlib import Path

import numpy as np
from PIL import Image

# Pesos de luminância da recomendação ITU-R BT.601 (o olho é mais sensível ao verde).
PESO_R, PESO_G, PESO_B = 0.299, 0.587, 0.114

# Abaixo deste máximo, a matriz é considerada toda nula (evita dividir por ~0).
EPS_MAXIMO_NULO = 1e-12


class ManipuladorImagem:
    """Leitura, conversão de espaço de cor e exportação segura de matrizes para imagem."""

    @staticmethod
    def carregar(caminho: str | Path, modo: str = "RGB") -> np.ndarray:
        """Carrega uma imagem do disco como matriz uint8.

        Args:
            caminho: Arquivo de imagem (PNG, TIFF, ...).
            modo: Modo do Pillow para conversão (``'RGB'``, ``'RGBA'`` ou ``'L'``).

        Returns:
            ``(H, W)`` se ``modo == 'L'``; senão ``(H, W, C)``. A matriz é uma
            cópia gravável, independente do buffer do Pillow.
        """
        with Image.open(caminho) as im:
            im_conv = im.convert(modo)
            arr = np.frombuffer(im_conv.tobytes(), dtype=np.uint8)
            largura, altura = im_conv.size  # Pillow devolve (largura, altura)
            if modo == "L":
                return arr.reshape((altura, largura)).copy()
            return arr.reshape((altura, largura, len(im_conv.getbands()))).copy()

    @staticmethod
    def para_cinza(imagem: np.ndarray) -> np.ndarray:
        """Converte para luminância 2D em float64.

        Aceita imagem já em cinza ``(H, W)``, ``(H, W, 1)`` ou RGB/RGBA (o alfa
        é ignorado).

        Raises:
            ValueError: Se a forma da imagem não for suportada.
        """
        img = np.asarray(imagem, dtype=np.float64)
        if img.ndim == 2:
            return img
        if img.ndim == 3 and img.shape[2] == 1:
            return img[:, :, 0]
        if img.ndim == 3 and img.shape[2] >= 3:
            return PESO_R * img[:, :, 0] + PESO_G * img[:, :, 1] + PESO_B * img[:, :, 2]
        raise ValueError("imagem deve ser 2D ou 3D com 1 ou ao menos 3 canais.")

    @staticmethod
    def para_uint8(matriz: np.ndarray, modo: str = "clip") -> np.ndarray:
        """Converte o resultado float64 de um filtro para uint8 exibível.

        Modos:
          - ``'clip'``: para filtros passa-baixa / identidade (soma dos pesos ~ 1).
            A saída já está em [0, 255]; basta arredondar e cortar o excesso.
          - ``'abs_norm'``: para filtros derivativos (Sobel, Laplaciano), cuja
            saída tem valores negativos e faixa arbitrária. Usa ``|x|`` e escala
            o maior valor para 255.

        Raises:
            ValueError: Se ``modo`` for desconhecido.
        """
        arr = np.asarray(matriz, dtype=np.float64)

        if modo == "clip":
            return np.clip(np.round(arr), 0, 255).astype(np.uint8)

        if modo == "abs_norm":
            abs_val = np.abs(arr)
            vmax = float(abs_val.max()) if abs_val.size > 0 else 0.0
            if vmax < EPS_MAXIMO_NULO:
                return np.zeros(arr.shape, dtype=np.uint8)
            return np.round(255.0 * abs_val / vmax).astype(np.uint8)

        raise ValueError(f"modo de exportação desconhecido: {modo}")

    @classmethod
    def salvar(cls, matriz: np.ndarray, caminho: str | Path, modo: str = "clip") -> Path:
        """Converte para uint8 (ver :meth:`para_uint8`) e grava em disco.

        Cria as pastas intermediárias se necessário.

        Returns:
            Caminho do arquivo gravado.
        """
        destino = Path(caminho)
        destino.parent.mkdir(parents=True, exist_ok=True)
        img_u8 = cls.para_uint8(matriz, modo=modo)
        # Pillow não aceita (H, W, 1); reduz para (H, W).
        if img_u8.ndim == 3 and img_u8.shape[2] == 1:
            img_u8 = img_u8[:, :, 0]
        Image.fromarray(img_u8).save(destino)
        return destino
