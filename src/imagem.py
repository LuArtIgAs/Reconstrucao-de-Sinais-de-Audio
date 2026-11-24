from pathlib import Path
import numpy as np
from PIL import Image


class ManipuladorImagem:
    """Leitura, conversão de espaço de cor e exportação segura de matrizes para imagem."""

    @staticmethod
    def carregar(caminho, modo="RGB"):
        """Carrega imagem garantindo modo explícito ('RGB' ou 'L') em uint8."""
        with Image.open(caminho) as im:
            im_conv = im.convert(modo)
            arr = np.frombuffer(im_conv.tobytes(), dtype=np.uint8)
            largura, altura = im_conv.size
            if modo == "L":
                return arr.reshape((altura, largura)).copy()
            return arr.reshape((altura, largura, len(im_conv.getbands()))).copy()

    @staticmethod
    def para_cinza(imagem):
        """Converte RGB/RGBA para luminância 2D (ITU-R 601) em float64."""
        img = np.asarray(imagem, dtype=np.float64)
        if img.ndim == 2:
            return img
        if img.ndim == 3 and img.shape[2] >= 3:
            return 0.299 * img[:, :, 0] + 0.587 * img[:, :, 1] + 0.114 * img[:, :, 2]
        raise ValueError("imagem deve ser 2D ou 3D com ao menos 3 canais.")

    @staticmethod
    def para_uint8(matriz, modo="clip", escala_max=None):
        """Converte resultado float64 para uint8 conforme o tipo de filtro.

        Modos:
          - 'clip': filtros passa-baixa / identidade (soma dos pesos ~ 1).
          - 'abs_norm': filtros derivativos (|x| normalizado para [0, 255]).
          - 'abs_fixa': filtros derivativos com escala fixa (ex: 1020 para Sobel).
          - 'sinal': mapeia 0 -> 128 preservando bordas positivas e negativas.
        """
        arr = np.asarray(matriz, dtype=np.float64)

        if modo == "clip":
            return np.clip(np.round(arr), 0, 255).astype(np.uint8)

        if modo == "abs_norm":
            abs_val = np.abs(arr)
            vmin, vmax = abs_val.min(), abs_val.max()
            if vmax - vmin < 1e-12:
                return np.zeros(arr.shape, dtype=np.uint8)
            norm = 255.0 * (abs_val - vmin) / (vmax - vmin)
            return np.round(norm).astype(np.uint8)

        if modo == "abs_fixa":
            if not escala_max or escala_max <= 0:
                raise ValueError("escala_max positiva é obrigatória no modo 'abs_fixa'.")
            norm = 255.0 * np.abs(arr) / escala_max
            return np.clip(np.round(norm), 0, 255).astype(np.uint8)

        if modo == "sinal":
            limite = escala_max if escala_max else max(np.max(np.abs(arr)), 1e-12)
            norm = 128.0 + 127.0 * (arr / limite)
            return np.clip(np.round(norm), 0, 255).astype(np.uint8)

        raise ValueError(f"modo de exportação desconhecido: {modo}")

    @classmethod
    def salvar(cls, matriz, caminho, modo="clip", escala_max=None):
        destino = Path(caminho)
        destino.parent.mkdir(parents=True, exist_ok=True)
        img_u8 = cls.para_uint8(matriz, modo=modo, escala_max=escala_max)
        Image.fromarray(img_u8).save(destino)
        return destino
