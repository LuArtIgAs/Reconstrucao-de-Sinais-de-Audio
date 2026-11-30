# Relatório Detalhado do Código — Análise Arquivo por Arquivo e Função por Função

Este documento apresenta uma documentação técnica completa de **todos os 11 arquivos Python** do projeto de Processamento Digital de Imagens (PDI), detalhando cada classe, estrutura de dados e função/método, bem como a **contribuição exata** de cada um para o **Requisito 1** (Correlação 2D do zero) e o **Requisito 2** (Reconstrução Automatizada dos Sinais de Áudio `.wav`).

---

## Visão Geral da Arquitetura

```mermaid
flowchart TD
    subgraph "Requisito 1 — Núcleo Espacial (src/)"
        IMG["imagem.py\n(ManipuladorImagem)"]
        KER["kernels.py\n(Kernels)"]
        COR["correlacao.py\n(Correlacao2D)"]
        FIL["filtros.py\n(FiltroEspacial)"]
        KER --> FIL
        IMG --> FIL
        COR --> FIL
    end

    subgraph "Requisito 2 — Pipeline de Áudio (src/)"
        SEG["segmentacao.py\n(SegmentadorGraficos, RoiGrafico)"]
        EXT["extracao_audio.py\n(ExtratorSinalAudio, SinalReconstruido)"]
        ANA["analise_espectral.py\n(AnalisadorAudio)"]
        IMG --> SEG
        SEG --> EXT
        FIL --> EXT
        EXT --> ANA
        IMG --> ANA
    end

    subgraph "Scripts Executáveis (Raiz)"
        T1["testar_requisito1.py\n(ValidadorRequisito1)"]
        REC["reconstruir_audio.py\n(PipelineRequisito2)"]
        T2["testar_requisito2.py\n(ValidadorRequisito2)"]
        FIL --> T1
        COR --> T1
        SEG --> REC
        EXT --> REC
        ANA --> REC
        REC --> T2
    end
```

---

## Parte I — Pacote `src/`

---

### 1. [`src/__init__.py`](src/__init__.py)

Arquivo inicializador do pacote Python `src/`. Não define funções próprias, mas centraliza a API pública do projeto.

- **Reexportações (`__all__`, [L1-L19](src/__init__.py#L1-L19)):**
  - Exporta as 9 classes/estruturas principais: `Correlacao2D`, `Kernels`, `ManipuladorImagem`, `FiltroEspacial`, `RoiGrafico`, `SegmentadorGraficos`, `SinalReconstruido`, `ExtratorSinalAudio` e `AnalisadorAudio`.
  - **Contribuição:** Permite importações limpas e desacopladas nos scripts da raiz (ex.: `from src import Correlacao2D, FiltroEspacial`), escondendo a organização interna de submódulos.

---

### 2. [`src/correlacao.py`](src/correlacao.py)

Implementa o coração do **Requisito 1**: correlação e convolução 2D não normalizadas **do zero no domínio do espaço**, com preenchimento manual por zeros (*zero padding*). Contém a classe `Correlacao2D`.

#### `Correlacao2D._preparar(imagem, kernel)` — [L8-L21](src/correlacao.py#L8-L21)
- **O que faz:** Converte `imagem` e `kernel` para `np.float64`, valida que o kernel é uma matriz 2D não vazia, descarta automaticamente o canal alfa caso a imagem seja RGBA (4 canais → 3 canais RGB) e garante que a imagem seja 2D (escala de cinza) ou 3D `(H, W, C)` com pelo menos 1 canal.
- **Contribuição:** Evita *overflow*/`uint8` truncado (essencial para filtros derivativos com valores negativos, como Sobel e Laplaciano) e protege toda a cadeia contra entradas malformadas.

#### `Correlacao2D.zero_padding(imagem_2d, kh, kw, pad_top=None, pad_left=None)` — [L24-L32](src/correlacao.py#L24-L32)
- **O que faz:** Aloca manualmente uma matriz de zeros de tamanho `(altura + kh - 1, largura + kw - 1)` em `float64` (sem `np.pad`) e posiciona a imagem original a partir da âncora `(pad_top, pad_left)` (padrão `kh // 2`, `kw // 2`).
- **Contribuição:** Atende diretamente à exigência de preenchimento manual com zeros do Requisito 1 e garante que a saída da correlação preserve exatamente as dimensões `(H, W)` originais para qualquer kernel (ímpar, par, retangular ou maior que a imagem).

#### `Correlacao2D._correlacionar_canal_didatica(cls, canal, kernel, pad_top=None, pad_left=None)` — [L35-L49](src/correlacao.py#L35-L49)
- **O que faz:** Executa a correlação 2D em um canal 2D utilizando **4 laços explícitos**: `(i, j)` sobre todos os pixels da imagem e `(u, v)` sobre todos os elementos do kernel, acumulando `kernel[u, v] * padded[i + u, j + v]`.
- **Contribuição:** Demonstra de forma transparente o algoritmo clássico no domínio do espaço (foco pedagógico exigido na especificação) e serve como prova de equivalência para a versão rápida.

#### `Correlacao2D._correlacionar_canal_rapida(cls, canal, kernel, pad_top=None, pad_left=None)` — [L52-L62](src/correlacao.py#L52-L62)
- **O que faz:** Executa a mesma correlação 2D no domínio do espaço usando **2 laços explícitos** sobre `(u, v)` do kernel, acumulando fatias deslocadas `kernel[u, v] * padded[u : u + altura, v : v + largura]`.
- **Contribuição:** Produz resultado numericamente idêntico (erro `0.0`) à versão didática, mas ~200× mais rápido — viabilizando filtrar imagens grandes (`1024×1024×3`) e rodar o pipeline do Requisito 2 em segundos, ainda 100% do zero no domínio do espaço.

#### `Correlacao2D._executar(cls, img, h, didatica=False, pad_top=None, pad_left=None)` — [L65-L70](src/correlacao.py#L65-L70)
- **O que faz:** Escolhe entre `_correlacionar_canal_didatica` e `_correlacionar_canal_rapida`; se `img` for 2D, processa diretamente; se for 3D, aplica canal por canal e empilha novamente com `np.stack(..., axis=2)`.
- **Contribuição:** Unifica o suporte a imagens em escala de cinza e coloridas (RGB), evitando duplicação de código entre `correlacionar` e `convolucionar`.

#### `Correlacao2D.correlacionar(cls, imagem, kernel, didatica=False)` — [L73-L76](src/correlacao.py#L73-L76)
- **O que faz:** Interface pública principal do Requisito 1. Valida/prepara `imagem` e `kernel` e executa a correlação 2D não normalizada retornando `float64`.
- **Contribuição:** É o ponto de entrada usado por `FiltroEspacial`, por `testar_requisito1.py` e indiretamente pela Etapa 3 do Requisito 2 (`ExtratorSinalAudio`).

#### `Correlacao2D.convolucionar(cls, imagem, kernel, didatica=False)` — [L79-L89](src/correlacao.py#L79-L89)
- **O que faz:** Implementa a convolução 2D pela identidade matemática $I * h = I \star \operatorname{rot}_{180^\circ}(h)$, invertendo o kernel (`h[::-1, ::-1]`) e ajustando a âncora para `((kh - 1) // 2, (kw - 1) // 2)` para preservar exatidão também em kernels de tamanho par.
- **Contribuição:** Permite validar formalmente a diferença entre correlação e convolução (teste do impulso unitário em `testar_requisito1.py`).

---

### 3. [`src/kernels.py`](src/kernels.py)

Fábrica de máscaras (kernels) 2D em `float64` usadas tanto nos testes do Requisito 1 quanto na filtragem espacial da Etapa 3 do Requisito 2. Contém a classe `Kernels`.

#### `Kernels._eh_inteiro(valor)` — [L8-L9](src/kernels.py#L8-L9)
- **O que faz:** Verifica se `valor` é inteiro (`int` ou `np.integer`) rejeitando booleanos (`bool` é subclasse de `int` em Python) e floats.
- **Contribuição:** Garante validação rigorosa de dimensões nos métodos construtores de kernels.

#### `Kernels.identidade(cls, tamanho=3)` — [L12-L17](src/kernels.py#L12-L17)
- **O que faz:** Cria matriz `tamanho × tamanho` (ímpar positivo) zerada com `1.0` no centro.
- **Contribuição:** Usada para validar alinhamento espacial e ausência de deslocamento/distorção na correlação 2D.

#### `Kernels.media(cls, altura=3, largura=None)` — [L20-L24](src/kernels.py#L20-L24)
- **O que faz:** Cria máscara uniforme `altura × largura` (quadrada se `largura=None`) com peso $1 / (\text{altura} \cdot \text{largura})$.
- **Contribuição:** Filtro passa-baixa linear de suavização; permite testar máscaras quadradas (`3×3`, `9×9`) e retangulares (`1×5`), evidenciando borramento e o efeito do *zero padding* nas bordas.

#### `Kernels.gaussiano(cls, tamanho=3, sigma=1.0)` — [L27-L40](src/kernels.py#L27-L40)
- **O que faz:** Gera kernel Gaussiano 2D isotrópico centrado em `[-raio, +raio]` pela fórmula $\exp(-(x^2 + y^2)/(2\sigma^2))$ e normaliza pela soma total dos pesos (`h / np.sum(h)`). Trata `sigma` inválido (NaN/inf/≤0) e o caso limite de *underflow* em `2*sigma²` (retornando identidade).
- **Contribuição:** Suavização com preservação superior de estrutura; é o filtro espacial principal usado na Etapa 3 do Requisito 2 (`3×3`, `σ=0.8`) para suavizar o mapa da curva antes da extração do centroide 1D.

#### `Kernels.sobel_x()` e `Kernels.sobel_y()` — [L43-L48](src/kernels.py#L43-L48)
- **O que faz:** Retornam as máscaras derivativas `3×3` clássicas de Sobel horizontal ($G_x$) e vertical ($G_y$).
- **Contribuição:** Detecção de bordas direcionais e cálculo da magnitude do gradiente nos testes do Requisito 1 e no diagnóstico estrutural da Etapa 3 do Requisito 2.

#### `Kernels.laplaciano()` — [L51-L52](src/kernels.py#L51-L52)
- **O que faz:** Retorna a máscara isotrópica de 2ª derivada (4-vizinhos): `[[0, 1, 0], [1, -4, 1], [0, 1, 0]]`.
- **Contribuição:** Realce de variações bruscas de intensidade (bordas em todas as direções) no Requisito 1 e na Etapa 3 do Requisito 2.

---

### 4. [`src/imagem.py`](src/imagem.py)

Centraliza leitura de arquivos de imagem, conversão para escala de cinza e exportação segura de matrizes `float64` para arquivos PNG. Contém a classe `ManipuladorImagem`.

#### `ManipuladorImagem.carregar(caminho, modo="RGB")` — [L10-L18](src/imagem.py#L10-L18)
- **O que faz:** Abre a imagem via Pillow (`Image.open`), converte explicitamente para o modo desejado (`"RGB"`, `"L"` ou `"RGBA"`) e monta o array NumPy `uint8` via `np.frombuffer(im_conv.tobytes(), ...)` + `.reshape(...)`.
- **Contribuição:** Garante leitura padronizada sem depender de paletas indexadas ou canais inesperados e evita avisos de compatibilidade entre Pillow 9 e NumPy 2.

#### `ManipuladorImagem.para_cinza(imagem)` — [L21-L30](src/imagem.py#L21-L30)
- **O que faz:** Converte imagens RGB/RGBA (ou `(H, W, 1)`) em matriz 2D de luminância `float64` pela fórmula padrão ITU-R 601: $L = 0{,}299R + 0{,}587G + 0{,}114B$. Se já for 2D, apenas converte para `float64`.
- **Contribuição:** Usada antes de filtros derivativos (`sobel`, `laplaciano`) e na segmentação geométrica de `Figure1.png` (`detectar_faixas_paineis`, `_detectar_area_util`).

#### `ManipuladorImagem.para_uint8(matriz, modo="clip")` — [L33-L52](src/imagem.py#L33-L52)
- **O que faz:** Converte matrizes `float64` para `uint8` (`[0, 255]`) em dois modos:
  - `"clip"`: arredonda e limita a `[0, 255]` (ideal para filtros passa-baixa/identidade).
  - `"abs_norm"`: toma o valor absoluto `|x|` e normaliza linearmente pelo máximo global `max(|x|)` para `[0, 255]` (ideal para mapas derivativos como Sobel, Laplaciano e mapas de proeminência azul).
- **Contribuição:** Impede que bordas negativas de filtros derivativos desapareçam (zerem) na hora de visualizar/salvar as imagens de saída.

#### `ManipuladorImagem.salvar(cls, matriz, caminho, modo="clip")` — [L55-L62](src/imagem.py#L55-L62)
- **O que faz:** Cria automaticamente diretórios pais, converte a matriz via `para_uint8(..., modo=modo)`, remove dimensão unitária `(H, W, 1)` se houver e grava via `Image.fromarray(...).save(...)`.
- **Contribuição:** Padroniza a gravação de todas as imagens de saída dos Requisitos 1 e 2.

---

### 5. [`src/filtros.py`](src/filtros.py)

Fachada (*Facade*) de alto nível que integra `Correlacao2D`, `Kernels` e `ManipuladorImagem`. Contém a classe `FiltroEspacial`.

#### `FiltroEspacial.__init__(self, didatica=False)` — [L11-L12](src/filtros.py#L11-L12)
- **O que faz:** Armazena a flag `didatica` para escolher entre a correlação didática (4 laços) ou rápida (2 laços + fatias).
- **Contribuição:** Permite alternar globalmente o motor de correlação sem mudar o código chamador.

#### `FiltroEspacial.aplicar(self, imagem, kernel)` — [L14-L15](src/filtros.py#L14-L15)
- **O que faz:** Encaminha diretamente para `Correlacao2D.correlacionar(imagem, kernel, didatica=self.didatica)`.
- **Contribuição:** Garante que qualquer filtro espacial aplicado por esta classe passe obrigatoriamente pela função do Requisito 1.

#### `FiltroEspacial.media(self, imagem, altura=3, largura=None)` — [L17-L18](src/filtros.py#L17-L18)
- **O que faz:** Aplica correlação 2D com `Kernels.media(altura, largura)`.
- **Contribuição:** Facilita testes de suavização linear no Requisito 1.

#### `FiltroEspacial.gaussiano(self, imagem, tamanho=5, sigma=1.0)` — [L20-L21](src/filtros.py#L20-L21)
- **O que faz:** Aplica correlação 2D com `Kernels.gaussiano(tamanho, sigma)`.
- **Contribuição:** Usado nos comparativos do Requisito 1 e na suavização da curva limpa na Etapa 3 do Requisito 2.

#### `FiltroEspacial.sobel(self, imagem)` — [L23-L29](src/filtros.py#L23-L29)
- **O que faz:** Converte `imagem` para cinza (`ManipuladorImagem.para_cinza`), correlaciona separadamente com `sobel_x()` e `sobel_y()`, calcula a magnitude do gradiente $\sqrt{G_x^2 + G_y^2}$ via `np.hypot(gx, gy)` e retorna `(gx, gy, magnitude)` em `float64`.
- **Contribuição:** Detecção de bordas completa no Requisito 1 e na Etapa 3 do Requisito 2.

#### `FiltroEspacial.laplaciano(self, imagem)` — [L31-L34](src/filtros.py#L31-L34)
- **O que faz:** Converte `imagem` para cinza e aplica correlação 2D com `Kernels.laplaciano()`.
- **Contribuição:** Detecção de bordas isotrópica no Requisito 1 e na Etapa 3 do Requisito 2.

---

### 6. [`src/segmentacao.py`](src/segmentacao.py)

Implementa as **Etapas 1 e 2 do Requisito 2**: isolamento automático das 3 ROIs de `Figure1.png`, calibração geométrica dos eixos e remoção da grade, eixos, marcas e textos azuis/pretos.

#### Dataclass `RoiGrafico` — [L9-L27](src/segmentacao.py#L9-L27)
- **O que é:** Estrutura de dados que empacota todos os resultados de um subgráfico: identificação (`nome`, `rotulo`), intervalo de tempo (`t_inicio`, `t_fim`, `duracao_s`), geometria (`bbox_plot`, `y_zero`, `px_por_100pct`, `dx_grade`, `n_intervalos_tempo`), recortes RGB (`roi_painel`, `roi_plot`) e máscaras intermediárias (`mapa_azul`, `mascara_curva`, `mascara_textos_removidos`, `mapa_curva_limpa`).
- **Contribuição:** Funciona como contrato de dados limpo entre a segmentação (`SegmentadorGraficos`) e as etapas seguintes (`ExtratorSinalAudio` e `AnalisadorAudio`).

#### Classe `SegmentadorGraficos` — [L30-L238](src/segmentacao.py#L30-L238)
- **Constantes de classe ([L33-L38](src/segmentacao.py#L33-L38)):** `ESPEC_SUBGRAFICOS` mapeia os 3 painéis na ordem vertical (`normal`, `still`, `vsd`) com seus tempos iniciais de referência (`5.665`, `1.345`, `1.085` s), e `PASSO_GRADE_S = 0.050` define o passo temporal entre linhas verticais adjacentes da grade (50 ms).

##### `SegmentadorGraficos.__init__(self, limiar_azul=20.0, area_min_curva_frac=0.05, largura_min_curva_frac=0.45)` — [L40-L43](src/segmentacao.py#L40-L43)
- **O que faz:** Configura o limiar de proeminência azul e as frações mínimas de área e largura usadas para distinguir a curva principal dos rótulos de texto.
- **Contribuição:** Permite ajustar a sensibilidade da limpeza sem alterar a lógica interna.

##### `SegmentadorGraficos._agrupar_indices(indices, folga=2)` — [L46-L51](src/segmentacao.py#L46-L51)
- **O que faz:** Agrupa índices 1D contíguos (tolerando lacunas de até `folga` pixels) usando `np.diff` e `np.split`.
- **Contribuição:** Utilitário reutilizado para agrupar faixas verticais de painéis e linhas de grade com espessura > 1 px (ou leve antisserrilhamento).

##### `SegmentadorGraficos._proeminencia_azul(rgb)` — [L54-L59](src/segmentacao.py#L54-L59)
- **O que faz:** Calcula pixel a pixel $P_B = \max(0,\, B - \max(R, G))$.
- **Contribuição:** **Peça-chave da Etapa 2.** Como fundo branco, grade cinza, eixo preto `y=0` e o texto preto `"Diaphragm mode; Normalized"` são acromáticos ($R \approx G \approx B$), todos zeram automaticamente, isolando apenas os elementos azuis (a curva do som cardíaco e os rótulos `S1`, `S2`, `systole`, `SM`, `VSD`).

##### `SegmentadorGraficos._garantir_rgb(imagem)` — [L62-L66](src/segmentacao.py#L62-L66)
- **O que faz:** Valida que a entrada tem pelo menos 3 canais e descarta canal alfa (RGBA → RGB).
- **Contribuição:** Evita falhas quando o usuário passa imagens carregadas em RGBA.

##### `SegmentadorGraficos.detectar_faixas_paineis(self, imagem_rgb)` — [L68-L91](src/segmentacao.py#L68-L91)
- **O que faz:** Localiza dinamicamente a margem esquerda cinza dos gráficos (onde >55% da coluna não é branca), agrupa as linhas verticais não brancas nessa faixa e filtra blocos com altura ≥ 120 px, exigindo exatamente 3 painéis.
- **Contribuição:** Realiza a **Etapa 1** de forma automática e independente de margens laterais, descartando automaticamente a legenda inferior da Figura 1.

##### `SegmentadorGraficos._detectar_area_util(self, painel_rgb)` — [L93-L155](src/segmentacao.py#L93-L155)
- **O que faz:** Dentro de cada painel:
  1. Encontra a extensão vertical branca `(ry0, ry1)` (excluindo a barra inferior cinza com números do eixo X).
  2. Detecta todas as linhas verticais acromáticas da grade (incluindo bordas esquerda `x0` e direita `x1`), calcula o espaçamento mediano `dx_grade`, conta `n_intervalos` (10) e obtém `duracao_s = n_intervalos * 0.050`.
  3. Detecta as linhas horizontais acromáticas da grade (`+75%` até `-75%`), valida que cobrem exatamente 6 intervalos, calcula a linha central exata `y_zero` e a escala vertical `px_por_100pct`.
- **Contribuição:** Recorta exatamente a área útil do traçado (removendo eixos e rótulos numéricos das bordas) e fornece toda a calibração física (pixels → segundos e pixels → amplitude %).

##### `SegmentadorGraficos._remover_textos_e_ruidos(self, mapa_azul)` — [L157-L194](src/segmentacao.py#L157-L194)
- **O que faz:** Limiariza `mapa_azul > limiar_azul`, aplica dilatação horizontal curta (`3×15 px`, `scipy.ndimage.binary_dilation`) para religar eventuais micro-interrupções da curva sem unir textos isolados acima dela, rotula componentes conexos (`scipy.ndimage.label`) e mantém apenas componentes com grande extensão horizontal/área (com *fallback* para o maior componente). Separa `mascara_curva`, `mascara_textos` e gera `mapa_curva_limpa`.
- **Contribuição:** Completa a **Etapa 2**, removendo automaticamente os textos azuis (`S1`, `S2`, `systole`, `SM`, `VSD`) preservando 100% da forma de onda.

##### `SegmentadorGraficos.segmentar(self, imagem_rgb)` — [L196-L238](src/segmentacao.py#L196-L238)
- **O que faz:** Orquestra `detectar_faixas_paineis`, `_detectar_area_util`, `_proeminencia_azul` e `_remover_textos_e_ruidos` para os 3 subgráficos, devolvendo uma lista com 3 objetos `RoiGrafico`.
- **Contribuição:** Ponto de entrada único das Etapas 1 e 2 no pipeline principal.

---

### 7. [`src/extracao_audio.py`](src/extracao_audio.py)

Implementa as **Etapas 3, 4 e 5 do Requisito 2**: filtragem espacial com o Requisito 1, extração da curva 1D, mapeamento temporal/físico, reamostragem para `5.000 Hz`, quantização PCM 16 bits e exportação `.wav`.

#### Dataclass `SinalReconstruido` — [L13-L27](src/extracao_audio.py#L13-L27)
- **O que é:** Reúne o `roi` original, os mapas da Etapa 3 (`mapa_suavizado`, `sobel_magnitude`, `laplaciano`), a curva 1D (`y_extraido`, `colunas_interpoladas`, `taxa_aderencia_mascara`) e o áudio reconstruído (`sinal_percentual`, `fs`, `t_audio`, `sinal_5khz_fisico`, `pcm_int16`).
- **Contribuição:** Entrega tudo que `AnalisadorAudio` e `ValidadorRequisito2` precisam sem recalcular nada.

#### Classe `ExtratorSinalAudio` — [L30-L204](src/extracao_audio.py#L30-L204)

##### `ExtratorSinalAudio.__init__(self, fs=5000, tamanho_gauss=3, sigma_gauss=0.8, ganho_pico=0.95, didatica=False)` — [L33-L45](src/extracao_audio.py#L33-L45)
- **O que faz:** Armazena parâmetros de áudio (`fs=5000`, `ganho_pico=0.95`) e de filtragem Gaussiana (`3×3`, `σ=0.8`), e instancia `self.filtro = FiltroEspacial(didatica=didatica)`.
- **Contribuição:** Conecta oficialmente o Requisito 2 ao motor de correlação 2D do Requisito 1.

##### `ExtratorSinalAudio.filtrar_estrutura(self, mapa_curva_limpa)` — [L47-L54](src/extracao_audio.py#L47-L54)
- **O que faz:** Executa a **Etapa 3**, chamando `self.filtro.gaussiano` sobre `mapa_curva_limpa`, seguido por `self.filtro.sobel` e `self.filtro.laplaciano` sobre o mapa suavizado — totalizando 4 chamadas à `Correlacao2D.correlacionar` por gráfico.
- **Contribuição:** Reduz serrilhamento/ruído no mapa da curva (usado diretamente na extração do centroide) e gera os mapas estruturais de borda (Sobel e Laplaciano) para inspeção intermediária.

##### `ExtratorSinalAudio._extremos_plato(valores, tol=1e-6)` — [L57-L73](src/extracao_audio.py#L57-L73)
- **O que faz:** Percorre um vetor 1D agrupando amostras iguais (dentro de `tol`) em platôs e marca como mínimo/máximo local todos os pontos de um platô estritamente menor/maior que os vizinhos imediatamente antes e depois.
- **Contribuição:** Resolve um problema clássico de discretização em gráficos rasterizados: picos e vales de topo plano (com 2 ou mais pixels horizontais no mesmo nível) que falhariam em testes simples `v[x] > v[x-1] and v[x] > v[x+1]`.

##### `ExtratorSinalAudio.extrair_curva_1d(self, roi, mapa_suavizado)` — [L75-L141](src/extracao_audio.py#L75-L141)
- **O que faz:** Converte a imagem 2D filtrada em uma série temporal 1D `y(x)` coluna a coluna:
  1. Para cada coluna `x`, encontra o topo (`y_top`) e a base (`y_bot`) dos pixels ativos na máscara e calcula o **centroide vertical ponderado** pelos pesos de `mapa_suavizado`.
  2. Interpola linearmente eventuais colunas vazias (`colunas_interpoladas`, causadas por oclusões ou bordas).
  3. Estima a meia-espessura real do traço via transformada de distância euclidiana (`distance_transform_edt`), invariante à inclinação (evitando distorções em oscilações muito íngremes como no VSD).
  4. **Refinamento de extremos:** em colunas identificadas por `_extremos_plato` onde o traço tem grande extensão vertical (picos/vales agudos onde o centroide puxaria para o meio), desloca `y_ref[x]` para a borda externa real (`y_top + meia_espessura` ou `y_bot - meia_espessura`).
  5. Mede `taxa_aderencia` (fração de pontos extraídos que caem dentro da máscara azul real).
- **Contribuição:** É o núcleo de digitalização de curvas do projeto — preserva tanto a suavidade subpixel em regiões calmas quanto a amplitude real dos picos estreitos de `S1`, `S2` e `VSD`.

##### `ExtratorSinalAudio.reamostrar_e_quantizar(self, roi, y_extraido)` — [L143-L166](src/extracao_audio.py#L143-L166)
- **O que faz:** Executa a **Etapa 4**:
  1. Inverte o eixo Y da imagem e converte pixels para escala física normalizada: `(roi.y_zero - y_extraido) / roi.px_por_100pct`, removendo a média (offset DC).
  2. Mapeia as colunas `0..W-1` no intervalo `[0, roi.duracao_s]` e gera a nova grade temporal de áudio com `n_amostras = round(duracao_s * fs)` (`2.500` amostras para `0,500 s` a `5.000 Hz`).
  3. Reamostra via **PCHIP** (`PchipInterpolator`), preservando monotonicidade local sem *overshoot* artificial (efeito Gibbs) nos transientes `S1`/`S2`, e remove novamente o DC residual (`sinal_5k_fisico`).
  4. Normaliza o pico para `ganho_pico = 0.95` e quantiza para inteiro assinalado de 16 bits (`np.int16`, faixa `[-32768, 32767]`).
- **Contribuição:** Garante aderência exata aos parâmetros de áudio exigidos na especificação (`fs = 5.000 Hz`, 16 bits PCM, mono, sem offset DC).

##### `ExtratorSinalAudio.salvar_wav(pcm_int16, caminho, fs=5000)` — [L169-L180](src/extracao_audio.py#L169-L180)
- **O que faz:** Executa a **Etapa 5**, gravando o vetor `pcm_int16` em formato little-endian `<i2` usando a biblioteca padrão `wave` (`nchannels=1`, `sampwidth=2` bytes = 16 bits, `framerate=5000`).
- **Contribuição:** Produz os arquivos finais `normal.wav`, `still.wav` e `vsd.wav` compatíveis com qualquer player de áudio.

##### `ExtratorSinalAudio.processar(self, roi, dir_wav=None)` — [L182-L204](src/extracao_audio.py#L182-L204)
- **O que faz:** Encadeia `filtrar_estrutura` → `extrair_curva_1d` → `reamostrar_e_quantizar` → (opcionalmente) `salvar_wav`, retornando `SinalReconstruido`.
- **Contribuição:** Interface única das Etapas 3, 4 e 5 chamada pelo pipeline principal para cada uma das 3 ROIs.

---

### 8. [`src/analise_espectral.py`](src/analise_espectral.py)

Responsável pela pós-análise dos áudios já reconstruídos: gera todas as **imagens intermediárias do pipeline**, os **gráficos comparativos** (formas de onda, FFT 1D e espectrogramas STFT) e o arquivo **JSON de métricas**. Contém a classe `AnalisadorAudio`.

> **Nota:** A FFT e a STFT presentes neste módulo atuam **apenas em 1D sobre os áudios já reconstruídos** para análise comparativa e validação frente ao artigo base; elas não participam da filtragem de imagem nem da geração dos `.wav`.

- **Constantes de classe ([L17-L27](src/analise_espectral.py#L17-L27)):** `JANELA_SISTOLE_S` (intervalos temporais relativos da sístole entre `S1` e `S2` para cada sinal) e `CORES_SINAIS` (paleta visual consistente nas figuras).

#### `AnalisadorAudio._espectro_fft(sinal, fs)` — [L30-L44](src/analise_espectral.py#L30-L44)
- **O que faz:** Aplica janela de Hann (`np.hanning`), calcula a FFT unilateral de sinal real (`np.fft.rfft` / `rfftfreq`), normaliza pelo ganho coerente da janela e divide por 2 os bins DC (`k=0`) e Nyquist (quando `n` é par).
- **Contribuição:** Fornece o espectro de magnitude em escala física correta para calcular picos de frequência, energia por banda e plotar o comparativo de FFT.

#### `AnalisadorAudio._contar_cruzamentos_zero(sinal)` — [L47-L53](src/analise_espectral.py#L47-L53)
- **O que faz:** Remove amostras exatamente iguais a `0.0` e conta trocas reais de sinal via `np.diff(np.signbit(...))`.
- **Contribuição:** Permite estimar a taxa de cruzamentos por zero (ZCR em Hz), útil para diferenciar sinais de baixa frequência (*Normal*/*Still*) do ruído de alta frequência (*VSD*).

#### `AnalisadorAudio._freq_pico(freqs, mag, f_min)` — [L56-L62](src/analise_espectral.py#L56-L62)
- **O que faz:** Encontra a frequência de maior magnitude acima de um piso `f_min` (evitando ruído sub-audível/DC).
- **Contribuição:** Identifica a frequência dominante do ciclo e da sístole (ex.: `122,2 Hz` no sopro musical de *Still*).

#### `AnalisadorAudio.calcular_metricas(self, resultado)` — [L64-L138](src/analise_espectral.py#L64-L138)
- **O que faz:** Calcula e devolve um dicionário completo com métricas geométricas (dimensões da ROI, `dx_grade`, `y_zero`, pixels de curva/texto, aderência), temporais (amplitude min/max, RMS do ciclo e da sístole, ZCR, estatísticas PCM) e espectrais (frequência de pico, centroide espectral e fração de energia nas bandas `10–80 Hz`, `90–170 Hz` e `170–500 Hz`, usando o helper interno `fracao_banda`, [L73-L77](src/analise_espectral.py#L73-L77)).
- **Contribuição:** Sustenta quantitativamente a análise comparativa do relatório técnico e as asserções fisiológicas de `testar_requisito2.py`.

#### `AnalisadorAudio.salvar_intermediarias(self, resultado, dir_saida)` — [L140-L169](src/analise_espectral.py#L140-L169)
- **O que faz:** Salva em `intermediarias/<sinal>/` todas as 9 imagens passo a passo do pipeline: `01_roi_painel.png`, `02_roi_plot.png`, `03_sem_grid_eixos.png`, `04_mascara_curva_vs_textos.png` (curva em azul, textos removidos em vermelho), `05_curva_limpa.png`, `06_gaussiano_req1.png`, `07_sobel_magnitude_req1.png`, `08_laplaciano_req1.png` e `09_pipeline_completo.png`.
- **Contribuição:** Atende diretamente ao entregável *"Imagens intermediárias do pipeline (imagem original, remoção de grid, remoção de texto/eixos, sinal limpo extraído)"*.

#### `AnalisadorAudio._plotar_pipeline_sinal(self, res, caminho)` — [L171-L227](src/analise_espectral.py#L171-L227)
- **O que faz:** Monta um painel vertical de 6 subgráficos (`09_pipeline_completo.png`) mostrando toda a jornada de um sinal: ROI + `y=0`, proeminência azul, remoção de textos, magnitude de Sobel (Req. 1), sobreposição da curva 1D extraída na ROI original e forma de onda final em `5.000 Hz`.
- **Contribuição:** Figura-resumo ideal para validação visual e apresentação do trabalho.

#### `AnalisadorAudio.salvar_visao_geral_segmentacao(self, imagem_rgb, resultados, caminho)` — [L229-L251](src/analise_espectral.py#L229-L251)
- **O que faz:** Desenha os 3 retângulos delimitadores detectados automaticamente sobre `Figure1.png`, rotulados com nome, dimensões em pixels e duração (`0.500 s`), salvando `01_segmentacao_rois.png`.
- **Contribuição:** Comprova visualmente o acerto da Etapa 1 (isolamento das 3 ROIs e descarte da legenda).

#### `AnalisadorAudio.salvar_comparativo_formas_onda(self, resultados, caminho)` — [L253-L278](src/analise_espectral.py#L253-L278)
- **O que faz:** Plota os 3 sinais reconstruídos empilhados na mesma escala de tempo (`0–0,5 s`) e amplitude (`-100%` a `+100%`), destacando a janela sistólica de cada um (`02_comparativo_formas_onda.png`).
- **Contribuição:** Comparativo direto de forma de onda exigido no Relatório Técnico.

#### `AnalisadorAudio.salvar_analise_espectral(self, resultados, caminho_fft, caminho_spec)` — [L280-L343](src/analise_espectral.py#L280-L343)
- **O que faz:** Gera duas figuras:
  1. `03_comparativo_fft.png`: FFT comparativa lado a lado (ciclo completo vs. apenas sístole), com destaque para as faixas `90–170 Hz` (*Still*) e `170–500 Hz` (*VSD*).
  2. `04_comparativo_espectrogramas.png`: espectrogramas STFT (`scipy.signal.spectrogram`, janela Hann `160` amostras, `nfft=512`, escala em dB de `0–600 Hz`), análogos à Figura 2 do artigo de Tomas et al. (2011).
- **Contribuição:** Conecta os sinais reconstruídos à assinatura acústica/clínica descrita no artigo de referência.

#### `AnalisadorAudio.gerar_relatorio_artefatos(self, imagem_rgb, resultados, dir_saida)` — [L345-L366](src/analise_espectral.py#L345-L366)
- **O que faz:** Orquestra todas as funções acima (`salvar_intermediarias`, `calcular_metricas`, `salvar_visao_geral_segmentacao`, `salvar_comparativo_formas_onda`, `salvar_analise_espectral`) e serializa as métricas em `metricas_reconstrucao.json`.
- **Contribuição:** Ponto de entrada único da camada de relatórios/evidências chamado por `reconstruir_audio.py`.

---

## Parte II — Scripts Executáveis (Raiz do Projeto)

---

### 9. [`reconstruir_audio.py`](reconstruir_audio.py)

Script executável principal do **Requisito 2**. Orquestra de ponta a ponta a leitura de `Figure1.png`, a reconstrução dos 3 áudios `.wav` e a geração dos artefatos visuais e métricas. Contém a constante `RAIZ_PROJETO` ([L4](reconstruir_audio.py#L4)) e a classe `PipelineRequisito2`.

#### `PipelineRequisito2.__init__(self, caminho_figura=None, dir_saida=None)` — [L10-L19](reconstruir_audio.py#L10-L19)
- **O que faz:** Define os caminhos padrão (`Figure1.png` e `resultados/requisito2/`) e instancia os três módulos do pipeline: `SegmentadorGraficos()`, `ExtratorSinalAudio(fs=5000, tamanho_gauss=3, sigma_gauss=0.8, ganho_pico=0.95)` e `AnalisadorAudio()`.
- **Contribuição:** Permite rodar o pipeline tanto pela linha de comando quanto parametrizado (ex.: `testar_requisito2.py` redirecionando `dir_saida`).

#### `PipelineRequisito2.executar(self)` — [L21-L49](reconstruir_audio.py#L21-L49)
- **O que faz:**
  1. Carrega `Figure1.png` em RGB (`ManipuladorImagem.carregar`).
  2. Segmenta os 3 gráficos (`self.segmentador.segmentar`).
  3. Processa cada ROI salvando `normal.wav`, `still.wav` e `vsd.wav` em `resultados/requisito2/audio/` (`self.extrator.processar`).
  4. Gera imagens intermediárias, figuras comparativas e `metricas_reconstrucao.json` (`self.analisador.gerar_relatorio_artefatos`).
  5. Imprime no terminal uma tabela resumo com dimensões da ROI, duração, aderência (%), faixa de amplitude, RMS sistólico, pico sistólico e energia por banda, retornando `(resultados, metricas)`.
- **Contribuição:** É o comando de execução direta (`python3 reconstruir_audio.py`) que produz todos os entregáveis do Requisito 2.

#### Ponto de entrada `__main__` — [L52-L53](reconstruir_audio.py#L52-L53)
- Executa `PipelineRequisito2().executar()` quando o script é chamado diretamente no terminal.

---

### 10. [`testar_requisito1.py`](testar_requisito1.py)

Script de **validação matemática, benchmark e geração de resultados visuais do Requisito 1**. Usa `scipy.ndimage.correlate` e `convolve` **exclusivamente como gabarito numérico** nos testes ([L7](testar_requisito1.py#L7)). Contém `ValidadorRequisito1`.

#### `ValidadorRequisito1.__init__(self, dir_saida=None)` — [L23-L27](testar_requisito1.py#L23-L27)
- **O que faz:** Configura o diretório de saída padrão (`resultados/requisito1/`) e instancia `self.filtro = FiltroEspacial()`.
- **Contribuição:** Inicializa o ambiente de validação e exportação dos testes do Requisito 1.

#### `ValidadorRequisito1.validar_matematica(self)` — [L29-L79](testar_requisito1.py#L29-L79)
- **O que faz:** Executa uma bateria rigorosa de asserções:
  1. Compara `Correlacao2D.correlacionar` e `convolucionar` (versões rápida e didática) contra `scipy.ndimage.correlate`/`convolve` (`mode="constant", cval=0`) em 7 formatos de kernel: `(3,3)`, `(2,2)`, `(1,5)`, `(3,7)`, `(4,4)`, `(2,5)` e `(41,55)` (maior que a imagem `37×53`).
  2. **Teste do impulso unitário:** comprova que a correlação devolve o kernel rotacionado `h[::-1, ::-1]` enquanto a convolução devolve `h`.
  3. Valida kernel identidade, descarte de canal alfa em RGBA, imagem `(H, W, 1)` no Sobel, proteção contra *underflow* em `gaussiano(3, 1e-200)`, `abs_norm` em imagem constante e lançamento de `ValueError` em entradas inválidas (`NaN`, tamanho não inteiro, imagem com 0 canais).
- **Contribuição:** Prova objetivamente a exatidão matemática e a robustez da função desenvolvida do zero.

#### `ValidadorRequisito1.validar_exemplos_imagens(self)` — [L81-L108](testar_requisito1.py#L81-L108)
- **O que faz:** Confere valores exatos calculados à mão em pixels específicos das imagens anexas (`Shapes.png` em `(100, 428)` e canto `(0, 0)` afetado pelo *zero padding*; `testpat.1k.color2.tif` em `(677, 204)` nos 3 canais RGB) e mede o ganho de velocidade entre `didatica=True` e `didatica=False` em um recorte `128×128` com Gaussiano `5×5`.
- **Contribuição:** Conecta a validação teórica às imagens reais do trabalho e documenta o ganho de desempenho (~220×) mantendo erro zero.

#### `ValidadorRequisito1._salvar_comparativo(self, nome_arq, img, m3, m9, gauss, gx, gy, mag, lap)` — [L110-L134](testar_requisito1.py#L110-L134)
- **O que faz:** Monta um mosaico `2×4` comparando Original, Média `3×3`, Média `9×9`, Gaussiano `5×5`, Sobel `|Gx|`, Sobel `|Gy|`, Sobel Magnitude e Laplaciano `|L|`, salvando em `resultados/requisito1/figuras_relatorio/`.
- **Contribuição:** Gera automaticamente as figuras comparativas usadas no relatório do Requisito 1.

#### `ValidadorRequisito1.aplicar_filtros_imagens(self)` — [L136-L160](testar_requisito1.py#L136-L160)
- **O que faz:** Percorre `Shapes.png`, `testpat.1k.color2.tif` e `Figure1.png`, aplica todos os 9 filtros (`identidade`, `media_3x3`, `media_9x9`, `media_1x5`, `gaussiano_5x5`, `sobel_gx`, `sobel_gy`, `sobel_magnitude`, `laplaciano`), salva cada PNG individualmente e gera o mosaico via `_salvar_comparativo`.
- **Contribuição:** Cumpre integralmente o requisito *"Testar com as imagens anexas"*.

#### `ValidadorRequisito1.executar(self)` e `__main__` — [L162-L169](testar_requisito1.py#L162-L169)
- **O que faz:** Executa sequencialmente `validar_matematica()`, `validar_exemplos_imagens()` e `aplicar_filtros_imagens()`.
- **Contribuição:** Comando único (`python3 testar_requisito1.py`) para validar e regenerar tudo do Requisito 1.

---

### 11. [`testar_requisito2.py`](testar_requisito2.py)

Script de **validação ponta a ponta e testes de regressão do Requisito 2**. Contém a classe `ValidadorRequisito2`.

#### `ValidadorRequisito2.__init__(self, dir_saida=None)` — [L19-L22](testar_requisito2.py#L19-L22)
- **O que faz:** Define o diretório de saída (`resultados/requisito2/` por padrão).
- **Contribuição:** Permite executar a validação sobre a pasta oficial ou em diretórios temporários isolados.

#### `ValidadorRequisito2.validar_sinal_sintetico(self)` — [L24-L146](testar_requisito2.py#L24-L146)
- **O que faz:** Constrói imagens artificiais com verdade conhecida (*ground truth*) para testar cada caso crítico de forma controlada:
  1. **Senoide `120 Hz` com grade, eixo, oclusão interna de 6 px e rótulo azul falso:** verifica remoção do texto, interpolação da oclusão, frequência recuperada (`120 Hz ± 2 Hz`), amplitude (`0,50 ± 0,05`) e média zero.
  2. **Guarda de grade horizontal incompleta:** confirma que `SegmentadorGraficos` lança `RuntimeError` quando não há 6 intervalos verticais.
  3. **Senoide de alta frequência (`300 Hz`):** valida que `distance_transform_edt` preserva a amplitude sem superestimar a espessura do traço.
  4. **Pico de topo plano e oclusão próxima à borda (`<15%`):** garante ausência de entalhe em platôs e preservação de trechos válidos na extremidade.
  5. **Robustez em `Figure1.png`:** testa entrada `RGBA` e imagem deslocada `+20 px` para a direita.
  6. **Unitários de `AnalisadorAudio`:** valida ganhos DC/Nyquist em `_espectro_fft`, ZCR sem falsos cruzamentos em zeros repetidos e métricas com nomes customizados.
- **Contribuição:** Garante matematicamente que a reconstrução de frequência e amplitude não possui viés nem regressões em casos de borda.

#### `ValidadorRequisito2.executar(self)` — [L148-L225](testar_requisito2.py#L148-L225)
- **O que faz:** Executa `validar_sinal_sintetico()` e depois roda o `PipelineRequisito2` real sobre `Figure1.png`, realizando 5 verificações automatizadas:
  1. **Auditoria de uso do Requisito 1 (helper `corr_rastreada`, [L156-L158](testar_requisito2.py#L156-L158)):** intercepta temporariamente `Correlacao2D.correlacionar` (restaurando no `finally`) para comprovar que ela é chamada `≥ 12` vezes durante o pipeline.
  2. **Segmentação e limpeza:** valida 3 ROIs, duração `0,500 s`, 10 intervalos de grade, largura coerente, remoção de textos (>200 px) e aderência ≥ 98%.
  3. **Integridade dos 3 `.wav`:** abre `normal.wav`, `still.wav` e `vsd.wav` via `wave` e valida 1 canal (mono), 2 bytes (16 bits), `5.000 Hz`, `2.500` frames, pico ≥ `30.000` e DC residual < `20`.
  4. **Coerência fisiológica com o artigo:** confirma *Still* concentrado em `90–170 Hz` (`≥ 75%`), *VSD* banda larga em `170–500 Hz` (`≥ 35%`) com RMS sistólico > `3×` o *Normal*, e ordenação `RMS_Normal < RMS_Still < RMS_VSD`.
  5. **Existência dos artefatos:** confere a presença de todas as figuras comparativas, `09_pipeline_completo.png` dos 3 sinais e `metricas_reconstrucao.json`.
- **Contribuição:** Funciona como teste de aceitação completo do Requisito 2 (`python3 testar_requisito2.py`).

#### Ponto de entrada `__main__` — [L228-L229](testar_requisito2.py#L228-L229)
- Executa `ValidadorRequisito2().executar()` ao rodar o arquivo diretamente.
