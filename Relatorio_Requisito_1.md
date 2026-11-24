# Relatório Técnico — Requisito 1: Função Genérica de Correlação 2D

**Disciplina:** Introdução ao Processamento Digital de Imagens (Período 2026.2)  
**Professor:** Leonardo  
**Objetivo Geral do Trabalho:** Automatizar a extração e a reconstrução de sinais de áudio (`.wav`) a partir dos traçados visuais de sons cardíacos de `Figure1.png` (*Normal*, *Still* e *VSD*).  
**Escopo deste Relatório:** Documentação detalhada, passo a passo, do desenvolvimento, arquitetura, validação matemática e testes experimentais do **Requisito 1**, projetado de forma modular para integração direta ao **Requisito 2**.

---

## 1. Introdução e Objetivos

A filtragem espacial no domínio do espaço é a base para diversas operações fundamentais em Processamento Digital de Imagens (PDI), como redução de ruído (suavização), realce de estruturas e detecção de bordas. No contexto deste trabalho prático, o **Requisito 1** exige o desenvolvimento **do zero** de uma função genérica de **correlação bidimensional não normalizada** com preenchimento manual por zeros (*zero padding*) que preserve as dimensões espaciais originais da imagem, sem utilizar rotinas prontas de filtragem (`scipy.signal.correlate2d`, `scipy.ndimage.correlate`, `cv2.filter2D`) nem funções automáticas de padding (`np.pad`).

Os objetivos específicos cumpridos nesta etapa foram:

1. Implementar a correlação 2D não normalizada no domínio do espaço para qualquer máscara $h$ de dimensões $k_h \times k_w$ (ímpares, pares, retangulares ou maiores que a imagem) e para imagens 2D (escala de cinza) e 3D (RGB/RGBA).
2. Disponibilizar duas versões matematicamente equivalentes: uma **didática** (laços explícitos por pixel e por elemento do kernel) e uma **otimizada no domínio do espaço** (laços sobre os deslocamentos do kernel com soma de fatias NumPy).
3. Estruturar o código em Python de forma simples, limpa e orientada a classes, fornecendo filtros espaciais prontos (`Média`, `Gaussiano`, `Sobel` e `Laplaciano`) para a Etapa 3 do **Requisito 2**.
4. Validar rigorosamente a implementação contra referência numérica e aplicar os filtros nas imagens anexas (`Shapes.png` e `testpat.1k.color2.tif`) e na imagem alvo do trabalho (`Figure1.png`).

---

## 2. Fundamentação Teórica

### 2.1. Correlação 2D Não Normalizada (Forma Geral)

Dada uma imagem bidimensional $I$ de tamanho $H \times W$ e uma máscara (*kernel*) $h$ de tamanho arbitrário $k_h \times k_w$, a correlação 2D não normalizada no pixel $(i, j)$ — adotando a convenção matricial `(linha, coluna)` do NumPy — é definida por:

$$G(i, j) = \sum_{u=0}^{k_h - 1} \sum_{v=0}^{k_w - 1} h(u, v) \cdot I(i + u - p_t,\; j + v - p_l)$$

onde a âncora (ponto de referência do kernel) é definida por:

$$p_t = \left\lfloor \frac{k_h}{2} \right\rfloor, \qquad p_l = \left\lfloor \frac{k_w}{2} \right\rfloor$$

e $I(r, c) = 0$ sempre que $(r, c)$ estiver fora do domínio $[0, H-1] \times [0, W-1]$ (*zero padding*).

- **Para kernels ímpares** $(2a+1) \times (2b+1)$, a expressão equivale diretamente à formulação clássica $\sum_{s=-a}^{a}\sum_{t=-b}^{b} h(s,t)\,I(i+s, j+t)$, com $s = u - a$ e $t = v - b$.
- **Para kernels pares ou retangulares** (ex.: $2\times 2$, $1\times 5$, $2\times 5$), a âncora em $(\lfloor k_h/2 \rfloor, \lfloor k_w/2 \rfloor)$ mantém compatibilidade exata com a convenção de `scipy.ndimage.correlate(..., mode='constant', cval=0)` e garante que as dimensões da saída permaneçam exatamente $(H, W)$.
- **Não normalizada:** a operação realiza apenas o produto interno ponto a ponto, sem dividir pela norma dos pixels ou do kernel (como na Correlação Cruzada Normalizada). A normalização de energia, quando necessária (Média, Gaussiano), é incorporada nos próprios coeficientes de $h$.

### 2.2. Correlação vs. Convolução

Diferente da convolução, a correlação desliza $h$ diretamente sobre $I$ sem rotacioná-lo em $180^\circ$. As duas operações relacionam-se pela identidade:

$$I * h = I \star \operatorname{rot}_{180^\circ}(h)$$

Em termos de validação, correlacionar uma imagem contendo um único impulso unitário ($1$ no centro e $0$ no restante) com um kernel assimétrico $h$ produz exatamente $h$ rotacionado em $180^\circ$, enquanto a convolução devolve o próprio $h$. Para filtros direcionais como Sobel $G_x$, a correlação produz valores positivos em transições escuro $\rightarrow$ claro da esquerda para a direita.

### 2.3. Conversão RGB para Escala de Cinza

Para filtros de suavização em imagens RGB, a correlação 2D é aplicada independentemente em cada canal (R, G e B), preservando a informação cromática. Para filtros derivativos de borda (Sobel e Laplaciano), a imagem colorida é convertida previamente em luminância 2D pela fórmula padrão ITU-R 601:

$$L = 0{,}299\,R + 0{,}587\,G + 0{,}114\,B$$

---

## 3. Passo a Passo da Implementação e Arquitetura

Todo o desenvolvimento seguiu uma sequência incremental de 6 passos, com o código dividido em classes coesas no pacote `src/` e um script dedicado à validação (`testar_requisito1.py`).

### Passo 1 — Inspeção do Ambiente e dos Arquivos Fornecidos

Antes de escrever o código, foram verificados os recursos do ambiente e os arquivos da pasta do trabalho:

- **Ambiente Python:** Python `3.10.12` com `NumPy 2.2.6`, `Pillow 9.0.1`, `SciPy 1.15.3` (utilizado **exclusivamente** no script de validação) e `Matplotlib 3.10.8`.
- **Conferência de `Imagens.rar`:** mediante leitura direta dos cabeçalhos RAR v5 em Python, confirmou-se que o arquivo compactado contém exatamente duas imagens — `Shapes.png` (`4.558` bytes) e `testpat.1k.color2.tif` (`263.204` bytes) — ambas já presentes e íntegras no diretório raiz.
- **Dimensões e formatos verificados:**
  - `Shapes.png`: RGB, `(400, 800, 3)`, `uint8` (apenas intensidades `{0, 255}`).
  - `testpat.1k.color2.tif`: RGB, `(1024, 1024, 3)`, `uint8`.
  - `Figure1.png`: RGB, `(867, 707, 3)`, `uint8`.

### Passo 2 — Arquitetura Modular Orientada a Classes

Para evitar acoplamento e facilitar a reutilização no Requisito 2, o projeto foi separado em quatro classes principais:

| Arquivo | Classe | Responsabilidade |
| :--- | :--- | :--- |
| `src/correlacao.py` | `Correlacao2D` | Validação de entradas, *zero padding* manual, correlação 2D (didática e rápida) e convolução 2D. |
| `src/kernels.py` | `Kernels` | Fábrica de máscaras 2D (Identidade, Média, Gaussiano, Sobel $G_x$/$G_y$, Laplaciano). |
| `src/imagem.py` | `ManipuladorImagem` | Leitura segura (sem canal alfa), conversão RGB $\rightarrow$ cinza (ITU-R 601) e exportação `float64` $\rightarrow$ `uint8`. |
| `src/filtros.py` | `FiltroEspacial` | Fachada de alto nível que combina `Correlacao2D`, `Kernels` e `ManipuladorImagem` (pronta para o Requisito 2). |
| `testar_requisito1.py` | `ValidadorRequisito1` | Bateria de testes numéricos, comparação de desempenho e geração dos resultados visuais. |

### Passo 3 — Núcleo da Correlação 2D (`Correlacao2D`)

A classe `Correlacao2D` (`src/correlacao.py`) executa quatro etapas internas:

1. **Preparação e validação (`_preparar`):** converte imagem e kernel para `float64` (evitando *overflow* acima de 255 e *underflow* em valores negativos de filtros derivativos), valida se o kernel é 2D não vazio, descarta automaticamente o canal Alpha caso a entrada possua 4 canais (RGBA) e garante que a imagem seja 2D ou 3D.
2. **Preenchimento manual com zeros (`zero_padding`):** calcula `pad_top = kh // 2` e `pad_left = kw // 2`, aloca manualmente uma matriz `np.zeros((H + kh - 1, W + kw - 1), dtype=np.float64)` (sem `np.pad`) e copia o canal original para o interior `[pad_top : pad_top + H, pad_left : pad_left + W]`.
   - Como o tamanho total da moldura é $(H + k_h - 1) \times (W + k_w - 1)$, a região válida de saída tem sempre exatamente $(H, W)$, inclusive para kernels pares ($2\times 2$) ou maiores que a própria imagem ($41\times 55$ sobre $37\times 53$).
3. **Execução no domínio do espaço (duas versões equivalentes):**
   - **Versão didática (`_correlacionar_canal_didatica`):** percorre explicitamente os 4 laços `(i, j)` da imagem e `(u, v)` do kernel acumulando `kernel[u, v] * padded[i + u, j + v]`.
   - **Versão rápida (`_correlacionar_canal_rapida`):** percorre os 2 laços `(u, v)` do kernel acumulando `kernel[u, v] * padded[u : u + H, v : v + W]`. Mantém a execução 100% no domínio do espaço, produz o mesmo resultado numérico e elimina o gargalo de laços Python por pixel.
4. **Preservação de precisão (`float64`):** o método `correlacionar` retorna sempre em `float64` (processando canal a canal via `np.stack` quando a entrada é 3D). Não truncar para `uint8` internamente é indispensável para combinar $G_x$ e $G_y$ na magnitude $\sqrt{G_x^2 + G_y^2}$ sem perder bordas negativas.

### Passo 4 — Construção das Máscaras (`Kernels`)

A classe `Kernels` (`src/kernels.py`) concentra as máscaras utilizadas na validação e no pipeline futuro:

- **Identidade ($k \times k$):** matriz de zeros com `1.0` na posição central — testa alinhamento e ausência de deslocamento.
- **Média ($k_h \times k_w$):** matriz uniforme com peso $\frac{1}{k_h \cdot k_w}$ — suporta máscaras quadradas (`3×3`, `9×9`), pares (`2×2`) e retangulares (`1×5`, `3×7`).
- **Gaussiano ($k \times k$, parâmetro $\sigma$):** amostrado por $g(x, y) = \exp\!\left(-\frac{x^2 + y^2}{2\sigma^2}\right)$ em grade centrada e normalizado por $\sum g$ para garantir soma exatamente igual a $1$ (preservando o brilho médio).
- **Sobel ($3 \times 3$):**
  $$G_x = \begin{bmatrix}-1 & 0 & 1\\ -2 & 0 & 2\\ -1 & 0 & 1\end{bmatrix}, \qquad G_y = \begin{bmatrix}-1 & -2 & -1\\ 0 & 0 & 0\\ 1 & 2 & 1\end{bmatrix}$$
- **Laplaciano ($3 \times 3$):** máscara isotrópica padrão 4-vizinhos (`[[0,1,0],[1,-4,1],[0,1,0]]`) e opção 8-vizinhos (`diagonal=True`, centro `-8`).

### Passo 5 — Leitura, Conversão de Cor e Exportação (`ManipuladorImagem`)

A classe `ManipuladorImagem` (`src/imagem.py`) resolve três problemas práticos de PDI:

1. **Leitura robusta (`carregar`):** converte explicitamente via Pillow para `"RGB"` ou `"L"` e reconstrói o array via `np.frombuffer(im.tobytes(), dtype=np.uint8)`, evitando canais alfa indesejados, imagens paletizadas e avisos de depreciação entre Pillow 9 e NumPy 2.
2. **Luminância explícita (`para_cinza`):** implementa diretamente $0{,}299R + 0{,}587G + 0{,}114B$ em `float64`.
3. **Exportação adequada ao tipo de filtro (`para_uint8` e `salvar`):**
   - `modo="clip"`: arredonda e limita a `[0, 255]` — usado em filtros passa-baixa/identidade (soma dos pesos $\approx 1$).
   - `modo="abs_norm"`: aplica $|G|$ e reescalona (*min-max*) para `[0, 255]` — evita que bordas negativas sejam zeradas em filtros derivativos (Sobel, Laplaciano).
   - `modo="abs_fixa"`: divide $|G|$ por uma constante teórica `escala_max` (ex.: $4 \times 255 = 1020$ para Sobel) para comparações em escala absoluta.
   - `modo="sinal"`: mapeia $0 \mapsto 128$, preservando visualmente bordas positivas (claras) e negativas (escuras).

### Passo 6 — Fachada de Filtros Espaciais (`FiltroEspacial`)

A classe `FiltroEspacial` (`src/filtros.py`) encapsula o fluxo completo de filtragem (`aplicar`, `media`, `gaussiano`, `sobel`, `laplaciano`). Em `sobel(imagem)`, a entrada é convertida automaticamente para cinza, correlacionada com `sobel_x()` e `sobel_y()`, e a magnitude do gradiente é calculada via `np.hypot(gx, gy)`, retornando `(gx, gy, magnitude)` em `float64`.

---

## 4. Validação Matemática e Testes Automatizados

O script `testar_requisito1.py` executa três baterias automatizadas de verificação:

1. **Validação contra referência (`scipy.ndimage.correlate`, `mode='constant'`, `cval=0`):**
   - Imagem aleatória `37×53` testada com kernels `3×3`, `2×2`, `1×5`, `3×7`, `4×4`, `2×5` e `41×55` (maior que a imagem).
   - Verificado `shape == img.shape`, `dtype == float64` e `np.allclose` tanto na versão rápida quanto na didática (todos aprovados).
2. **Provas de propriedades algébricas:**
   - **Teste do impulso:** correlação de um impulso unitário $7\times 7$ com `arange(1, 10).reshape(3, 3)` retornou exatamente `h[::-1, ::-1]` (`[[9,8,7],[6,5,4],[3,2,1]]`), provando que a operação implementada é correlação e não convolução; `convolucionar` retornou o próprio `h`.
   - **Identidade:** `Correlacao2D.correlacionar(I, Kernels.identidade(3))` preservou exatamente `I`.
   - **Descarte de canal alfa:** entrada RGBA `(15, 20, 4)` produziu saída `(15, 20, 3)`.
3. **Conferência numérica nos exemplos reais das imagens anexas:**
   - Em `Shapes.png` com média `3×3`: na quina do quadrado `(100, 428)`, o valor obtido foi exatamente $(5 \times 255)/9 = 141{,}6667$; no canto superior esquerdo `(0, 0)` (efeito do *zero padding*), o valor foi exatamente $(4 \times 255)/9 = 113{,}3333$.
   - Em `testpat.1k.color2.tif` com média `3×3`: no pixel `(677, 204)` (fronteira entre azul puro, linha de antisserrilhamento e cinza), os canais R, G e B resultaram exatamente em `[502/9, 502/9, 1942/9] = [55,78, 55,78, 215,78]`.

### Comparação de Desempenho: Versão Didática vs. Versão Rápida

Medição realizada em recorte `128×128` em escala de cinza de `Shapes.png`:

| Kernel | Versão Didática (4 laços) | Versão Rápida (2 laços + fatias) | Ganho de Velocidade | Erro Máximo Absoluto |
| :--- | :---: | :---: | :---: | :---: |
| Média `3×3` | `94,27 ms` | `1,38 ms` | **68,4×** | `0,00e+00` |
| Gaussiano `5×5` ($\sigma=1{,}2$) | `203,97 ms` | `1,18 ms` | **172,7×** | `0,00e+00` |
| Média `7×7` | `378,93 ms` | `1,74 ms` | **217,9×** | `0,00e+00` |

O erro máximo absoluto de `0,00e+00` comprova que ambas as implementações são numericamente idênticas, enquanto a versão rápida torna viável processar imagens de alta resolução (`1024×1024×3`) em frações de segundo.

---

## 5. Resultados Experimentais

Os filtros foram aplicados em todas as imagens do diretório (`Shapes.png`, `testpat.1k.color2.tif` e `Figure1.png`), salvando 9 saídas por imagem em `resultados/requisito1/<imagem>/`.

### 5.1. Tempos de Execução e Faixas Numéricas (`float64`)

| Imagem (Dimensões) | Filtro | Tempo | Faixa de Valores (`float64`) |
| :--- | :--- | :---: | :--- |
| `Shapes.png` `(400×800×3)` | Média `3×3` (RGB) | `140,98 ms` | `[0,00 ; 255,00]` |
| `Shapes.png` `(400×800×3)` | Média `9×9` (RGB) | `704,98 ms` | `[0,00 ; 255,00]` |
| `Shapes.png` `(400×800×3)` | Gaussiano `5×5` (RGB) | `292,72 ms` | `[0,00 ; 255,00]` |
| `Shapes.png` `(400×800×3)` | Sobel (Cinza) | `185,22 ms` | $G_x \in [-1020{,}0 ; 1020{,}0]$, $\|\nabla\|_{\max} = 1140{,}4$ |
| `Shapes.png` `(400×800×3)` | Laplaciano (Cinza) | `65,54 ms` | `[-765,00 ; 765,00]` |
| `testpat.1k.color2.tif` `(1024×1024×3)` | Média `3×3` (RGB) | `502,34 ms` | `[0,00 ; 255,00]` |
| `testpat.1k.color2.tif` `(1024×1024×3)` | Média `9×9` (RGB) | `3167,09 ms` | `[0,00 ; 255,00]` |
| `testpat.1k.color2.tif` `(1024×1024×3)` | Gaussiano `5×5` (RGB) | `1037,74 ms` | `[0,00 ; 255,00]` |
| `testpat.1k.color2.tif` `(1024×1024×3)` | Sobel (Cinza) | `339,75 ms` | $G_x \in [-1020{,}0 ; 1020{,}0]$, $\|\nabla\|_{\max} = 1140{,}4$ |
| `testpat.1k.color2.tif` `(1024×1024×3)` | Laplaciano (Cinza) | `391,85 ms` | `[-1020,00 ; 1020,00]` |
| `Figure1.png` `(867×707×3)` | Média `3×3` (RGB) | `452,09 ms` | `[23,78 ; 255,00]` |
| `Figure1.png` `(867×707×3)` | Média `9×9` (RGB) | `1695,62 ms` | `[73,32 ; 255,00]` |
| `Figure1.png` `(867×707×3)` | Gaussiano `5×5` (RGB) | `813,13 ms` | `[56,30 ; 255,00]` |
| `Figure1.png` `(867×707×3)` | Sobel (Cinza) | `254,94 ms` | $G_x \in [-1020{,}0 ; 1020{,}0]$, $\|\nabla\|_{\max} = 1097{,}7$ |
| `Figure1.png` `(867×707×3)` | Laplaciano (Cinza) | `171,52 ms` | `[-547,08 ; 688,04]` |

### 5.2. Comparativos Visuais

![Comparativo de Filtros em Shapes.png](resultados/requisito1/figuras_relatorio/comparativo_shapes.png)

- **`Shapes.png`:** A média `9×9` torna nítido o borramento nas quinas e a moldura cinza escura ao redor de toda a imagem causada pelo *zero padding* sobre o fundo branco. O filtro Sobel isola perfeitamente as arestas verticais (`|Gx|`), horizontais (`|Gy|`) e o contorno completo (`Magnitude`), exibindo também a borda artificial no perímetro externo devido aos zeros do padding.

![Comparativo de Filtros em testpat.1k.color2.tif](resultados/requisito1/figuras_relatorio/comparativo_testpat.png)

- **`testpat.1k.color2.tif`:** O processamento canal a canal mantém intactas as cores dos blocos uniformes (exceto nas bordas externas pelo *zero padding*), suavizando apenas as fronteiras e os padrões de alta frequência no centro. Os filtros Sobel e Laplaciano realçam as transições de luminância e as grades finas ao redor da imagem central.

![Comparativo de Filtros em Figure1.png](resultados/requisito1/figuras_relatorio/comparativo_figure1.png)

- **`Figure1.png`:** O teste exploratório confirma que a filtragem espacial responde bem aos fonocardiogramas: o Gaussiano atenua serrilhamentos preservando a continuidade das ondas, enquanto o Sobel destaca fortemente tanto os picos de `S1`, `S2`, `SM` e `VSD` quanto a grade e os textos — o que reforça a importância de executar a remoção de grade/textos (Etapa 2 do Requisito 2) **antes** da detecção de bordas/suavização (Etapa 3).

---

## 6. Discussão, Limitações e Preparação para o Requisito 2

1. **Artefatos de borda do *Zero Padding*:** Por assumir valor `0` fora dos limites da imagem, o *zero padding* escurece bordas claras em filtros de suavização e gera resposta falsa de borda ao longo de todo o contorno em Sobel e Laplaciano. No Requisito 2, isso deverá ser considerado ao recortar as ROIs de `Figure1.png` (adicionando pequena margem ou descartando 1–2 pixels de contorno após filtrar).
2. **Importância do tipo `float64` e da normalização na exportação:** Como demonstrado na tabela de faixas numéricas, o Sobel alcança `[-1020, +1020]` e o Laplaciano `[-1020, +1020]`. Manter o retorno em `float64` e separar a conversão visual (`ManipuladorImagem.para_uint8`) evitou perda de sinal e saturação silenciosa.
3. **Prontidão para o Requisito 2:** Toda a infraestrutura espacial está pronta para ser importada diretamente (`from src import FiltroEspacial, Kernels, ManipuladorImagem`) no pipeline de extração de áudio de `Figure1.png`:
   - Após isolar cada gráfico (`Normal`, `Still`, `VSD`) e segmentar o traçado azul removendo grade, eixos e anotações, `FiltroEspacial.gaussiano` e `FiltroEspacial.sobel` poderão ser aplicados diretamente sobre a matriz 2D limpa para estabilizar e detectar a estrutura da curva antes da amostragem em $f_s = 5.000\text{ Hz}$ (16 bits PCM mono).

---

## 7. Conclusão

O Requisito 1 foi integralmente atendido com implementação própria no domínio do espaço, zero padding manual e organização modular orientada a classes. A validação numérica comprovou equivalência exata com `scipy.ndimage.correlate` (incluindo kernels pares, retangulares e maiores que a imagem), provou o comportamento de correlação pelo teste do impulso e demonstrou ganho de até `217,9×` na versão otimizada com erro nulo (`0,00e+00`) em relação aos laços didáticos. Os resultados visuais em `Shapes.png`, `testpat.1k.color2.tif` e `Figure1.png` confirmam que o módulo está pronto para sustentar o desenvolvimento do Requisito 2.
