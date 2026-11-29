from dataclasses import dataclass
import numpy as np
from scipy.ndimage import binary_dilation, label

from .imagem import ManipuladorImagem


@dataclass
class RoiGrafico:
    """Metadados geométricos e imagens segmentadas de um subgráfico de Figure1.png."""

    nome: str
    rotulo: str
    t_inicio: float
    t_fim: float
    bbox_plot: tuple[int, int, int, int]    # (y0, y1, x0, x1) da área útil do gráfico
    roi_painel: np.ndarray                  # Recorte completo do painel (inclui eixos/ticks)
    roi_plot: np.ndarray                    # Recorte da área útil do traçado (RGB uint8)
    y_zero: float                           # Linha y = 0 relativa ao topo de roi_plot
    px_por_100pct: float                    # Escala vertical em pixels por 100% de amplitude
    dx_grade: float                         # Espaçamento horizontal entre ticks (px)
    n_intervalos_tempo: int                 # Quantidade de intervalos temporais detectados
    duracao_s: float                        # Duração total estimada em segundos
    mapa_azul: np.ndarray                   # Proeminência azul (sem grade/eixos, ainda com textos)
    mascara_curva: np.ndarray               # Máscara booleana somente da curva principal
    mascara_textos_removidos: np.ndarray    # Máscara booleana dos rótulos/ruídos azuis removidos
    mapa_curva_limpa: np.ndarray            # Mapa float64 da curva isolada (fundo 0)


class SegmentadorGraficos:
    """Etapas 1 e 2 do Requisito 2: segmentação automática de ROIs e remoção de grade/eixos/textos."""

    ESPEC_SUBGRAFICOS = [
        ("normal", "(a) Normal", 5.665, 6.165),
        ("still", "(b) Still", 1.345, 1.845),
        ("vsd", "(c) VSD", 1.085, 1.585),
    ]
    PASSO_GRADE_S = 0.050

    def __init__(self, limiar_azul=20.0, area_min_curva_frac=0.05, largura_min_curva_frac=0.45):
        self.limiar_azul = float(limiar_azul)
        self.area_min_curva_frac = float(area_min_curva_frac)
        self.largura_min_curva_frac = float(largura_min_curva_frac)

    @staticmethod
    def _agrupar_indices(indices, folga=2):
        """Agrupa índices 1D contíguos (tolerando lacunas até `folga`) retornando lista de arrays."""
        if len(indices) == 0:
            return []

        grupos = []
        grupo_atual = [indices[0]]

        for indice in indices[1:]:
            distancia = indice - grupo_atual[-1]
            if distancia <= folga:
                grupo_atual.append(indice)
            else:
                grupos.append(np.array(grupo_atual))
                grupo_atual = [indice]

        grupos.append(np.array(grupo_atual))
        return grupos

    @staticmethod
    def _proeminencia_azul(rgb):
        """Calcula proeminência azul P_B = max(0, B - max(R, G)), zerando elementos acromáticos."""
        r = rgb[:, :, 0].astype(np.float64)
        g = rgb[:, :, 1].astype(np.float64)
        b = rgb[:, :, 2].astype(np.float64)
        return np.maximum(0.0, b - np.maximum(r, g))

    @staticmethod
    def _garantir_rgb(imagem):
        """Garante matriz RGB (H, W, 3), descartando canal alfa em imagens RGBA."""
        if imagem.ndim != 3 or imagem.shape[2] < 3:
            raise ValueError("imagem deve ser 3D com ao menos 3 canais (RGB ou RGBA).")
        return imagem[:, :, :3]

    def detectar_faixas_paineis(self, imagem_rgb):
        """Detecta automaticamente as 3 faixas verticais dos painéis (a), (b) e (c), excluindo legenda."""
        cinza = ManipuladorImagem.para_cinza(self._garantir_rgb(imagem_rgb))
        # Localiza dinamicamente a faixa cinza à esquerda dos gráficos (independente de margem lateral)
        col_nao_branco = np.mean(cinza < 248.0, axis=0)
        cols_ativos = np.where(col_nao_branco > 0.55)[0]
        if len(cols_ativos) == 0:
            raise RuntimeError("Não foi possível localizar a margem esquerda dos painéis.")
        x_ini = int(cols_ativos[0])
        x_fim = min(cinza.shape[1], x_ini + 16)
        faixa_esquerda = cinza[:, x_ini:x_fim].mean(axis=1)
        linhas_painel = np.where(faixa_esquerda < 248.0)[0]
        grupos = self._agrupar_indices(linhas_painel, folga=5)

        paineis = []
        for grp in grupos:
            if len(grp) >= 120:
                paineis.append((int(grp[0]), int(grp[-1])))

        if len(paineis) != 3:
            raise RuntimeError(
                f"Esperados 3 painéis em Figure1.png, mas foram detectados {len(paineis)}: {paineis}"
            )
        return paineis

    def _detectar_area_util(self, painel_rgb):
        """Localiza a região branca do gráfico, as linhas da grade e os parâmetros de escala."""
        rgb = self._garantir_rgb(painel_rgb)
        cinza = ManipuladorImagem.para_cinza(rgb)
        acrom = (rgb.max(axis=2).astype(np.int16) - rgb.min(axis=2).astype(np.int16)) < 20

        # 1. Extensão vertical da área útil branca (exclui barra inferior cinza de legenda/ticks)
        mediana_linha = np.median(cinza[:, 40:-15], axis=1)
        linhas_brancas = np.where(mediana_linha > 248.0)[0]
        if len(linhas_brancas) == 0:
            raise RuntimeError("Não foi possível localizar o fundo branco da área útil do gráfico.")
        ry0, ry1 = int(linhas_brancas[0]), int(linhas_brancas[-1])

        faixa_g = cinza[ry0 : ry1 + 1]
        faixa_acrom = acrom[ry0 : ry1 + 1]

        # 2. Linhas verticais de grade (incluindo eixos esquerdo e direito do gráfico)
        frac_v = np.mean(faixa_acrom & (faixa_g < 240.0), axis=0)
        cols_grade = np.where(frac_v > 0.45)[0]
        grupos_v = self._agrupar_indices(cols_grade, folga=2)
        centros_v = [float(np.mean(g)) for g in grupos_v if 15 < np.mean(g) < rgb.shape[1] - 3]

        if len(centros_v) < 2:
            raise RuntimeError("Não foi possível detectar as linhas verticais de grade do gráfico.")

        x0 = int(round(centros_v[0]))
        x1 = int(round(centros_v[-1]))
        diffs_v = np.diff(centros_v)
        dx_grade = float(np.median(diffs_v))
        n_intervalos = int(round((centros_v[-1] - centros_v[0]) / dx_grade))
        duracao_s = n_intervalos * self.PASSO_GRADE_S

        # 3. Linhas horizontais de grade dentro de [x0, x1] (+75%, +50%, +25%, [0%], -25%, -50%, -75%)
        plot_g = cinza[ry0 : ry1 + 1, x0 : x1 + 1]
        plot_acrom = acrom[ry0 : ry1 + 1, x0 : x1 + 1]
        frac_h = np.mean(plot_acrom & (plot_g < 240.0), axis=1)
        linhas_h = np.where(frac_h > 0.45)[0]
        grupos_h = self._agrupar_indices(linhas_h, folga=2)
        centros_h = [float(np.mean(g)) for g in grupos_h if 5 < np.mean(g) < plot_g.shape[0] - 5]

        if len(centros_h) < 4:
            raise RuntimeError(f"Linhas horizontais de grade insuficientes: {centros_h}")

        # Valida pelo passo mediano que as extremas realmente cobrem 6 intervalos (+75% a -75%)
        passo_h = float(np.median(np.diff(centros_h)))
        n_passos_h = int(round((centros_h[-1] - centros_h[0]) / passo_h))
        if n_passos_h != 6:
            raise RuntimeError(
                f"Esperados 6 intervalos verticais (+75% a -75%), mas detectados {n_passos_h}: {centros_h}"
            )

        y_zero = 0.5 * (centros_h[0] + centros_h[-1])
        px_por_25pct = (centros_h[-1] - centros_h[0]) / 6.0
        px_por_100pct = 4.0 * px_por_25pct

        return (
            (ry0, ry1, x0, x1),
            y_zero,
            px_por_100pct,
            dx_grade,
            n_intervalos,
            duracao_s,
        )

    def _remover_textos_e_ruidos(self, mapa_azul):
        """Isola a curva principal removendo rótulos azuis ('S1', 'S2', 'systole', 'SM', 'VSD')."""
        mascara_bruta = mapa_azul > self.limiar_azul
        if not np.any(mascara_bruta):
            raise RuntimeError("Nenhum pixel azul encontrado na ROI do gráfico.")

        # Ponte horizontal curta (3x15 px) reconecta segmentos da curva partidos por oclusões
        # verticais estreitas sem fundir rótulos de texto isolados acima da curva.
        ligada = binary_dilation(mascara_bruta, structure=np.ones((3, 15), dtype=bool))
        rotulos, n_comp = label(ligada, structure=np.ones((3, 3), dtype=np.int8))

        largura_total = mapa_azul.shape[1]
        areas = np.bincount((rotulos * mascara_bruta).ravel())[1:]
        area_max = int(areas.max())

        mascara_curva = np.zeros_like(mascara_bruta, dtype=bool)
        for comp_id in range(1, n_comp + 1):
            comp_mask = mascara_bruta & (rotulos == comp_id)
            if not np.any(comp_mask):
                continue
            ys, xs = np.where(comp_mask)
            area = len(ys)
            largura_comp = int(xs.max() - xs.min() + 1)
            # Mantém o(s) componente(s) de grande extensão horizontal/área que formam a curva
            eh_curva = (largura_comp >= self.largura_min_curva_frac * largura_total) or (
                area >= self.area_min_curva_frac * area_max and largura_comp >= 0.15 * largura_total
            )
            if eh_curva:
                mascara_curva[ys, xs] = True

        # Caso extremo: garante ao menos o maior componente conexo
        if not np.any(mascara_curva):
            maior_id = int(np.argmax(areas)) + 1
            mascara_curva = mascara_bruta & (rotulos == maior_id)

        mascara_textos = mascara_bruta & (~mascara_curva)
        mapa_curva_limpa = np.where(mascara_curva, mapa_azul, 0.0)
        return mascara_curva, mascara_textos, mapa_curva_limpa

    def segmentar(self, imagem_rgb):
        """Executa Etapas 1 e 2 completas em Figure1.png e retorna os 3 objetos RoiGrafico."""
        rgb = self._garantir_rgb(imagem_rgb)
        paineis = self.detectar_faixas_paineis(rgb)
        rois = []

        for (y0_p, y1_p), (nome, rotulo, t_ini, _t_fim_ref) in zip(paineis, self.ESPEC_SUBGRAFICOS):
            painel_rgb = rgb[y0_p : y1_p + 1, :, :].copy()
            (
                (ry0, ry1, x0, x1),
                y_zero,
                px_por_100pct,
                dx_grade,
                n_intervalos,
                duracao_s,
            ) = self._detectar_area_util(painel_rgb)

            roi_plot = painel_rgb[ry0 : ry1 + 1, x0 : x1 + 1, :].copy()
            mapa_azul = self._proeminencia_azul(roi_plot)
            mascara_curva, mascara_textos, mapa_curva_limpa = self._remover_textos_e_ruidos(mapa_azul)

            rois.append(
                RoiGrafico(
                    nome=nome,
                    rotulo=rotulo,
                    t_inicio=t_ini,
                    t_fim=round(t_ini + duracao_s, 6),
                    bbox_plot=(y0_p + ry0, y0_p + ry1, x0, x1),
                    roi_painel=painel_rgb,
                    roi_plot=roi_plot,
                    y_zero=y_zero,
                    px_por_100pct=px_por_100pct,
                    dx_grade=dx_grade,
                    n_intervalos_tempo=n_intervalos,
                    duracao_s=duracao_s,
                    mapa_azul=mapa_azul,
                    mascara_curva=mascara_curva,
                    mascara_textos_removidos=mascara_textos,
                    mapa_curva_limpa=mapa_curva_limpa,
                )
            )

        return rois
