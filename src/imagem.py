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
        """Converte RGB/RGBA ou (H, W, 1) para luminância 2D (ITU-R 601) em float64."""
        img = np.asarray(imagem, dtype=np.float64)
        if img.ndim == 2:
            return img
        if img.ndim == 3 and img.shape[2] == 1:
            return img[:, :, 0]
        if img.ndim == 3 and img.shape[2] >= 3:
            return 0.299 * img[:, :, 0] + 0.587 * img[:, :, 1] + 0.114 * img[:, :, 2]
        raise ValueError("imagem deve ser 2D ou 3D com 1 ou ao menos 3 canais.")

    @staticmethod
    def para_uint8(matriz, modo="clip"):
        """Converte resultado float64 para uint8 conforme o tipo de filtro.

        Modos:
          - 'clip': filtros passa-baixa / identidade (soma dos pesos ~ 1).
          - 'abs_norm': filtros derivativos (|x| escalonado por max(|x|) para [0, 255]).
        """
        arr = np.asarray(matriz, dtype=np.float64)

        if modo == "clip":
            return np.clip(np.round(arr), 0, 255).astype(np.uint8)

        if modo == "abs_norm":
            abs_val = np.abs(arr)
            vmax = float(abs_val.max()) if abs_val.size > 0 else 0.0
            if vmax < 1e-12:
                return np.zeros(arr.shape, dtype=np.uint8)
            return np.round(255.0 * abs_val / vmax).astype(np.uint8)

        raise ValueError(f"modo de exportação desconhecido: {modo}")

    @classmethod
    def salvar(cls, matriz, caminho, modo="clip"):
        destino = Path(caminho)
        destino.parent.mkdir(parents=True, exist_ok=True)
        img_u8 = cls.para_uint8(matriz, modo=modo)
        if img_u8.ndim == 3 and img_u8.shape[2] == 1:
            img_u8 = img_u8[:, :, 0]
        Image.fromarray(img_u8).save(destino)
        return destino
