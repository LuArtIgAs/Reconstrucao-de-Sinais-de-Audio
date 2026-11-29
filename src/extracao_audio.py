"""Requisito 2 — Etapas 3, 4 e 5: da curva limpa ao arquivo .wav.

Etapa 3 (filtragem): aplica os filtros do Requisito 1 (Gaussiano, Sobel,
Laplaciano) sobre o mapa da curva. O Gaussiano suavizado é o que alimenta a
extração; Sobel e Laplaciano são gerados para análise visual.

Etapa 3b (extração 1D): para cada coluna x, encontra a altura y(x) da curva.

Etapa 4 (reamostragem): converte pixels em amplitude física, remove o nível
DC, reamostra para 5 kHz e quantiza em 16 bits.

Etapa 5 (gravação): salva o PCM em .wav mono.
"""

import wave
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import distance_transform_edt

from .filtros import FiltroEspacial
from .segmentacao import RoiGrafico

# Soma de pesos abaixo disso => coluna sem informação útil para o centroide.
EPS_PESO_CENTROIDE = 1e-9
# Pico abaixo disso => sinal considerado nulo (não normaliza, evitando dividir por ~0).
EPS_PICO_NULO = 1e-12
# Maior valor positivo de um inteiro de 16 bits com sinal.
PCM16_MAX = 32767.0


@dataclass
class SinalReconstruido:
    """Resultado completo das Etapas 3, 4 e 5 para um subgráfico cardíaco."""

    roi: RoiGrafico
    mapa_suavizado: np.ndarray       # Resultado da correlação Gaussiana (Req. 1)
    sobel_magnitude: np.ndarray      # Magnitude de borda via Sobel (Req. 1)
    laplaciano: np.ndarray           # Resposta do Laplaciano (Req. 1)
    y_extraido: np.ndarray           # Curva 1D (px) com refinamento de extremos
    colunas_interpoladas: np.ndarray # Índices x preenchidos por interpolação de oclusões
    sinal_percentual: np.ndarray     # Sinal 1D na escala física do gráfico (% / 100)
    fs: int                          # Frequência de amostragem (5000 Hz)
    t_audio: np.ndarray              # Eixo temporal reamostrado (2500 amostras)
    sinal_5khz_fisico: np.ndarray    # Sinal reamostrado em escala física (sem ganho individual)
    pcm_int16: np.ndarray            # Amostras quantizadas em PCM 16 bits assinalado
    taxa_aderencia_mascara: float    # Fração de pontos extraídos que caem na curva azul real


class ExtratorSinalAudio:
    """Etapas 3, 4 e 5 do Requisito 2: filtragem (Req. 1), extração 1D, reamostragem e WAV."""

    def __init__(
        self,
        fs: int = 5000,
        tamanho_gauss: int = 3,
        sigma_gauss: float = 0.8,
        ganho_pico: float = 0.95,
        didatica: bool = False,
    ) -> None:
        """
        Args:
            fs: Taxa de amostragem do áudio de saída (Hz).
            tamanho_gauss, sigma_gauss: Parâmetros do Gaussiano da Etapa 3. Um
                kernel pequeno remove o serrilhado sem achatar picos estreitos.
            ganho_pico: Fração do fundo de escala usada pelo maior pico do WAV.
                Abaixo de 1.0 para sobrar margem e evitar clipping.
            didatica: Repassado ao :class:`FiltroEspacial`.
        """
        self.fs = int(fs)
        self.tamanho_gauss = int(tamanho_gauss)
        self.sigma_gauss = float(sigma_gauss)
        self.ganho_pico = float(ganho_pico)
        self.filtro = FiltroEspacial(didatica=didatica)

    # ------------------------------------------------------------------
    # Etapa 3 — filtragem espacial (reuso do Requisito 1)
    # ------------------------------------------------------------------
    def filtrar_estrutura(self, mapa_curva_limpa: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Aplica suavização Gaussiana e detecção de bordas (Sobel/Laplaciano) do Req. 1.

        Returns:
            ``(mapa_suavizado, magnitude_sobel, laplaciano)``, todos float64.
        """
        mapa_suavizado = self.filtro.gaussiano(
            mapa_curva_limpa, tamanho=self.tamanho_gauss, sigma=self.sigma_gauss
        )
        _, _, magnitude_sobel = self.filtro.sobel(mapa_suavizado)
        laplaciano = self.filtro.laplaciano(mapa_suavizado)
        return mapa_suavizado, magnitude_sobel, laplaciano

    # ------------------------------------------------------------------
    # Etapa 3b — extração da curva 1D y(x)
    # ------------------------------------------------------------------
    @staticmethod
    def _extremos_plato(valores: np.ndarray, tol: float = 1e-6) -> tuple[np.ndarray, np.ndarray]:
        """Marca mínimos e máximos locais, tratando platôs (topos planos) como um extremo só.

        Um teste ingênuo ``v[i-1] > v[i] < v[i+1]`` falha em topos planos, como
        ``[5, 3, 3, 3, 5]``: nenhum ponto isolado é menor que os dois vizinhos.
        Aqui cada sequência de valores iguais (dentro de ``tol``) é avaliada em
        bloco: se os vizinhos das duas pontas forem maiores, o platô inteiro é
        um mínimo (o análogo vale para máximo). Os extremos da série nunca são
        marcados.

        Returns:
            ``(eh_minimo, eh_maximo)``: máscaras booleanas do tamanho de ``valores``.
        """
        n = len(valores)
        eh_min = np.zeros(n, dtype=bool)
        eh_max = np.zeros(n, dtype=bool)
        i = 0
        while i < n:
            # Avança j até o fim do platô que começa em i.
            j = i
            while j + 1 < n and abs(valores[j + 1] - valores[i]) <= tol:
                j += 1
            tem_vizinhos = i > 0 and j < n - 1
            if tem_vizinhos:
                desce_e_sobe = valores[i] < valores[i - 1] - tol and valores[j] < valores[j + 1] - tol
                sobe_e_desce = valores[i] > valores[i - 1] + tol and valores[j] > valores[j + 1] + tol
                if desce_e_sobe:
                    eh_min[i : j + 1] = True
                elif sobe_e_desce:
                    eh_max[i : j + 1] = True
            i = j + 1
        return eh_min, eh_max

    def extrair_curva_1d(
        self, roi: RoiGrafico, mapa_suavizado: np.ndarray
    ) -> tuple[np.ndarray, np.ndarray, float]:
        """Extrai y(x) da curva: centroide ponderado + refinamento de picos/vales.

        Etapas:
          1. **Centroide por coluna**: y(x) é a média das alturas dos pixels da
             curva, ponderada pela intensidade suavizada. Também guarda o pixel
             mais alto (topo) e o mais baixo (base) de cada coluna.
          2. **Oclusões**: colunas sem curva (ex.: cobertas por uma barra) são
             preenchidas por interpolação linear.
          3. **Refinamento de extremos**: num pico agudo o traço fica quase
             vertical e o centroide cai no meio do segmento, achatando o pico.
             Nessas colunas o ponto é empurrado para a borda externa do traço
             (topo + meia espessura num pico, base - meia espessura num vale).
          4. **Aderência**: fração das colunas em que o ponto final cai sobre um
             pixel real da curva (métrica de qualidade).

        Args:
            roi: ROI com ``mascara_curva`` e ``y_zero``.
            mapa_suavizado: Saída Gaussiana da Etapa 3 (mesma forma da máscara).

        Returns:
            ``(y_refinado, colunas_interpoladas, taxa_aderencia)``. Em ``y``, 0 é
            o topo da imagem (cresce para baixo).
        """
        altura, largura = mapa_suavizado.shape
        indices_linha = np.arange(altura, dtype=np.float64)  # 0, 1, 2, ... (altura de cada linha)

        # Uma posição por coluna; NaN marca "coluna sem curva" (será interpolada).
        y_centroide = np.full(largura, np.nan, dtype=np.float64)
        y_topo = np.full(largura, np.nan, dtype=np.float64)
        y_base = np.full(largura, np.nan, dtype=np.float64)

        # --- 1. Centroide, topo e base por coluna -----------------------
        for x in range(largura):
            linhas_da_curva = np.where(roi.mascara_curva[:, x])[0]
            if len(linhas_da_curva) == 0:
                continue  # Coluna ocluída: fica NaN e será interpolada.

            primeira_linha = int(linhas_da_curva[0])
            ultima_linha = int(linhas_da_curva[-1])
            y_topo[x] = float(primeira_linha)
            y_base[x] = float(ultima_linha)

            # Restringe o centroide à envoltória da coluna suavizada (com pequena folga de 1 px).
            # O Gaussiano espalha intensidade para fora da máscara; sem a janela, outros
            # traços próximos poderiam puxar o centroide.
            inicio_janela = max(0, primeira_linha - 1)
            fim_janela = min(altura, ultima_linha + 2)  # +2: fatia é exclusiva no fim
            pesos = np.maximum(mapa_suavizado[inicio_janela:fim_janela, x], 0.0)
            soma_pesos = float(pesos.sum())
            if soma_pesos > EPS_PESO_CENTROIDE:
                media_ponderada = np.dot(indices_linha[inicio_janela:fim_janela], pesos) / soma_pesos
                y_centroide[x] = float(media_ponderada)

        # --- 2. Preenchimento de oclusões --------------------------------
        colunas_interpoladas = np.where(np.isnan(y_centroide))[0]
        y_centroide = self._interpolar_lacunas(y_centroide)
        y_topo = self._interpolar_lacunas(y_topo)
        y_base = self._interpolar_lacunas(y_base)

        # --- 3. Refinamento de picos e vales ----------------------------
        meia_espessura = self._estimar_meia_espessura(roi.mascara_curva)

        # Os extremos são detectados em três séries: centroide, topo e base.
        # Em y de imagem, um pico do sinal é um MÍNIMO de y (e um vale é um máximo).
        minimo_centroide, maximo_centroide = self._extremos_plato(y_centroide)
        minimo_topo, _ = self._extremos_plato(y_topo)
        _, maximo_base = self._extremos_plato(y_base)

        y_refinado = y_centroide.copy()
        for x in range(1, largura - 1):
            # Só refina colunas em que o traço se estende verticalmente bem mais
            # que a própria espessura, ou seja, onde há uma virada da curva.
            extensao_vertical = y_base[x] - y_topo[x]
            if extensao_vertical <= 2.0 * meia_espessura + 2.0:
                continue

            # O topo/base só conta como pico/vale do lado certo do zero, para não
            # confundir a borda interna de um vale com um pico.
            acima_do_zero = y_centroide[x] < roi.y_zero   # y cresce para baixo
            abaixo_do_zero = y_centroide[x] > roi.y_zero
            eh_pico = bool(minimo_centroide[x] or (minimo_topo[x] and acima_do_zero))
            eh_vale = bool(maximo_centroide[x] or (maximo_base[x] and abaixo_do_zero))

            # Se a coluna parecer pico E vale ao mesmo tempo, é ambígua: não mexe.
            if eh_pico and not eh_vale:
                borda_externa = y_topo[x] + meia_espessura
                y_refinado[x] = min(y_centroide[x], borda_externa)
            elif eh_vale and not eh_pico:
                borda_externa = y_base[x] - meia_espessura
                y_refinado[x] = max(y_centroide[x], borda_externa)

        # --- 4. Aderência à máscara real da curva -----------------------
        taxa_aderencia = self._taxa_aderencia(roi.mascara_curva, y_refinado)

        return y_refinado, colunas_interpoladas, taxa_aderencia

    @staticmethod
    def _interpolar_lacunas(serie: np.ndarray) -> np.ndarray:
        """Preenche os NaN de ``serie`` por interpolação linear entre os vizinhos válidos.

        Antes do primeiro / depois do último valor válido, repete o valor da ponta
        (comportamento padrão de ``np.interp``).
        """
        posicoes = np.arange(len(serie), dtype=np.float64)
        validos = ~np.isnan(serie)
        return np.interp(posicoes, posicoes[validos], serie[validos])

    @staticmethod
    def _estimar_meia_espessura(mascara_curva: np.ndarray) -> float:
        """Estima a meia espessura (px) do traço da curva.

        Usa a transformada de distância euclidiana: o valor no "esqueleto" do
        traço é a distância até a borda, ou seja, a meia espessura real. Isso
        independe da inclinação, ao contrário de medir a extensão vertical
        por coluna, que superestima em trechos íngremes (como nas oscilações
        rápidas do VSD).

        O percentil 25 dos raios máximos por coluna ignora os cruzamentos
        (onde o raio infla); o ``- 1`` compensa o pixel central, e o
        resultado nunca é menor que 1 px.
        """
        distancia_ate_borda = distance_transform_edt(mascara_curva)
        raio_maximo_por_coluna = distancia_ate_borda.max(axis=0)
        raios_das_colunas_com_curva = raio_maximo_por_coluna[raio_maximo_por_coluna > 0]
        if len(raios_das_colunas_com_curva) == 0:
            return 1.0
        raio_tipico = float(np.percentile(raios_das_colunas_com_curva, 25))
        return max(raio_tipico - 1.0, 1.0)

    @staticmethod
    def _taxa_aderencia(mascara_curva: np.ndarray, y_refinado: np.ndarray) -> float:
        """Fração das colunas com curva em que ``round(y_refinado[x])`` cai num pixel da máscara."""
        altura = mascara_curva.shape[0]
        colunas_com_curva = np.where(mascara_curva.any(axis=0))[0]

        acertos = 0
        for x in colunas_com_curva:
            linha = int(np.clip(round(y_refinado[x]), 0, altura - 1))  # garante índice dentro da imagem
            if mascara_curva[linha, x]:
                acertos += 1

        return acertos / max(len(colunas_com_curva), 1)  # max(..., 1) evita divisão por zero

    # ------------------------------------------------------------------
    # Etapa 4 — escala física, reamostragem e quantização
    # ------------------------------------------------------------------
    def reamostrar_e_quantizar(
        self, roi: RoiGrafico, y_extraido: np.ndarray
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """Converte pixels para escala física, remove DC, reamostra para ``fs`` e quantiza em 16 bits.

        Returns:
            ``(sinal_fisico, t_audio, sinal_reamostrado_fisico, pcm_int16)``:

            - ``sinal_fisico``: uma amostra por coluna de pixel, em fração de
              100% (1.0 = +100%), sem DC.
            - ``t_audio``: instantes das amostras de áudio (s), ``duracao * fs`` pontos.
            - ``sinal_reamostrado_fisico``: sinal em ``fs`` Hz, ainda em escala
              física (comparável entre os 3 gráficos).
            - ``pcm_int16``: mesmo sinal normalizado por ``ganho_pico`` e quantizado.
        """
        largura = len(y_extraido)

        # 1. Pixels -> amplitude. O eixo y da imagem cresce para baixo, por isso
        #    (y_zero - y). Dividir pela escala dá a fração de 100%.
        sinal_fisico = (roi.y_zero - y_extraido) / roi.px_por_100pct
        sinal_fisico = sinal_fisico - float(np.mean(sinal_fisico))

        # 2. Eixos de tempo: cada coluna de pixel é um instante (inclui as duas
        #    pontas); o áudio usa amostras uniformes sem repetir o instante final.
        t_pixels = np.linspace(0.0, roi.duracao_s, largura, endpoint=True)
        n_amostras = int(round(roi.duracao_s * self.fs))
        t_audio = np.linspace(0.0, roi.duracao_s, n_amostras, endpoint=False)

        # 3. PCHIP preserva monotonicidade local e evita overshoot artificial (efeito Gibbs) em S1/S2,
        #    algo que um spline cúbico comum produziria perto de transições abruptas.
        interpolador = PchipInterpolator(t_pixels, sinal_fisico)
        sinal_5k_fisico = interpolador(t_audio)
        sinal_5k_fisico = sinal_5k_fisico - float(np.mean(sinal_5k_fisico))

        # 4. Normaliza o pico para ganho_pico (ex.: 95% do fundo de escala) e quantiza.
        pico = float(np.max(np.abs(sinal_5k_fisico)))
        if pico < EPS_PICO_NULO:
            sinal_5k_norm = np.zeros_like(sinal_5k_fisico)
        else:
            sinal_5k_norm = self.ganho_pico * (sinal_5k_fisico / pico)

        pcm_int16 = np.clip(np.round(sinal_5k_norm * PCM16_MAX), -32768, 32767).astype(np.int16)
        return sinal_fisico, t_audio, sinal_5k_fisico, pcm_int16

    # ------------------------------------------------------------------
    # Etapa 5 — gravação do WAV
    # ------------------------------------------------------------------
    @staticmethod
    def salvar_wav(pcm_int16: np.ndarray, caminho: str | Path, fs: int = 5000) -> Path:
        """Grava um .wav PCM 16 bits, mono, na taxa ``fs``.

        Usa o módulo ``wave`` da biblioteca padrão; o formato WAV exige
        amostras little-endian.

        Returns:
            Caminho do arquivo gravado.
        """
        destino = Path(caminho)
        destino.parent.mkdir(parents=True, exist_ok=True)
        dados = np.asarray(pcm_int16, dtype="<i2")  # little-endian signed 16-bit PCM

        with wave.open(str(destino), "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)  # 16 bits = 2 bytes
            wav.setframerate(int(fs))
            wav.writeframes(dados.tobytes())
        return destino

    # ------------------------------------------------------------------
    # Ponto de entrada das Etapas 3–5
    # ------------------------------------------------------------------
    def processar(self, roi: RoiGrafico, dir_wav: str | Path | None = None) -> SinalReconstruido:
        """Executa as Etapas 3, 4 e 5 para uma ROI.

        Args:
            roi: Saída da segmentação (Etapas 1–2).
            dir_wav: Pasta onde gravar ``<roi.nome>.wav``. Se ``None``, não grava
                arquivo (útil em testes).
        """
        mapa_suavizado, magnitude_sobel, laplaciano = self.filtrar_estrutura(roi.mapa_curva_limpa)
        y_refinado, colunas_interpoladas, aderencia = self.extrair_curva_1d(roi, mapa_suavizado)
        sinal_pct, t_audio, sinal_5k_fisico, pcm = self.reamostrar_e_quantizar(roi, y_refinado)

        if dir_wav is not None:
            self.salvar_wav(pcm, Path(dir_wav) / f"{roi.nome}.wav", fs=self.fs)

        return SinalReconstruido(
            roi=roi,
            mapa_suavizado=mapa_suavizado,
            sobel_magnitude=magnitude_sobel,
            laplaciano=laplaciano,
            y_extraido=y_refinado,
            colunas_interpoladas=colunas_interpoladas,
            sinal_percentual=sinal_pct,
            fs=self.fs,
            t_audio=t_audio,
            sinal_5khz_fisico=sinal_5k_fisico,
            pcm_int16=pcm,
            taxa_aderencia_mascara=aderencia,
        )
