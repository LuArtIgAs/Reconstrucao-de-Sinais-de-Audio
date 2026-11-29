"""Validação do Requisito 1 (correlação 2D do zero) e geração das figuras de filtros.

Uso::

    python testar_requisito1.py

Três blocos, executados em ordem:

1. ``validar_matematica``: compara a implementação própria com o SciPy
   (usado SOMENTE como gabarito) em kernels ímpares, pares, retangulares e
   maiores que a imagem, mais casos de borda (impulso, RGBA, entradas inválidas).
2. ``validar_exemplos_imagens``: confere valores calculados à mão em pixels
   específicos das imagens do enunciado e mede o ganho da versão rápida.
3. ``aplicar_filtros_imagens``: aplica todos os filtros nas 3 imagens e salva
   os resultados em ``resultados/requisito1/``.
"""

import time
from collections.abc import Callable
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # Backend sem janela: gera arquivos mesmo sem display.
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np
from scipy.ndimage import convolve, correlate  # SOMENTE para validação numérica

from src import Correlacao2D, FiltroEspacial, Kernels, ManipuladorImagem

RAIZ_PROJETO = Path(__file__).resolve().parent

IMAGENS_ENTRADA = ["Shapes.png", "testpat.1k.color2.tif", "Figure1.png"]

# A versão didática (4 laços em Python) é lenta; só é testada em kernels pequenos.
ALTURA_MAX_KERNEL_DIDATICA = 7


def _esperar_value_error(funcao: Callable[[], object]) -> None:
    """Falha se ``funcao()`` NÃO lançar ``ValueError``."""
    try:
        funcao()
    except ValueError:
        return
    raise AssertionError("Entrada inválida deveria lançar ValueError.")


class ValidadorRequisito1:
    """Valida matematicamente a correlação 2D e aplica filtros nas imagens do projeto."""

    NOMES_COMPARATIVO = {
        "Shapes.png": "comparativo_shapes.png",
        "testpat.1k.color2.tif": "comparativo_testpat.png",
        "Figure1.png": "comparativo_figure1.png",
    }

    def __init__(self, dir_saida: str | Path | None = None) -> None:
        self.dir_saida = (
            RAIZ_PROJETO / "resultados" / "requisito1" if dir_saida is None else Path(dir_saida)
        )
        self.filtro = FiltroEspacial()

    # ------------------------------------------------------------------
    # 1. Validação matemática contra o SciPy
    # ------------------------------------------------------------------
    def validar_matematica(self) -> None:
        """Compara correlação/convolução com ``scipy.ndimage`` e testa casos de borda."""
        rng = np.random.default_rng(0)  # Semente fixa: teste reprodutível.
        img = rng.integers(0, 256, (37, 53))

        # 1. Kernels ímpares, pares, retangulares e maior que a imagem (correlação e convolução).
        #    mode="constant", cval=0 no SciPy equivale ao nosso zero padding.
        for forma in [(3, 3), (2, 2), (1, 5), (3, 7), (4, 4), (2, 5), (41, 55)]:
            h = rng.standard_normal(forma)
            ref = correlate(img.astype(float), h, mode="constant", cval=0)
            rapida = Correlacao2D.correlacionar(img, h, didatica=False)
            assert rapida.shape == img.shape and rapida.dtype == np.float64
            assert np.allclose(rapida, ref), f"Falha versão rápida para kernel {forma}"

            ref_conv = convolve(img.astype(float), h, mode="constant", cval=0)
            conv_rapida = Correlacao2D.convolucionar(img, h, didatica=False)
            assert np.allclose(conv_rapida, ref_conv), f"Falha convolução rápida para kernel {forma}"

            if forma[0] <= ALTURA_MAX_KERNEL_DIDATICA:
                didatica = Correlacao2D.correlacionar(img, h, didatica=True)
                assert np.allclose(didatica, ref), f"Falha versão didática para kernel {forma}"
                conv_did = Correlacao2D.convolucionar(img, h, didatica=True)
                assert np.allclose(conv_did, ref_conv), f"Falha convolução didática para kernel {forma}"

        # 2. Teste do impulso: correlacionar um impulso devolve o kernel GIRADO 180°;
        #    convolucionar devolve o kernel original. É isso que distingue as duas operações.
        impulso = np.zeros((7, 7))
        impulso[3, 3] = 1.0
        h = np.arange(1, 10).reshape(3, 3)
        assert np.array_equal(Correlacao2D.correlacionar(impulso, h)[2:5, 2:5], h[::-1, ::-1])
        assert np.array_equal(Correlacao2D.convolucionar(impulso, h)[2:5, 2:5], h)

        # 3. Identidade, RGBA (alfa descartado), (H, W, 1) e casos numéricos extremos.
        assert np.allclose(Correlacao2D.correlacionar(img, Kernels.identidade(3)), img)
        img_rgba = rng.integers(0, 256, (15, 20, 4), dtype=np.uint8)
        res_rgba = Correlacao2D.correlacionar(img_rgba, Kernels.media(3))
        assert res_rgba.shape == (15, 20, 3)

        gx1, gy1, mag1 = self.filtro.sobel(np.ones((8, 8, 1)))
        assert gx1.shape == gy1.shape == mag1.shape == (8, 8)
        # sigma minúsculo: sigma² sofre underflow para 0 e o kernel deve virar a identidade.
        assert np.array_equal(Kernels.gaussiano(3, 1e-200), Kernels.identidade(3))
        # abs_norm em matriz constante: o máximo vira 255 (sem divisão por zero).
        assert int(ManipuladorImagem.para_uint8(np.full((4, 4), 100.0), modo="abs_norm").max()) == 255

        # 4. Entradas inválidas precisam ser rejeitadas com ValueError.
        _esperar_value_error(lambda: Kernels.gaussiano(3, float("nan")))
        _esperar_value_error(lambda: Kernels.gaussiano(2.1, 1.0))
        _esperar_value_error(lambda: Correlacao2D.correlacionar(np.zeros((5, 5, 0)), Kernels.media(3)))

        print("[OK] Validação matemática (correlação e convolução em kernels variados, impulso, identidade, RGBA e bordas).")

    # ------------------------------------------------------------------
    # 2. Exemplos numéricos do enunciado + desempenho
    # ------------------------------------------------------------------
    def validar_exemplos_imagens(self) -> None:
        """Confere pixels calculados à mão e compara o tempo das versões didática e rápida."""
        # Shapes.png, média 3x3 (canal R):
        #  - pixel (100, 428) numa quina: 5 dos 9 vizinhos valem 255 -> 5*255/9;
        #  - pixel (0, 0) no canto: só 4 vizinhos existem dentro da imagem (o resto
        #    é padding zero), todos com 255 -> 4*255/9.
        shapes = ManipuladorImagem.carregar(RAIZ_PROJETO / "Shapes.png", modo="RGB")
        media_shapes = self.filtro.media(shapes, 3)
        assert np.isclose(media_shapes[100, 428, 0], 5 * 255 / 9)
        assert np.isclose(media_shapes[0, 0, 0], 4 * 255 / 9)

        # testpat.1k.color2.tif: pixel (677, 204) com média 3x3 (valores do enunciado).
        testpat = ManipuladorImagem.carregar(RAIZ_PROJETO / "testpat.1k.color2.tif", modo="RGB")
        media_testpat = self.filtro.media(testpat, 3)
        assert np.allclose(media_testpat[677, 204], [502 / 9, 502 / 9, 1942 / 9])

        # Comparação de tempo (didática vs rápida) em recorte 128x128.
        recorte = ManipuladorImagem.para_cinza(shapes[:128, :128])
        kernel = Kernels.gaussiano(5, sigma=1.0)

        inicio = time.perf_counter()
        resultado_didatica = Correlacao2D.correlacionar(recorte, kernel, didatica=True)
        tempo_didatica = time.perf_counter() - inicio

        inicio = time.perf_counter()
        resultado_rapida = Correlacao2D.correlacionar(recorte, kernel, didatica=False)
        tempo_rapida = time.perf_counter() - inicio

        assert np.allclose(resultado_didatica, resultado_rapida)
        print(
            f"[OK] Exemplos numéricos conferidos | 128x128 Gauss 5x5: "
            f"didática={tempo_didatica:.4f}s, rápida={tempo_rapida:.5f}s "
            f"({tempo_didatica / max(tempo_rapida, 1e-9):.0f}x mais rápida)."
        )

    # ------------------------------------------------------------------
    # 3. Aplicação dos filtros e figuras
    # ------------------------------------------------------------------
    def _salvar_comparativo(
        self,
        nome_arq: str,
        img: np.ndarray,
        media_3x3: np.ndarray,
        media_9x9: np.ndarray,
        gaussiano: np.ndarray,
        sobel_gx: np.ndarray,
        sobel_gy: np.ndarray,
        sobel_mag: np.ndarray,
        laplaciano: np.ndarray,
    ) -> None:
        """Mosaico 2x4 com a imagem original e os resultados de cada filtro."""
        destino = self.dir_saida / "figuras_relatorio" / self.NOMES_COMPARATIVO[nome_arq]
        destino.parent.mkdir(parents=True, exist_ok=True)

        # Passa-baixa usam 'clip'; derivativos usam 'abs_norm' em cinza (ver ManipuladorImagem.para_uint8).
        paineis = [
            ("Original", img, None),
            ("Média 3×3", ManipuladorImagem.para_uint8(media_3x3, "clip"), None),
            ("Média 9×9 (efeito zero padding)", ManipuladorImagem.para_uint8(media_9x9, "clip"), None),
            ("Gaussiano 5×5 (σ=1,2)", ManipuladorImagem.para_uint8(gaussiano, "clip"), None),
            ("Sobel |Gx|", ManipuladorImagem.para_uint8(sobel_gx, "abs_norm"), "gray"),
            ("Sobel |Gy|", ManipuladorImagem.para_uint8(sobel_gy, "abs_norm"), "gray"),
            ("Sobel Magnitude √(Gx²+Gy²)", ManipuladorImagem.para_uint8(sobel_mag, "abs_norm"), "gray"),
            ("Laplaciano (|L|)", ManipuladorImagem.para_uint8(laplaciano, "abs_norm"), "gray"),
        ]

        altura, largura = img.shape[:2]
        fig, axes = plt.subplots(2, 4, figsize=(16, 7.5), constrained_layout=True)
        fig.suptitle(f"Comparativo de Filtros Espaciais — {nome_arq} ({altura}×{largura})", fontsize=14, fontweight="bold")
        for ax, (titulo, dados, cmap) in zip(axes.ravel(), paineis):
            ax.imshow(dados, cmap=cmap)
            ax.set_title(titulo, fontsize=10)
            ax.set_xticks([])
            ax.set_yticks([])
        fig.savefig(destino, dpi=140)
        plt.close(fig)

    def aplicar_filtros_imagens(self) -> None:
        """Aplica todos os filtros nas imagens de entrada e salva PNGs individuais + mosaico."""
        for nome_arq in IMAGENS_ENTRADA:
            caminho = RAIZ_PROJETO / nome_arq
            img = ManipuladorImagem.carregar(caminho, modo="RGB")
            base = self.dir_saida / caminho.stem

            media_3x3 = self.filtro.media(img, 3)
            media_9x9 = self.filtro.media(img, 9)
            gaussiano = self.filtro.gaussiano(img, 5, sigma=1.2)
            sobel_gx, sobel_gy, sobel_mag = self.filtro.sobel(img)
            laplaciano = self.filtro.laplaciano(img)

            # Passa-baixa: modo padrão 'clip'.
            ManipuladorImagem.salvar(self.filtro.aplicar(img, Kernels.identidade(3)), base / "identidade.png")
            ManipuladorImagem.salvar(media_3x3, base / "media_3x3.png")
            ManipuladorImagem.salvar(media_9x9, base / "media_9x9.png")
            ManipuladorImagem.salvar(self.filtro.media(img, 1, 5), base / "media_1x5.png")
            ManipuladorImagem.salvar(gaussiano, base / "gaussiano_5x5.png")
            # Derivativos: valores negativos e faixa arbitrária -> 'abs_norm'.
            ManipuladorImagem.salvar(sobel_gx, base / "sobel_gx.png", modo="abs_norm")
            ManipuladorImagem.salvar(sobel_gy, base / "sobel_gy.png", modo="abs_norm")
            ManipuladorImagem.salvar(sobel_mag, base / "sobel_magnitude.png", modo="abs_norm")
            ManipuladorImagem.salvar(laplaciano, base / "laplaciano.png", modo="abs_norm")

            self._salvar_comparativo(
                nome_arq,
                img,
                media_3x3=media_3x3,
                media_9x9=media_9x9,
                gaussiano=gaussiano,
                sobel_gx=sobel_gx,
                sobel_gy=sobel_gy,
                sobel_mag=sobel_mag,
                laplaciano=laplaciano,
            )
            print(f"[OK] Filtros aplicados em {nome_arq} {img.shape} -> {base}/")

    def executar(self) -> None:
        """Roda os três blocos de validação em sequência."""
        self.validar_matematica()
        self.validar_exemplos_imagens()
        self.aplicar_filtros_imagens()


if __name__ == "__main__":
    ValidadorRequisito1().executar()
