from pathlib import Path
import time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.ndimage import convolve, correlate  # SOMENTE para validação numérica

from src import Correlacao2D, FiltroEspacial, Kernels, ManipuladorImagem

RAIZ_PROJETO = Path(__file__).resolve().parent


class ValidadorRequisito1:
    """Valida matematicamente a correlação 2D e aplica filtros nas imagens do projeto."""

    NOMES_COMPARATIVO = {
        "Shapes.png": "comparativo_shapes.png",
        "testpat.1k.color2.tif": "comparativo_testpat.png",
        "Figure1.png": "comparativo_figure1.png",
    }

    def __init__(self, dir_saida=None):
        self.dir_saida = (
            RAIZ_PROJETO / "resultados" / "requisito1" if dir_saida is None else Path(dir_saida)
        )
        self.filtro = FiltroEspacial()

    def validar_matematica(self):
        rng = np.random.default_rng(0)
        img = rng.integers(0, 256, (37, 53))

        # 1. Kernels ímpares, pares, retangulares e maior que a imagem (correlação e convolução)
        for forma in [(3, 3), (2, 2), (1, 5), (3, 7), (4, 4), (2, 5), (41, 55)]:
            h = rng.standard_normal(forma)
            ref = correlate(img.astype(float), h, mode="constant", cval=0)
            rapida = Correlacao2D.correlacionar(img, h, didatica=False)
            assert rapida.shape == img.shape and rapida.dtype == np.float64
            assert np.allclose(rapida, ref), f"Falha versão rápida para kernel {forma}"

            ref_conv = convolve(img.astype(float), h, mode="constant", cval=0)
            conv_rapida = Correlacao2D.convolucionar(img, h, didatica=False)
            assert np.allclose(conv_rapida, ref_conv), f"Falha convolução rápida para kernel {forma}"

            if forma[0] <= 7:
                didatica = Correlacao2D.correlacionar(img, h, didatica=True)
                assert np.allclose(didatica, ref), f"Falha versão didática para kernel {forma}"
                conv_did = Correlacao2D.convolucionar(img, h, didatica=True)
                assert np.allclose(conv_did, ref_conv), f"Falha convolução didática para kernel {forma}"

        # 2. Teste do impulso -> prova que é correlação (kernel rotacionado 180°)
        impulso = np.zeros((7, 7))
        impulso[3, 3] = 1.0
        h = np.arange(1, 10).reshape(3, 3)
        assert np.array_equal(Correlacao2D.correlacionar(impulso, h)[2:5, 2:5], h[::-1, ::-1])
        assert np.array_equal(Correlacao2D.convolucionar(impulso, h)[2:5, 2:5], h)

        # 3. Identidade, RGBA, (H, W, 1), validação numérica e abs_norm em constante
        assert np.allclose(Correlacao2D.correlacionar(img, Kernels.identidade(3)), img)
        img_rgba = rng.integers(0, 256, (15, 20, 4), dtype=np.uint8)
        res_rgba = Correlacao2D.correlacionar(img_rgba, Kernels.media(3))
        assert res_rgba.shape == (15, 20, 3)

        gx1, gy1, mag1 = self.filtro.sobel(np.ones((8, 8, 1)))
        assert gx1.shape == gy1.shape == mag1.shape == (8, 8)
        assert np.array_equal(Kernels.gaussiano(3, 1e-200), Kernels.identidade(3))
        assert int(ManipuladorImagem.para_uint8(np.full((4, 4), 100.0), modo="abs_norm").max()) == 255
        for fn in (
            lambda: Kernels.gaussiano(3, float("nan")),
            lambda: Kernels.gaussiano(2.1, 1.0),
            lambda: Correlacao2D.correlacionar(np.zeros((5, 5, 0)), Kernels.media(3)),
        ):
            try:
                fn()
                raise AssertionError("Entrada inválida deveria lançar ValueError.")
            except ValueError:
                pass

        print("[OK] Validação matemática (correlação e convolução em kernels variados, impulso, identidade, RGBA e bordas).")

    def validar_exemplos_imagens(self):
        # Shapes.png: quina (100, 428) e canto (0, 0) com média 3x3
        shapes = ManipuladorImagem.carregar(RAIZ_PROJETO / "Shapes.png", modo="RGB")
        media_shapes = self.filtro.media(shapes, 3)
        assert np.isclose(media_shapes[100, 428, 0], 5 * 255 / 9)
        assert np.isclose(media_shapes[0, 0, 0], 4 * 255 / 9)

        # testpat.1k.color2.tif: pixel (677, 204) com média 3x3
        testpat = ManipuladorImagem.carregar(RAIZ_PROJETO / "testpat.1k.color2.tif", modo="RGB")
        media_testpat = self.filtro.media(testpat, 3)
        assert np.allclose(media_testpat[677, 204], [502 / 9, 502 / 9, 1942 / 9])

        # Comparação de tempo (didática vs rápida) em recorte 128x128
        recorte = ManipuladorImagem.para_cinza(shapes[:128, :128])
        k = Kernels.gaussiano(5, sigma=1.0)
        t0 = time.perf_counter()
        r_did = Correlacao2D.correlacionar(recorte, k, didatica=True)
        t_did = time.perf_counter() - t0

        t0 = time.perf_counter()
        r_rap = Correlacao2D.correlacionar(recorte, k, didatica=False)
        t_rap = time.perf_counter() - t0

        assert np.allclose(r_did, r_rap)
        print(
            f"[OK] Exemplos numéricos conferidos | 128x128 Gauss 5x5: "
            f"didática={t_did:.4f}s, rápida={t_rap:.5f}s ({t_did / max(t_rap, 1e-9):.0f}x mais rápida)."
        )

    def _salvar_comparativo(self, nome_arq, img, m3, m9, gauss, gx, gy, mag, lap):
        destino = self.dir_saida / "figuras_relatorio" / self.NOMES_COMPARATIVO[nome_arq]
        destino.parent.mkdir(parents=True, exist_ok=True)

        paineis = [
            ("Original", img, None),
            ("Média 3×3", ManipuladorImagem.para_uint8(m3, "clip"), None),
            ("Média 9×9 (efeito zero padding)", ManipuladorImagem.para_uint8(m9, "clip"), None),
            ("Gaussiano 5×5 (σ=1,2)", ManipuladorImagem.para_uint8(gauss, "clip"), None),
            ("Sobel |Gx|", ManipuladorImagem.para_uint8(gx, "abs_norm"), "gray"),
            ("Sobel |Gy|", ManipuladorImagem.para_uint8(gy, "abs_norm"), "gray"),
            ("Sobel Magnitude √(Gx²+Gy²)", ManipuladorImagem.para_uint8(mag, "abs_norm"), "gray"),
            ("Laplaciano (|L|)", ManipuladorImagem.para_uint8(lap, "abs_norm"), "gray"),
        ]

        h, w = img.shape[:2]
        fig, axes = plt.subplots(2, 4, figsize=(16, 7.5), constrained_layout=True)
        fig.suptitle(f"Comparativo de Filtros Espaciais — {nome_arq} ({h}×{w})", fontsize=14, fontweight="bold")
        for ax, (titulo, dados, cmap) in zip(axes.ravel(), paineis):
            ax.imshow(dados, cmap=cmap)
            ax.set_title(titulo, fontsize=10)
            ax.set_xticks([])
            ax.set_yticks([])
        fig.savefig(destino, dpi=140)
        plt.close(fig)

    def aplicar_filtros_imagens(self):
        imagens = ["Shapes.png", "testpat.1k.color2.tif", "Figure1.png"]
        for nome_arq in imagens:
            caminho = RAIZ_PROJETO / nome_arq
            img = ManipuladorImagem.carregar(caminho, modo="RGB")
            base = self.dir_saida / caminho.stem

            m3 = self.filtro.media(img, 3)
            m9 = self.filtro.media(img, 9)
            gauss = self.filtro.gaussiano(img, 5, sigma=1.2)
            gx, gy, mag = self.filtro.sobel(img)
            lap = self.filtro.laplaciano(img)

            ManipuladorImagem.salvar(self.filtro.aplicar(img, Kernels.identidade(3)), base / "identidade.png")
            ManipuladorImagem.salvar(m3, base / "media_3x3.png")
            ManipuladorImagem.salvar(m9, base / "media_9x9.png")
            ManipuladorImagem.salvar(self.filtro.media(img, 1, 5), base / "media_1x5.png")
            ManipuladorImagem.salvar(gauss, base / "gaussiano_5x5.png")
            ManipuladorImagem.salvar(gx, base / "sobel_gx.png", modo="abs_norm")
            ManipuladorImagem.salvar(gy, base / "sobel_gy.png", modo="abs_norm")
            ManipuladorImagem.salvar(mag, base / "sobel_magnitude.png", modo="abs_norm")
            ManipuladorImagem.salvar(lap, base / "laplaciano.png", modo="abs_norm")

            self._salvar_comparativo(nome_arq, img, m3, m9, gauss, gx, gy, mag, lap)
            print(f"[OK] Filtros aplicados em {nome_arq} {img.shape} -> {base}/")

    def executar(self):
        self.validar_matematica()
        self.validar_exemplos_imagens()
        self.aplicar_filtros_imagens()


if __name__ == "__main__":
    ValidadorRequisito1().executar()
