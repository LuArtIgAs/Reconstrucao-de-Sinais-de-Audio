"""Requisito 2 — Etapas 1 e 2: segmentar os gráficos e isolar a curva azul.

Etapa 1 (segmentação): localiza em ``Figure1.png`` os 3 painéis (a) Normal,
(b) Still e (c) VSD e, dentro de cada um, a área útil do gráfico. As linhas de
grade detectadas servem de régua: dão a escala de tempo (eixo x) e de
amplitude (eixo y).

Etapa 2 (limpeza): remove grade, eixos e rótulos de texto, deixando só a
curva do fonocardiograma.

    Figure1.png ──► detectar_faixas_paineis ──► _detectar_area_util ──► roi_plot
                                                                          │
              mapa_curva_limpa ◄── _remover_textos_e_ruidos ◄── _proeminencia_azul

Os limiares abaixo foram calibrados para o estilo visual de ``Figure1.png``
(fundo branco, grade cinza, curva e rótulos azuis).
"""

from dataclasses import dataclass
from typing import NamedTuple

import numpy as np
from scipy.ndimage import binary_dilation, label

from .imagem import ManipuladorImagem

# ----------------------------------------------------------------------
# Limiares de intensidade (escala de cinza 0–255)
# ----------------------------------------------------------------------
LIMIAR_BRANCO = 248.0       # Acima disso o pixel é considerado fundo branco.
LIMIAR_LINHA_GRADE = 240.0  # Pixels acromáticos abaixo disso podem ser grade/eixo.
LIMIAR_ACROMATICO = 20      # max(R,G,B) - min(R,G,B) abaixo disso => cinza (sem cor).

# ----------------------------------------------------------------------
# Detecção dos painéis (Etapa 1)
# ----------------------------------------------------------------------
FRAC_COLUNA_MARGEM = 0.55   # Fração mínima de pixels não brancos para a coluna ser a margem cinza.
LARGURA_FAIXA_MARGEM = 16   # Largura (px) da faixa de margem usada para achar os painéis.
FOLGA_LINHAS_PAINEL = 5     # Lacuna máxima (px) entre linhas de um mesmo painel.
ALTURA_MIN_PAINEL = 120     # Painéis têm pelo menos esta altura; descarta legenda e ruído.
NUM_PAINEIS_ESPERADOS = 3

# ----------------------------------------------------------------------
# Detecção da grade (Etapa 1)
# ----------------------------------------------------------------------
# Colunas ignoradas ao medir a mediana de cada linha: a margem esquerda tem os
# rótulos do eixo y e a direita tem a borda do painel.
MARGEM_ESQ_MEDIANA, MARGEM_DIR_MEDIANA = 40, 15
FRAC_PIXELS_GRADE = 0.45    # Uma linha/coluna é grade se >= 45% dos pixels forem cinza escuro.
FOLGA_GRADE = 2             # Linhas de grade com 1–3 px de espessura viram um único grupo.
MARGEM_ESQ_GRADE_V = 15     # Ignora grupos verticais colados na borda esquerda do painel...
MARGEM_DIR_GRADE_V = 3      # ...e na direita (são bordas do painel, não grade).
MARGEM_GRADE_H = 5          # Idem para linhas horizontais no topo/base do plot.
MIN_LINHAS_GRADE_H = 4
# A grade horizontal vai de +75% a -75% em passos de 25% => 6 intervalos.
INTERVALOS_GRADE_H = 6
PCT_POR_INTERVALO_H = 25.0

# ----------------------------------------------------------------------
# Separação curva × textos (Etapa 2)
# ----------------------------------------------------------------------
# Elemento estruturante da dilatação: ponte horizontal curta (3x15 px).
ESTRUTURA_PONTE = np.ones((3, 15), dtype=bool)
# Vizinhança-8 para rotular componentes conexos.
VIZINHANCA_8 = np.ones((3, 3), dtype=np.int8)
FRAC_LARGURA_MIN_SECUNDARIA = 0.15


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


class GeometriaPlot(NamedTuple):
    """Geometria e calibração da área útil de um painel (saída de ``_detectar_area_util``).

    Coordenadas relativas ao painel recortado.
    """

    bbox: tuple[int, int, int, int]  # (y0, y1, x0, x1) da área útil
    y_zero: float                    # Linha de 0% de amplitude, relativa a y0
    px_por_100pct: float             # Pixels verticais que correspondem a 100% de amplitude
    dx_grade: float                  # Distância mediana (px) entre linhas verticais de grade
    n_intervalos: int                # Número de intervalos de tempo entre os eixos
    duracao_s: float                 # n_intervalos * PASSO_GRADE_S


class SegmentadorGraficos:
    """Etapas 1 e 2 do Requisito 2: segmentação automática de ROIs e remoção de grade/eixos/textos."""

    # Painéis na ordem em que aparecem de cima para baixo em Figure1.png:
    # (nome do arquivo, rótulo exibido, início do trecho em s, fim de referência em s).
    # O fim real é recalculado a partir da grade detectada.
    ESPEC_SUBGRAFICOS = [
        ("normal", "(a) Normal", 5.665, 6.165),
        ("still", "(b) Still", 1.345, 1.845),
        ("vsd", "(c) VSD", 1.085, 1.585),
    ]
    # Cada intervalo entre linhas verticais de grade vale 50 ms no gráfico original.
    PASSO_GRADE_S = 0.050

    def __init__(
        self,
        limiar_azul: float = 20.0,
        area_min_curva_frac: float = 0.05,
        largura_min_curva_frac: float = 0.45,
    ) -> None:
        """
        Args:
            limiar_azul: Proeminência azul mínima para um pixel contar como "azul".
            area_min_curva_frac: Área mínima (fração do maior componente) para um
                componente estreito ainda ser aceito como pedaço da curva.
            largura_min_curva_frac: Componentes com largura >= esta fração da
                largura do plot são sempre aceitos como curva.
        """
        self.limiar_azul = float(limiar_azul)
        self.area_min_curva_frac = float(area_min_curva_frac)
        self.largura_min_curva_frac = float(largura_min_curva_frac)

    # ------------------------------------------------------------------
    # Utilitários
    # ------------------------------------------------------------------
    @staticmethod
    def _agrupar_indices(indices: np.ndarray, folga: int = 2) -> list[np.ndarray]:
        """Agrupa índices 1D ordenados em sequências "quase contíguas".

        Dois índices vizinhos ficam no mesmo grupo se a distância entre eles
        for <= ``folga``. Ex.: ``[3, 4, 5, 9, 10]`` com folga 2 vira
        ``[[3, 4, 5], [9, 10]]``. Serve para transformar uma linha de grade de
        2–3 px de espessura em um único grupo.
        """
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
    def _proeminencia_azul(rgb: np.ndarray) -> np.ndarray:
        """Mede quanto cada pixel é "mais azul que vermelho e verde".

        ``P_B = max(0, B - max(R, G))``

        Branco, cinza e preto têm R ≈ G ≈ B, logo P_B ≈ 0: grade, eixos e
        fundo somem de uma vez, sobrando só os elementos azuis (curva e textos).
        """
        r = rgb[:, :, 0].astype(np.float64)
        g = rgb[:, :, 1].astype(np.float64)
        b = rgb[:, :, 2].astype(np.float64)
        return np.maximum(0.0, b - np.maximum(r, g))

    @staticmethod
    def _garantir_rgb(imagem: np.ndarray) -> np.ndarray:
        """Garante matriz RGB ``(H, W, 3)``, descartando canal alfa em imagens RGBA.

        Raises:
            ValueError: Se a imagem não tiver ao menos 3 canais.
        """
        if imagem.ndim != 3 or imagem.shape[2] < 3:
            raise ValueError("imagem deve ser 3D com ao menos 3 canais (RGB ou RGBA).")
        return imagem[:, :, :3]

    @staticmethod
    def _centros_dos_grupos(grupos: list[np.ndarray], minimo: float, maximo: float) -> list[float]:
        """Centro (média) de cada grupo, mantendo só os que ficam em ``(minimo, maximo)``."""
        return [float(np.mean(g)) for g in grupos if minimo < np.mean(g) < maximo]

    # ------------------------------------------------------------------
    # Etapa 1a — encontrar os 3 painéis
    # ------------------------------------------------------------------
    def detectar_faixas_paineis(self, imagem_rgb: np.ndarray) -> list[tuple[int, int]]:
        """Detecta as 3 faixas verticais dos painéis (a), (b) e (c), excluindo a legenda.

        Estratégia: cada painel tem uma margem cinza à esquerda. Primeiro
        acha-se a coluna onde essa margem começa (independente de quanto
        branco haja antes dela); depois, olhando só essa faixa estreita, as
        linhas não brancas formam um bloco por painel.

        Returns:
            Lista ``[(y_inicio, y_fim), ...]`` com exatamente 3 painéis, de cima para baixo.

        Raises:
            RuntimeError: Se a margem não for encontrada ou o número de painéis não for 3.
        """
        cinza = ManipuladorImagem.para_cinza(self._garantir_rgb(imagem_rgb))

        # 1. Coluna onde começa a margem cinza: primeira coluna majoritariamente não branca.
        frac_nao_branco_por_coluna = np.mean(cinza < LIMIAR_BRANCO, axis=0)
        colunas_margem = np.where(frac_nao_branco_por_coluna > FRAC_COLUNA_MARGEM)[0]
        if len(colunas_margem) == 0:
            raise RuntimeError("Não foi possível localizar a margem esquerda dos painéis.")
        x_ini = int(colunas_margem[0])
        x_fim = min(cinza.shape[1], x_ini + LARGURA_FAIXA_MARGEM)

        # 2. Nessa faixa, linhas não brancas consecutivas formam um painel.
        faixa_esquerda = cinza[:, x_ini:x_fim].mean(axis=1)
        linhas_painel = np.where(faixa_esquerda < LIMIAR_BRANCO)[0]
        grupos = self._agrupar_indices(linhas_painel, folga=FOLGA_LINHAS_PAINEL)

        # 3. Blocos baixos demais são legenda ou ruído.
        paineis = [(int(g[0]), int(g[-1])) for g in grupos if len(g) >= ALTURA_MIN_PAINEL]

        if len(paineis) != NUM_PAINEIS_ESPERADOS:
            raise RuntimeError(
                f"Esperados 3 painéis em Figure1.png, mas foram detectados {len(paineis)}: {paineis}"
            )
        return paineis

    # ------------------------------------------------------------------
    # Etapa 1b — área útil e calibração (grade = régua)
    # ------------------------------------------------------------------
    def _detectar_area_util(self, painel_rgb: np.ndarray) -> GeometriaPlot:
        """Localiza a área branca do gráfico e calibra as escalas de tempo e amplitude.

        1. Extensão vertical: linhas cujo pixel mediano é branco.
        2. Grade vertical: colunas com muitos pixels cinza escuros. A primeira
           e a última são os eixos; o espaçamento dá ``dx_grade`` e, com
           ``PASSO_GRADE_S``, a duração do trecho.
        3. Grade horizontal: linhas de +75% a -75%. O ponto médio entre as
           extremas é o 0%, e a distância entre elas (= 150%) dá a escala vertical.

        Raises:
            RuntimeError: Se qualquer elemento da grade não for encontrado ou
                a grade horizontal não tiver exatamente 6 intervalos.
        """
        rgb = self._garantir_rgb(painel_rgb)
        cinza = ManipuladorImagem.para_cinza(rgb)
        # Pixel acromático (branco/cinza/preto) = canais quase iguais.
        # Convertidos para int16 porque em uint8 a subtração daria a volta (ex.: 3 - 5 = 254).
        maior_canal = rgb.max(axis=2).astype(np.int16)
        menor_canal = rgb.min(axis=2).astype(np.int16)
        acromatico = (maior_canal - menor_canal) < LIMIAR_ACROMATICO

        # 1. Extensão vertical da área útil branca (exclui barra inferior cinza de legenda/ticks).
        mediana_linha = np.median(cinza[:, MARGEM_ESQ_MEDIANA:-MARGEM_DIR_MEDIANA], axis=1)
        linhas_brancas = np.where(mediana_linha > LIMIAR_BRANCO)[0]
        if len(linhas_brancas) == 0:
            raise RuntimeError("Não foi possível localizar o fundo branco da área útil do gráfico.")
        ry0, ry1 = int(linhas_brancas[0]), int(linhas_brancas[-1])

        faixa_cinza = cinza[ry0 : ry1 + 1]
        faixa_acromatica = acromatico[ry0 : ry1 + 1]

        # 2. Linhas verticais de grade (incluindo eixos esquerdo e direito do gráfico).
        eh_pixel_grade = faixa_acromatica & (faixa_cinza < LIMIAR_LINHA_GRADE)
        frac_grade_por_coluna = np.mean(eh_pixel_grade, axis=0)
        colunas_grade = np.where(frac_grade_por_coluna > FRAC_PIXELS_GRADE)[0]
        centros_v = self._centros_dos_grupos(
            self._agrupar_indices(colunas_grade, folga=FOLGA_GRADE),
            minimo=MARGEM_ESQ_GRADE_V,
            maximo=rgb.shape[1] - MARGEM_DIR_GRADE_V,
        )
        if len(centros_v) < 2:
            raise RuntimeError("Não foi possível detectar as linhas verticais de grade do gráfico.")

        x0 = int(round(centros_v[0]))
        x1 = int(round(centros_v[-1]))
        # A mediana ignora uma linha de grade eventualmente perdida ou duplicada.
        dx_grade = float(np.median(np.diff(centros_v)))
        n_intervalos = int(round((centros_v[-1] - centros_v[0]) / dx_grade))
        duracao_s = n_intervalos * self.PASSO_GRADE_S

        # 3. Linhas horizontais de grade dentro de [x0, x1] (+75%, +50%, +25%, [0%], -25%, -50%, -75%).
        plot_cinza = cinza[ry0 : ry1 + 1, x0 : x1 + 1]
        plot_acromatico = acromatico[ry0 : ry1 + 1, x0 : x1 + 1]
        eh_pixel_grade_h = plot_acromatico & (plot_cinza < LIMIAR_LINHA_GRADE)
        frac_grade_por_linha = np.mean(eh_pixel_grade_h, axis=1)
        linhas_grade = np.where(frac_grade_por_linha > FRAC_PIXELS_GRADE)[0]
        centros_h = self._centros_dos_grupos(
            self._agrupar_indices(linhas_grade, folga=FOLGA_GRADE),
            minimo=MARGEM_GRADE_H,
            maximo=plot_cinza.shape[0] - MARGEM_GRADE_H,
        )
        if len(centros_h) < MIN_LINHAS_GRADE_H:
            raise RuntimeError(f"Linhas horizontais de grade insuficientes: {centros_h}")

        # As linhas extremas precisam ser +75% e -75% (6 intervalos de 25%).
        # Se faltar uma delas, a escala vertical sairia errada sem aviso.
        passo_h = float(np.median(np.diff(centros_h)))
        n_passos_h = int(round((centros_h[-1] - centros_h[0]) / passo_h))
        if n_passos_h != INTERVALOS_GRADE_H:
            raise RuntimeError(
                f"Esperados 6 intervalos verticais (+75% a -75%), mas detectados {n_passos_h}: {centros_h}"
            )

        y_zero = 0.5 * (centros_h[0] + centros_h[-1])
        px_por_25pct = (centros_h[-1] - centros_h[0]) / float(INTERVALOS_GRADE_H)
        px_por_100pct = (100.0 / PCT_POR_INTERVALO_H) * px_por_25pct

        return GeometriaPlot(
            bbox=(ry0, ry1, x0, x1),
            y_zero=y_zero,
            px_por_100pct=px_por_100pct,
            dx_grade=dx_grade,
            n_intervalos=n_intervalos,
            duracao_s=duracao_s,
        )

    # ------------------------------------------------------------------
    # Etapa 2 — separar a curva dos textos azuis
    # ------------------------------------------------------------------
    def _remover_textos_e_ruidos(self, mapa_azul: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Isola a curva principal removendo rótulos azuis ('S1', 'S2', 'systole', 'SM', 'VSD').

        Curva e textos têm a mesma cor, então a separação é por **forma**: a
        curva atravessa o gráfico de ponta a ponta, e um rótulo é um bloco
        pequeno e isolado.

        1. Binariza o mapa azul.
        2. Dilata com uma "ponte" horizontal para religar trechos da curva
           cortados por oclusões finas (ex.: barras verticais pretas).
        3. Rotula componentes conexos e mantém os largos (ou os de área grande
           e largura razoável).

        Returns:
            ``(mascara_curva, mascara_textos, mapa_curva_limpa)``. As máscaras
            são calculadas sobre os pixels originais (a dilatação só decide o
            agrupamento e não engorda a curva).

        Raises:
            RuntimeError: Se não houver nenhum pixel azul.
        """
        mascara_bruta = mapa_azul > self.limiar_azul
        if not np.any(mascara_bruta):
            raise RuntimeError("Nenhum pixel azul encontrado na ROI do gráfico.")

        # Ponte horizontal curta (3x15 px) reconecta segmentos da curva partidos por oclusões
        # verticais estreitas sem fundir rótulos de texto isolados acima da curva.
        ligada = binary_dilation(mascara_bruta, structure=ESTRUTURA_PONTE)
        rotulos, n_componentes = label(ligada, structure=VIZINHANCA_8)

        largura_total = mapa_azul.shape[1]

        # Área de cada componente, contando só os pixels azuis ORIGINAIS (os que a
        # dilatação acrescentou não contam). Multiplicar pela máscara zera o rótulo
        # desses pixels extras, e o bincount conta quantas vezes cada rótulo aparece.
        rotulo_dos_pixels_azuis = rotulos * mascara_bruta
        contagem_por_rotulo = np.bincount(rotulo_dos_pixels_azuis.ravel())
        areas = contagem_por_rotulo[1:]  # posição 0 = fundo; areas[k] é o componente k + 1
        area_max = int(areas.max())

        mascara_curva = np.zeros_like(mascara_bruta, dtype=bool)
        for comp_id in range(1, n_componentes + 1):
            pixels_do_componente = mascara_bruta & (rotulos == comp_id)
            if not np.any(pixels_do_componente):
                continue
            linhas, colunas = np.where(pixels_do_componente)
            area = len(linhas)
            largura_comp = int(colunas.max() - colunas.min() + 1)

            # Critério de "é curva":
            #  (a) atravessa boa parte do gráfico; ou
            #  (b) é um pedaço substancial (área) e não é estreito como um rótulo
            #      (cobre o caso de uma oclusão partir a curva em dois).
            eh_largo = largura_comp >= self.largura_min_curva_frac * largura_total
            eh_pedaco_grande = (
                area >= self.area_min_curva_frac * area_max
                and largura_comp >= FRAC_LARGURA_MIN_SECUNDARIA * largura_total
            )
            if eh_largo or eh_pedaco_grande:
                mascara_curva[linhas, colunas] = True

        # Caso extremo: garante ao menos o maior componente conexo.
        if not np.any(mascara_curva):
            maior_id = int(np.argmax(areas)) + 1  # +1 desfaz o deslocamento de areas = contagem[1:]
            mascara_curva = mascara_bruta & (rotulos == maior_id)

        mascara_textos = mascara_bruta & (~mascara_curva)
        mapa_curva_limpa = np.where(mascara_curva, mapa_azul, 0.0)
        return mascara_curva, mascara_textos, mapa_curva_limpa

    # ------------------------------------------------------------------
    # Ponto de entrada das Etapas 1 e 2
    # ------------------------------------------------------------------
    def segmentar(self, imagem_rgb: np.ndarray) -> list[RoiGrafico]:
        """Executa as Etapas 1 e 2 completas em Figure1.png.

        Args:
            imagem_rgb: Figura inteira, RGB ou RGBA, uint8.

        Returns:
            3 objetos :class:`RoiGrafico`, na ordem de ``ESPEC_SUBGRAFICOS``.
        """
        rgb = self._garantir_rgb(imagem_rgb)
        paineis = self.detectar_faixas_paineis(rgb)
        rois = []

        for (y0_painel, y1_painel), (nome, rotulo, t_inicio, _t_fim_ref) in zip(
            paineis, self.ESPEC_SUBGRAFICOS
        ):
            # Etapa 1: recorta o painel e localiza/calibra a área útil.
            painel_rgb = rgb[y0_painel : y1_painel + 1, :, :].copy()
            geo = self._detectar_area_util(painel_rgb)
            ry0, ry1, x0, x1 = geo.bbox
            roi_plot = painel_rgb[ry0 : ry1 + 1, x0 : x1 + 1, :].copy()

            # Etapa 2: grade/eixos saem pela cor; textos, pela forma.
            mapa_azul = self._proeminencia_azul(roi_plot)
            mascara_curva, mascara_textos, mapa_curva_limpa = self._remover_textos_e_ruidos(mapa_azul)

            rois.append(
                RoiGrafico(
                    nome=nome,
                    rotulo=rotulo,
                    t_inicio=t_inicio,
                    t_fim=round(t_inicio + geo.duracao_s, 6),
                    # bbox convertido de "relativo ao painel" para "relativo à figura".
                    bbox_plot=(y0_painel + ry0, y0_painel + ry1, x0, x1),
                    roi_painel=painel_rgb,
                    roi_plot=roi_plot,
                    y_zero=geo.y_zero,
                    px_por_100pct=geo.px_por_100pct,
                    dx_grade=geo.dx_grade,
                    n_intervalos_tempo=geo.n_intervalos,
                    duracao_s=geo.duracao_s,
                    mapa_azul=mapa_azul,
                    mascara_curva=mascara_curva,
                    mascara_textos_removidos=mascara_textos,
                    mapa_curva_limpa=mapa_curva_limpa,
                )
            )

        return rois
