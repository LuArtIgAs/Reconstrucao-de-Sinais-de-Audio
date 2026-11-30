---
title: "Documentação Completa do Código"
subtitle: "Reconstrução de Sinais de Áudio a partir de Imagens — Trabalho Prático de PDI"
date: "Novembro de 2026"
lang: pt-BR
toc: true
toc-depth: 3
numbersections: false
---

# Documentação Completa do Código

**Reconstrução de Sinais de Áudio a partir de Imagens — Trabalho Prático de Introdução ao Processamento Digital de Imagens (PDI)**

Este documento explica **cada arquivo, cada classe, cada função e cada linha** do código Python do projeto, na versão do commit `e72e91b` ("refactor: legibilidade e comentários em todo o código"). A ordem segue a *Visão Geral da Arquitetura* de `Relatorio_Funcoes_Codigo.md`:

1. **O que mudou na refatoração**: resumo das alterações em relação à versão anterior.
2. **Parte I — Pacote `src/`**: primeiro o núcleo do **Requisito 1** (`__init__.py`, `correlacao.py`, `kernels.py`, `imagem.py`, `filtros.py`), depois o pipeline do **Requisito 2** (`segmentacao.py`, `extracao_audio.py`, `analise_espectral.py`).
3. **Parte II — Scripts executáveis da raiz**: `reconstruir_audio.py`, `testar_requisito1.py` e `testar_requisito2.py`.
4. **Parte III — Como executar cada requisito e como ver os resultados.**

> **Como ler as referências.** `L12` é a linha 12 do arquivo em discussão; `L12–L15` é um intervalo. Cada função aparece com o código-fonte completo (inclusive docstrings e comentários), seguido da explicação. Linhas de docstring e de comentário são explicadas em bloco, porque são texto e não instruções; todas as linhas de código são explicadas individualmente ou em grupos pequenos.

## O que mudou na refatoração

O commit `e72e91b` reorganizou o código para facilitar a leitura **sem alterar o comportamento**. Isso foi conferido assim: rodei `testar_requisito1.py` e `testar_requisito2.py` na versão nova (todos os testes passam), e o arquivo `metricas_reconstrucao.json` gerado é **idêntico**, campo a campo, ao da versão anterior.

### Mudanças que aparecem em todos os arquivos

| Mudança | Exemplo | Por quê |
|---|---|---|
| **Docstring de módulo** no topo de cada arquivo | `"""Requisito 2 — Etapas 1 e 2: ..."""` | Diz o que o arquivo faz antes de qualquer código. |
| **Type hints** em todas as assinaturas | `def carregar(caminho: str \| Path, modo: str = "RGB") -> np.ndarray:` | Documenta os tipos de entrada e saída; editores passam a autocompletar e apontar erros. |
| **Docstrings em estilo Google** (`Args:`, `Returns:`, `Raises:`) | ver `Correlacao2D.correlacionar` | Explica parâmetros, retorno e exceções de cada função. |
| **Constantes nomeadas** no lugar de números soltos | `LIMIAR_BRANCO = 248.0`, `PCM16_MAX = 32767.0` | O número ganha nome e comentário com a justificativa; muda-se em um lugar só. |
| **Nomes de variáveis mais descritivos** | `ys_idx` → `indices_linha`, `y_cent` → `y_centroide` | O código se lê como a explicação do algoritmo. |
| **Comentários de seção** | `# --- 1. Centroide, topo e base por coluna ---` | Divide funções longas em passos visíveis. |

### Mudanças estruturais, arquivo por arquivo

| Arquivo | Linhas (antes → depois) | Principais mudanças |
|---|---|---|
| `src/__init__.py` | 19 → 33 | Docstring com o mapa do pacote. |
| `src/correlacao.py` | 104 → 203 | Docstring com a fórmula; `_executar` usa expressão condicional e *list comprehension*; variável `kernel_rotacionado_180` em `convolucionar`. |
| `src/kernels.py` | 52 → 117 | **Novo** `_validar_impar_positivo` (validação compartilhada por `identidade` e `gaussiano`). |
| `src/imagem.py` | 62 → 105 | **Novas constantes** `PESO_R/G/B` e `EPS_MAXIMO_NULO`. |
| `src/filtros.py` | 34 → 56 | Docstrings; o comportamento é o mesmo. |
| `src/segmentacao.py` | 250 → 451 | **~25 constantes** de limiar no topo; **nova** `GeometriaPlot` (*NamedTuple*) como retorno de `_detectar_area_util`; **novo** `_centros_dos_grupos`; `detectar_faixas_paineis` usa *list comprehension*. |
| `src/extracao_audio.py` | 204 → 379 | **Constantes** `EPS_PESO_CENTROIDE`, `EPS_PICO_NULO`, `PCM16_MAX`; `extrair_curva_1d` dividida em **3 auxiliares novos**: `_interpolar_lacunas`, `_estimar_meia_espessura`, `_taxa_aderencia`. |
| `src/analise_espectral.py` | 366 → 607 | **~20 constantes**; **nova** função de módulo `_limitar`; **novo** `MetricasSinal` (*TypedDict*); **novos** `_centroide_espectral`, `_rms_pct`, `_zcr_hz`, `_fracao_banda`, `_janela_sistole`, `_recortar_sistole`, `_cor`, `_imagem_diagnostico_textos`, `_salvar_figura`; `salvar_analise_espectral` dividida em `_salvar_comparativo_fft` e `_salvar_espectrogramas`. |
| `reconstruir_audio.py` | 53 → 120 | Constante `TAXA_AMOSTRAGEM_HZ`; **novo** `_imprimir_tabela_resumo`. |
| `testar_requisito1.py` | 169 → 244 | Constantes `IMAGENS_ENTRADA` e `ALTURA_MAX_KERNEL_DIDATICA`; **nova** função `_esperar_value_error`. |
| `testar_requisito2.py` | 229 → 340 | **Novos auxiliares de módulo** `_desenhar_senoide`, `_roi_sintetica`, `_esperar_runtime_error`, `_contar_chamadas_correlacao` (gerenciador de contexto), `_amplitude_robusta`; **novo** método `_validar_wav`. |

### Consequência prática: Python 3.10 ou superior

As novas assinaturas usam a sintaxe de união de tipos `str | Path | None` (PEP 604). Como o projeto não usa `from __future__ import annotations`, essas anotações são avaliadas quando o módulo é importado, e **essa sintaxe só existe a partir do Python 3.10**. Em Python 3.9, o `import src` falharia com `TypeError: unsupported operand type(s) for |`. O projeto foi validado com Python 3.10.12.

### Um comentário impreciso no código

Em `src/analise_espectral.py`, L151, o comentário diz `np.hanning(1) == [0]`. Na verdade `np.hanning(1)` vale `[1.]`; a janela degenerada (soma zero) é `np.hanning(2) == [0., 0.]`. A lógica do código está correta, porque testa `soma_janela <= 0.0` e não depende do tamanho; só o exemplo do comentário está errado. Detalhes na seção 8.5.

## Convenções usadas no código

| Convenção | Significado |
|---|---|
| Imagem `(H, W)` | Matriz 2D em escala de cinza: `H` linhas (altura) × `W` colunas (largura). |
| Imagem `(H, W, C)` | Matriz 3D colorida: `C` canais (3 = RGB, 4 = RGBA). |
| Índice `[i, j]` ou `[y, x]` | Linha primeiro, coluna depois. **O eixo `y` cresce para baixo** (linha 0 é o topo). |
| `float64` | Todo cálculo é feito em ponto flutuante de 64 bits para não truncar valores negativos (Sobel, Laplaciano) nem estourar `uint8`. |
| `uint8` | Formato das imagens em disco (`0` a `255`). |
| `@staticmethod` | Método que não usa nem a instância (`self`) nem a classe (`cls`). |
| `@classmethod` | Método que recebe a classe (`cls`) como primeiro argumento e pode chamar outros métodos dela sem instanciá-la. |
| `@dataclass` | Gera automaticamente `__init__`, `__repr__` e `__eq__` a partir dos campos anotados. |
| `NamedTuple` | Tupla imutável cujos campos têm nome (`geo.y_zero` em vez de `geo[1]`). |
| `TypedDict` | Descreve as chaves e os tipos de um dicionário comum (só para documentação e verificação estática). |
| Prefixo `_` | Função ou método "interno" (convenção Python): faz parte da implementação, não da API pública. |
| `MAIÚSCULAS` | Constante de módulo ou de classe (convenção PEP 8). |
| `x: int \| None = None` | *Type hint*: `x` é inteiro **ou** `None`, com padrão `None`. Não muda o comportamento em tempo de execução. |
| `-> np.ndarray` | *Type hint* do retorno da função. |
| `"""..."""` logo após `def`/`class` | **Docstring**: documentação exibida por `help()` e pelos editores. |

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

### Como os dados fluem

**Requisito 1** — implementar a correlação 2D do zero:

```text
imagem (arquivo) ──ManipuladorImagem.carregar──▶ ndarray uint8
      │
      ▼
FiltroEspacial.(media | gaussiano | sobel | laplaciano)
      │   escolhe o kernel em Kernels.*
      ▼
Correlacao2D.correlacionar ──▶ zero padding manual + soma ponderada ──▶ ndarray float64
      │
      ▼
ManipuladorImagem.salvar (modo "clip" ou "abs_norm") ──▶ PNG
```

**Requisito 2** — reconstruir áudio a partir dos gráficos de `Figure1.png`:

```text
Figure1.png
  │  Etapas 1 e 2 — SegmentadorGraficos.segmentar
  ▼
3 × RoiGrafico  (recorte, calibração de eixos, máscara da curva sem grade/eixos/textos)
  │  Etapa 3  — filtragem espacial com o Requisito 1 (Gaussiano, Sobel, Laplaciano)
  │  Etapa 3b — curva 1D y(x)
  │  Etapa 4  — escala física → reamostragem 5.000 Hz → PCM 16 bits
  │  Etapa 5  — gravação .wav
  │  (tudo em ExtratorSinalAudio.processar)
  ▼
3 × SinalReconstruido ──▶ normal.wav, still.wav, vsd.wav
  │
  │  AnalisadorAudio.gerar_relatorio_artefatos
  ▼
imagens intermediárias + figuras comparativas (formas de onda, FFT, STFT) + métricas JSON
```

### Mapa dos arquivos

| # | Arquivo | Linhas | Classe(s) e tipos | Papel |
|---|---|---:|---|---|
| 1 | `src/__init__.py` | 33 | — | API pública do pacote. |
| 2 | `src/correlacao.py` | 203 | `Correlacao2D` | Correlação/convolução 2D do zero (núcleo do Req. 1). |
| 3 | `src/kernels.py` | 117 | `Kernels` | Fábrica de máscaras. |
| 4 | `src/imagem.py` | 105 | `ManipuladorImagem` | Leitura, cinza e gravação de imagens. |
| 5 | `src/filtros.py` | 56 | `FiltroEspacial` | Fachada: "aplique o filtro X nesta imagem". |
| 6 | `src/segmentacao.py` | 451 | `RoiGrafico`, `GeometriaPlot`, `SegmentadorGraficos` | Etapas 1 e 2 do Req. 2. |
| 7 | `src/extracao_audio.py` | 379 | `SinalReconstruido`, `ExtratorSinalAudio` | Etapas 3, 4 e 5 do Req. 2. |
| 8 | `src/analise_espectral.py` | 607 | `MetricasSinal`, `AnalisadorAudio` | Figuras, métricas e análise espectral. |
| 9 | `reconstruir_audio.py` | 120 | `PipelineRequisito2` | Executa o Req. 2 de ponta a ponta. |
| 10 | `testar_requisito1.py` | 244 | `ValidadorRequisito1` | Testes e figuras do Req. 1. |
| 11 | `testar_requisito2.py` | 340 | `ValidadorRequisito2` | Testes de aceitação do Req. 2. |

### Dependências externas

| Biblioteca | Onde é usada | Para quê |
|---|---|---|
| `numpy` | todos os módulos | Matrizes, aritmética vetorizada, FFT 1D. |
| `Pillow` (`PIL`) | `imagem.py` | Abrir e gravar arquivos de imagem. |
| `scipy.ndimage` | `segmentacao.py`, `extracao_audio.py` | Dilatação binária, rotulação de componentes conexos, transformada de distância. **Nunca** para filtrar a imagem (isso é feito pelo Req. 1). |
| `scipy.interpolate` | `extracao_audio.py` | Interpolador PCHIP na reamostragem para 5 kHz. |
| `scipy.signal` | `analise_espectral.py` | Espectrograma STFT (só análise, depois do áudio pronto). |
| `matplotlib` | `analise_espectral.py`, `testar_requisito1.py` | Geração de figuras. |
| `wave`, `json`, `dataclasses`, `typing`, `contextlib` (biblioteca padrão) | vários | WAV, JSON, estruturas de dados, tipos e gerenciador de contexto. |

`testar_requisito1.py` também importa `scipy.ndimage.correlate` e `convolve`, mas **somente como gabarito** para comparar com a implementação própria.

---

# Parte I — Pacote `src/`

O diretório `src/` é um **pacote Python**: por ter um `__init__.py`, ele pode ser importado com `import src` ou `from src import ...`. Os módulos internos usam **importações relativas** (`from .correlacao import Correlacao2D`), em que o ponto significa "deste mesmo pacote".

---

## 1. `src/__init__.py`

Executado automaticamente no primeiro `import src`. Não define funções: documenta o pacote e reúne as classes principais.

```python
"""Pacote do trabalho de PDI: reconstrução de sinais de áudio a partir de imagens.

Requisito 1 (correlação 2D do zero):
    kernels.py    -> Kernels           (fábrica de máscaras)
    correlacao.py -> Correlacao2D      (correlação/convolução com zero padding manual)
    imagem.py     -> ManipuladorImagem (E/S de imagens e conversões)
    filtros.py    -> FiltroEspacial    (média, Gaussiano, Sobel, Laplaciano)

Requisito 2 (pipeline de reconstrução de áudio):
    segmentacao.py       -> SegmentadorGraficos, RoiGrafico         (Etapas 1–2)
    extracao_audio.py    -> ExtratorSinalAudio, SinalReconstruido   (Etapas 3–5)
    analise_espectral.py -> AnalisadorAudio                         (figuras e métricas)
"""

from .analise_espectral import AnalisadorAudio
from .correlacao import Correlacao2D
from .extracao_audio import ExtratorSinalAudio, SinalReconstruido
from .filtros import FiltroEspacial
from .imagem import ManipuladorImagem
from .kernels import Kernels
from .segmentacao import RoiGrafico, SegmentadorGraficos

__all__ = [
    "Correlacao2D",
    "Kernels",
    "ManipuladorImagem",
    "FiltroEspacial",
    "RoiGrafico",
    "SegmentadorGraficos",
    "SinalReconstruido",
    "ExtratorSinalAudio",
    "AnalisadorAudio",
]
```

- **L1–L13** — **Docstring do módulo** (nova na refatoração). Funciona como um índice: para cada requisito, lista o arquivo, a classe principal e o papel. Aparece em `help(src)`.
- **L15** — Importa `AnalisadorAudio`. Como `analise_espectral` importa `extracao_audio`, que importa `filtros` e `segmentacao`, que importam `correlacao`, `kernels` e `imagem`, essa linha já carrega praticamente o pacote inteiro.
- **L16** — Importa `Correlacao2D` (Requisito 1).
- **L17** — Importa `ExtratorSinalAudio` e a estrutura `SinalReconstruido`.
- **L18** — Importa a fachada `FiltroEspacial`.
- **L19** — Importa `ManipuladorImagem`.
- **L20** — Importa `Kernels`.
- **L21** — Importa `RoiGrafico` e `SegmentadorGraficos`.
- **L23–L33** — `__all__`: lista dos nomes exportados por `from src import *`, que também documenta a API pública (as 9 classes acima). Tipos auxiliares como `GeometriaPlot` e `MetricasSinal` **não** estão aqui; quem precisa deles importa direto do submódulo (como `reconstruir_audio.py` faz com `from src.analise_espectral import MetricasSinal`).

---

## 2. `src/correlacao.py` — o coração do Requisito 1

Implementa **correlação** e **convolução** 2D **não normalizadas**, **no domínio do espaço** e **com zero padding manual**.

### Fundamento matemático

Para uma imagem $f$ e um kernel $h$ de tamanho $k_h \times k_w$ com âncora em $(a, b)$:

$$
g(i, j) = \sum_{u=0}^{k_h-1} \sum_{v=0}^{k_w-1} h(u, v)\, f(i + u - a,\; j + v - b)
$$

Fora da imagem, $f$ vale **zero** (*zero padding*). A **convolução** é a mesma operação com o kernel girado 180°: $f * h = f \star \operatorname{rot}_{180°}(h)$. "Não normalizada" significa que a soma ponderada **não** é dividida por nada depois.

### Cabeçalho do módulo — L1–L19

```python
"""Requisito 1: correlação e convolução 2D implementadas do zero.

Restrição do trabalho: nada de ``scipy.signal.correlate2d``, ``cv2.filter2D``
nem ``np.pad``. O preenchimento com zeros (zero padding) e a varredura do
kernel são feitos manualmente.

Definição usada (correlação não normalizada, âncora no centro do kernel)::

    g(i, j) = soma_u soma_v  h(u, v) * f_pad(i + u, j + v)

onde ``f_pad`` é a imagem com uma moldura de zeros. A convolução é a mesma
operação com o kernel rotacionado em 180°.
"""

import numpy as np


class Correlacao2D:
    """Correlação e convolução 2D não normalizadas no domínio do espaço (do zero)."""
```

- **L1–L13** — Docstring do módulo: a restrição do trabalho (sem funções prontas nem `np.pad`) e a fórmula implementada. `f_pad` é a imagem já com moldura, por isso o índice fica `i + u` (sem o `− a`): o deslocamento da âncora está embutido na moldura.
- **L15** — Importa o NumPy, usado só para criar matrizes e fazer aritmética.
- **L18** — Declara a classe `Correlacao2D`. Não tem estado: todos os métodos são estáticos ou de classe, e ela é usada direto (`Correlacao2D.correlacionar(...)`).
- **L19** — Docstring da classe.

### 2.1 `_preparar(imagem, kernel)` — L21–L49

```python
    # ------------------------------------------------------------------
    # Preparação das entradas
    # ------------------------------------------------------------------
    @staticmethod
    def _preparar(imagem: np.ndarray, kernel: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Converte imagem e kernel para float64 e valida as formas.

        Imagens RGBA perdem o canal alfa: transparência não é intensidade e
        não deve ser filtrada.

        Returns:
            Tupla ``(imagem_float64, kernel_float64)``.

        Raises:
            ValueError: Kernel não 2D/vazio, imagem fora de 2D/3D ou imagem 3D sem canais.
        """
        img = np.asarray(imagem, dtype=np.float64)
        h = np.asarray(kernel, dtype=np.float64)

        if h.ndim != 2 or h.size == 0:
            raise ValueError("kernel deve ser uma matriz 2D não vazia.")
        if img.ndim == 3 and img.shape[2] == 4:
            img = img[:, :, :3]
        if img.ndim not in (2, 3):
            raise ValueError("imagem deve ser 2D (cinza) ou 3D (H, W, C).")
        if img.ndim == 3 and img.shape[2] == 0:
            raise ValueError("imagem 3D deve possuir ao menos 1 canal.")

        return img, h
```

- **L21–L23** — Comentário de seção ("Preparação das entradas").
- **L24** — `@staticmethod`: não usa `self` nem `cls`.
- **L25** — Assinatura com *type hints*: recebe duas matrizes e devolve uma tupla de duas matrizes. O prefixo `_` indica uso interno.
- **L26–L36** — Docstring: o que faz, por que o alfa é descartado ("transparência não é intensidade"), o retorno e as exceções.
- **L37** — Converte a imagem para `float64`. É **essencial**: em `uint8`, `-1 × 200` daria lixo por *overflow*, e os filtros derivativos precisam de negativos. Se a entrada já for `float64`, `asarray` não copia.
- **L38** — Faz o mesmo com o kernel, que passa a se chamar `h` (notação clássica de PDI).
- **L40** — O kernel precisa ser 2D (`h.ndim != 2` rejeita vetores e tensores) e não vazio (`h.size == 0`).
- **L41** — Caso contrário, `ValueError`.
- **L42** — Detecta **RGBA** (3 dimensões e 4 canais).
- **L43** — Descarta o alfa: `img[:, :, :3]` mantém só R, G e B.
- **L44–L45** — Depois do possível corte, a imagem tem de ser 2D ou 3D.
- **L46–L47** — Rejeita imagem 3D **sem canais**, `(H, W, 0)`.
- **L49** — Devolve `(img, h)` validados e em `float64`.

### 2.2 `zero_padding(imagem_2d, kh, kw, pad_top=None, pad_left=None)` — L51–L81

```python
    @staticmethod
    def zero_padding(
        imagem_2d: np.ndarray,
        kh: int,
        kw: int,
        pad_top: int | None = None,
        pad_left: int | None = None,
    ) -> np.ndarray:
        """Cria uma moldura de zeros em volta da imagem, sem usar ``np.pad``.

        A matriz resultante tem ``(H + kh - 1, W + kw - 1)``: é o tamanho
        mínimo para o kernel visitar todos os pixels da imagem original e a
        saída manter o mesmo tamanho da entrada.

        Args:
            imagem_2d: Canal único ``(H, W)``.
            kh, kw: Altura e largura do kernel.
            pad_top, pad_left: Quantos zeros ficam acima / à esquerda. O padrão
                ``(kh // 2, kw // 2)`` coloca a âncora no centro do kernel; para
                kernels pares a âncora fica no centro "inferior-direito".

        Returns:
            Matriz float64 com a imagem copiada para dentro da moldura.
        """
        altura, largura = imagem_2d.shape
        pad_top = kh // 2 if pad_top is None else pad_top
        pad_left = kw // 2 if pad_left is None else pad_left

        padded = np.zeros((altura + kh - 1, largura + kw - 1), dtype=np.float64)
        padded[pad_top : pad_top + altura, pad_left : pad_left + largura] = imagem_2d
        return padded
```

- **L51** — Estático e **público** (sem `_`).
- **L52–L58** — Assinatura em várias linhas (uma por parâmetro): canal 2D, dimensões do kernel (`kh`, `kw`) e, opcionalmente, quantos zeros pôr acima (`pad_top`) e à esquerda (`pad_left`). `int | None = None` significa "inteiro ou nada; padrão nada".
- **L59–L74** — Docstring: explica por que o tamanho é `(H + kh − 1, W + kw − 1)` e onde fica a âncora (em kernels pares, no centro "inferior-direito").
- **L75** — Dimensões do canal.
- **L76** — Se `pad_top` não vier, usa `kh // 2` (divisão inteira): 3×3 → 1; 5×5 → 2; 4×4 → 2. É a mesma convenção de `scipy.ndimage.correlate`.
- **L77** — Mesma lógica para a esquerda.
- **L79** — Aloca a matriz acolchoada já zerada, `(altura + kh − 1) × (largura + kw − 1)`. Exemplos para uma imagem 37×53:

  | Kernel | `pad_top` | linhas abaixo | `padded.shape` |
  |---|---:|---:|---|
  | 3×3 | 1 | 1 | 39×55 |
  | 4×4 | 2 | 1 | 40×56 |
  | 41×55 (maior que a imagem) | 20 | 20 | 77×107 |

- **L80** — Copia a imagem para dentro da moldura a partir de `(pad_top, pad_left)`. O resto continua zero. **Esta linha é o zero padding.**
- **L81** — Devolve a matriz acolchoada.

### 2.3 `_correlacionar_canal_didatica(...)` — L83–L112

```python
    # ------------------------------------------------------------------
    # Duas implementações equivalentes da correlação em um canal
    # ------------------------------------------------------------------
    @classmethod
    def _correlacionar_canal_didatica(
        cls,
        canal: np.ndarray,
        kernel: np.ndarray,
        pad_top: int | None = None,
        pad_left: int | None = None,
    ) -> np.ndarray:
        """Versão didática: 4 laços explícitos, traduzindo a fórmula ao pé da letra.

        Para cada pixel de saída ``(i, j)`` soma o produto de cada peso
        ``h(u, v)`` pelo pixel correspondente da imagem com padding. É lenta
        (O(H·W·kh·kw) em Python puro) e existe para mostrar a definição.
        """
        altura, largura = canal.shape
        kh, kw = kernel.shape
        padded = cls.zero_padding(canal, kh, kw, pad_top=pad_top, pad_left=pad_left)
        saida = np.zeros((altura, largura), dtype=np.float64)

        for i in range(altura):
            for j in range(largura):
                soma = 0.0
                for u in range(kh):
                    for v in range(kw):
                        soma += kernel[u, v] * padded[i + u, j + v]
                saida[i, j] = soma
        return saida
```

- **L83–L85** — Comentário de seção: as duas próximas funções dão o mesmo resultado.
- **L86** — `@classmethod`: recebe `cls` para chamar `cls.zero_padding`.
- **L87–L93** — Assinatura: um **canal 2D**, o kernel e a âncora opcional.
- **L94–L99** — Docstring: tradução literal da fórmula, com custo O(H·W·kh·kw).
- **L100** — Dimensões do canal.
- **L101** — Dimensões do kernel.
- **L102** — Gera a moldura de zeros.
- **L103** — Saída zerada, do **mesmo tamanho da imagem original**.
- **L105** — Laço sobre as linhas `i` da saída.
- **L106** — Laço sobre as colunas `j`.
- **L107** — Zera o acumulador do pixel `(i, j)`.
- **L108** — Percorre as linhas `u` do kernel.
- **L109** — Percorre as colunas `v` do kernel.
- **L110** — Acumula `h[u, v] · padded[i + u, j + v]`. Como `padded` está deslocada por `(pad_top, pad_left)`, `i + u` em `padded` equivale a `i + u − pad_top` na imagem original, exatamente a fórmula. Fora da imagem, `padded` vale zero.
- **L111** — Grava a soma no pixel `(i, j)`.
- **L112** — Devolve a matriz filtrada.

### 2.4 `_correlacionar_canal_rapida(...)` — L114–L136

```python
    @classmethod
    def _correlacionar_canal_rapida(
        cls,
        canal: np.ndarray,
        kernel: np.ndarray,
        pad_top: int | None = None,
        pad_left: int | None = None,
    ) -> np.ndarray:
        """Versão rápida: mesmo resultado, com os laços invertidos.

        Em vez de percorrer cada pixel, percorre cada peso ``h(u, v)`` (só
        ``kh·kw`` iterações) e soma, de uma vez, a imagem inteira deslocada de
        ``(u, v)`` multiplicada por esse peso. O NumPy faz a parte pesada.
        """
        altura, largura = canal.shape
        kh, kw = kernel.shape
        padded = cls.zero_padding(canal, kh, kw, pad_top=pad_top, pad_left=pad_left)
        saida = np.zeros((altura, largura), dtype=np.float64)

        for u in range(kh):
            for v in range(kw):
                saida += kernel[u, v] * padded[u : u + altura, v : v + largura]
        return saida
```

- **L114–L121** — Mesma assinatura da versão didática.
- **L122–L127** — Docstring: inverte a ordem dos laços e deixa o NumPy fazer a parte pesada.
- **L128–L131** — Idênticas às L100–L103: dimensões, moldura e saída zerada.
- **L133** — Laço sobre as linhas `u` do kernel.
- **L134** — Laço sobre as colunas `v` do kernel.
- **L135** — `padded[u : u + altura, v : v + largura]` é uma **janela** do tamanho da imagem, deslocada `u` linhas e `v` colunas. O elemento `[i, j]` dessa janela é `padded[i + u, j + v]`, o mesmo termo da L110. Multiplicar a janela inteira por `kernel[u, v]` e somar em `saida` faz o termo `(u, v)` para **todos** os pixels de uma vez. A soma final é idêntica à da versão didática; só muda a ordem das parcelas.
- **L136** — Devolve a saída.

**Por que é mais rápida:** os laços em Python caem de `H·W·kh·kw` para `kh·kw` iterações (9 num kernel 3×3), e cada iteração é uma operação vetorizada em C. Medido no teste (recorte 128×128, Gaussiano 5×5): cerca de **210×** mais rápida, com erro zero. Continua sendo correlação no domínio do espaço implementada do zero.

### 2.5 `_executar(cls, img, h, didatica=False, pad_top=None, pad_left=None)` — L138–L163

```python
    @classmethod
    def _executar(
        cls,
        img: np.ndarray,
        h: np.ndarray,
        didatica: bool = False,
        pad_top: int | None = None,
        pad_left: int | None = None,
    ) -> np.ndarray:
        """Aplica a correlação em imagem cinza ``(H, W)`` ou colorida ``(H, W, C)``.

        Imagens coloridas são filtradas canal a canal, de forma independente.
        """
        correlacionar_canal = (
            cls._correlacionar_canal_didatica if didatica else cls._correlacionar_canal_rapida
        )

        if img.ndim == 2:
            return correlacionar_canal(img, h, pad_top=pad_top, pad_left=pad_left)

        num_canais = img.shape[2]
        canais_filtrados = [
            correlacionar_canal(img[:, :, c], h, pad_top=pad_top, pad_left=pad_left)
            for c in range(num_canais)
        ]
        return np.stack(canais_filtrados, axis=2)
```

Despachante: escolhe a implementação e trata imagens cinza e coloridas.

- **L138–L146** — Recebe imagem e kernel já preparados, a flag `didatica` e a âncora opcional (usada pela convolução).
- **L147–L150** — Docstring.
- **L151–L153** — **Expressão condicional** (`A if cond else B`): guarda em `correlacionar_canal` a **função** escolhida, sem chamá-la (em Python, funções são objetos). Na versão anterior isso era um `if/else` de 4 linhas.
- **L155–L156** — Imagem 2D: chama direto e devolve.
- **L158** — Número de canais (3 em RGB; 1 em `(H, W, 1)`).
- **L159–L162** — *List comprehension*: para cada canal `c`, extrai `img[:, :, c]` e o filtra com o mesmo kernel e a mesma âncora. Substitui o laço `for` com `append` da versão anterior.
- **L163** — `np.stack(..., axis=2)` empilha os canais filtrados ao longo de um novo terceiro eixo e reconstrói `(H, W, C)`.

### 2.6 `correlacionar(cls, imagem, kernel, didatica=False)` — L165–L183

```python
    # ------------------------------------------------------------------
    # API pública
    # ------------------------------------------------------------------
    @classmethod
    def correlacionar(cls, imagem: np.ndarray, kernel: np.ndarray, didatica: bool = False) -> np.ndarray:
        """Correlação 2D não normalizada com zero padding.

        Args:
            imagem: Matriz 2D (cinza), 3D RGB ou RGBA (o alfa é descartado).
            kernel: Matriz 2D não vazia, de qualquer tamanho (inclusive par ou
                maior que a imagem).
            didatica: Se True, usa a versão com 4 laços explícitos (lenta).

        Returns:
            Matriz float64 com a mesma altura/largura da imagem (sem recorte de
            faixa: valores negativos ou acima de 255 são preservados).
        """
        img, h = cls._preparar(imagem, kernel)
        return cls._executar(img, h, didatica=didatica)
```

**Interface pública principal do Requisito 1.**

- **L165–L167** — Comentário de seção ("API pública").
- **L168–L169** — Método de classe público.
- **L170–L181** — Docstring: tipos aceitos, que o kernel pode ser par ou maior que a imagem, e que a saída preserva valores fora de `[0, 255]`.
- **L182** — Valida e converte.
- **L183** — Executa com a âncora padrão (`pad_top`/`pad_left` ficam `None`).

Quem chama: `FiltroEspacial.aplicar` (e, por meio dela, todo o Requisito 2), `testar_requisito1.py` e o contador de chamadas de `testar_requisito2.py`.

### 2.7 `convolucionar(cls, imagem, kernel, didatica=False)` — L185–L203

```python
    @classmethod
    def convolucionar(cls, imagem: np.ndarray, kernel: np.ndarray, didatica: bool = False) -> np.ndarray:
        """Convolução 2D = correlação com o kernel rotacionado em 180°.

        Ao girar um kernel de tamanho par, o centro "inferior-direito" vira
        "superior-esquerdo". Por isso o padding passa a ser ``(k - 1) // 2``
        em vez de ``k // 2``, mantendo a mesma convenção de âncora do
        ``scipy.ndimage.convolve`` (usado só na validação).
        """
        img, h = cls._preparar(imagem, kernel)
        kh, kw = h.shape
        kernel_rotacionado_180 = h[::-1, ::-1]
        return cls._executar(
            img,
            kernel_rotacionado_180,
            didatica=didatica,
            pad_top=(kh - 1) // 2,
            pad_left=(kw - 1) // 2,
        )
```

- **L185–L186** — Mesma assinatura de `correlacionar`.
- **L187–L193** — Docstring: explica o ajuste de âncora para kernels pares.
- **L194** — Prepara as entradas.
- **L195** — Dimensões do kernel.
- **L196** — **Nova variável nomeada** na refatoração: `h[::-1, ::-1]` inverte linhas e colunas, ou seja, gira o kernel 180°. É a identidade $f * h = f \star \operatorname{rot}_{180°}(h)$.
- **L197–L203** — Chama o despachante com o kernel girado e âncora `(k − 1) // 2`. Em kernel **ímpar** isso é igual a `k // 2` (3 → 1); em kernel **par** é diferente (4 → 1 em vez de 2), o que deixa o resultado idêntico ao de `scipy.ndimage.convolve`.

---

## 3. `src/kernels.py` — fábrica de máscaras

### Cabeçalho — L1–L11

```python
"""Fábrica de kernels (máscaras) 2D usados nos Requisitos 1 e 2.

Todos os kernels são devolvidos como ``np.ndarray`` float64, prontos para serem
passados a :class:`~src.correlacao.Correlacao2D`.
"""

import numpy as np


class Kernels:
    """Fábrica de máscaras (kernels) 2D para testes do Requisito 1 e pipeline do Requisito 2."""
```

- **L1–L5** — Docstring do módulo. `:class:` é uma marcação do Sphinx (gerador de documentação) que cria um link para a classe.
- **L7** — NumPy.
- **L10–L11** — Classe sem estado e sua docstring.

### 3.1 `_eh_inteiro(valor)` — L13–L23

```python
    # ------------------------------------------------------------------
    # Validação
    # ------------------------------------------------------------------
    @staticmethod
    def _eh_inteiro(valor: object) -> bool:
        """Retorna True se ``valor`` for inteiro (Python ou NumPy).

        ``bool`` é subclasse de ``int`` em Python, então é excluído
        explicitamente para que ``Kernels.media(True)`` não seja aceito.
        """
        return isinstance(valor, (int, np.integer)) and not isinstance(valor, bool)
```

- **L13–L15** — Comentário de seção ("Validação").
- **L16–L17** — Método estático; `valor: object` aceita qualquer coisa e `-> bool` indica o retorno.
- **L18–L22** — Docstring: explica por que `bool` é excluído.
- **L23** — `True` se for `int` do Python **ou** inteiro do NumPy (`np.int64`...) **e não** for `bool`. Floats como `3.0` ou `2.1` também são rejeitados.

### 3.2 `_validar_impar_positivo(cls, tamanho, nome)` — L25–L33 *(novo)*

```python
    @classmethod
    def _validar_impar_positivo(cls, tamanho: int, nome: str) -> None:
        """Lança ``ValueError`` se ``tamanho`` não for um inteiro ímpar positivo.

        Kernels quadrados centrados precisam de lado ímpar para que exista um
        pixel central bem definido (a âncora).
        """
        if not cls._eh_inteiro(tamanho) or tamanho < 1 or tamanho % 2 == 0:
            raise ValueError(f"tamanho {nome} deve ser inteiro ímpar positivo.")
```

**Novo na refatoração.** Antes, `identidade` e `gaussiano` repetiam o mesmo `if`; agora os dois chamam esta função.

- **L25–L26** — Método de classe (chama `cls._eh_inteiro`). `nome` entra só na mensagem de erro. `-> None` indica que não devolve nada: ou passa em silêncio, ou lança exceção.
- **L27–L31** — Docstring: o lado precisa ser ímpar para que exista um pixel central.
- **L32** — Rejeita não inteiros, valores < 1 e pares (`tamanho % 2 == 0`).
- **L33** — Lança `ValueError` com mensagem personalizada, ex.: `"tamanho do gaussiano deve ser inteiro ímpar positivo."`.

### 3.3 `identidade(cls, tamanho=3)` — L35–L51

```python
    # ------------------------------------------------------------------
    # Kernels passa-baixa / identidade (soma dos pesos = 1)
    # ------------------------------------------------------------------
    @classmethod
    def identidade(cls, tamanho: int = 3) -> np.ndarray:
        """Kernel que devolve a própria imagem: 1 no centro e 0 no resto.

        Args:
            tamanho: Lado do kernel quadrado (inteiro ímpar positivo).

        Raises:
            ValueError: Se ``tamanho`` não for inteiro ímpar positivo.
        """
        cls._validar_impar_positivo(tamanho, "da identidade")
        h = np.zeros((tamanho, tamanho), dtype=np.float64)
        h[tamanho // 2, tamanho // 2] = 1.0
        return h
```

- **L35–L37** — Comentário de seção: kernels cuja soma dos pesos é 1.
- **L38–L39** — Método de classe; tamanho padrão 3.
- **L40–L47** — Docstring.
- **L48** — Valida com o auxiliar novo.
- **L49** — Matriz `tamanho × tamanho` de zeros.
- **L50** — `1.0` no centro.
- **L51** — Devolve. Para tamanho 3: `[[0,0,0],[0,1,0],[0,0,0]]`.

**Uso:** prova que a correlação não desloca a imagem (`correlacionar(img, identidade(3)) == img`).

### 3.4 `media(cls, altura=3, largura=None)` — L53–L70

```python
    @classmethod
    def media(cls, altura: int = 3, largura: int | None = None) -> np.ndarray:
        """Kernel de média (box filter) ``altura x largura``.

        Aceita dimensões pares e retangulares (ex.: 1x5), pois a correlação
        trata a âncora de kernels pares.

        Args:
            altura: Número de linhas do kernel.
            largura: Número de colunas; se ``None``, usa ``altura`` (kernel quadrado).

        Raises:
            ValueError: Se alguma dimensão não for inteiro positivo.
        """
        largura = altura if largura is None else largura
        if not cls._eh_inteiro(altura) or not cls._eh_inteiro(largura) or altura < 1 or largura < 1:
            raise ValueError("dimensões do kernel devem ser inteiros positivos.")
        return np.full((altura, largura), 1.0 / (altura * largura), dtype=np.float64)
```

- **L53–L54** — Altura padrão 3; sem `largura`, o kernel é quadrado.
- **L55–L66** — Docstring: aqui **pares e retangulares são aceitos**.
- **L67** — `largura = altura` quando `largura is None`.
- **L68–L69** — Valida as duas dimensões (inteiras e ≥ 1). Não usa `_validar_impar_positivo`, porque pares são permitidos.
- **L70** — `np.full` cria a matriz com todos os elementos iguais a `1/(altura·largura)`. A soma dá 1, então o brilho médio se preserva (3×3: todos valem `1/9`).

### 3.5 `gaussiano(cls, tamanho=3, sigma=1.0)` — L72–L99

```python
    @classmethod
    def gaussiano(cls, tamanho: int = 3, sigma: float = 1.0) -> np.ndarray:
        """Kernel Gaussiano 2D normalizado (soma dos pesos = 1).

        Args:
            tamanho: Lado do kernel quadrado (inteiro ímpar positivo).
            sigma: Desvio padrão em pixels (finito e > 0).

        Raises:
            ValueError: Se ``tamanho`` ou ``sigma`` forem inválidos.
        """
        cls._validar_impar_positivo(tamanho, "do gaussiano")
        sigma_f = float(sigma)
        if not np.isfinite(sigma_f) or sigma_f <= 0.0:
            raise ValueError("sigma deve ser finito e positivo.")

        denom = 2.0 * (sigma_f**2)
        # Um sigma minúsculo (ex.: 1e-200) é válido, mas sigma**2 sofre underflow
        # para 0.0 e a exponencial viraria 0/0 = NaN. No limite sigma -> 0 a
        # Gaussiana tende ao impulso, então devolvemos a identidade.
        if denom == 0.0:
            return cls.identidade(tamanho)

        raio = tamanho // 2
        eixo = np.arange(-raio, raio + 1, dtype=np.float64)
        xx, yy = np.meshgrid(eixo, eixo)
        h = np.exp(-(xx**2 + yy**2) / denom)
        return h / np.sum(h)
```

$$
h(x, y) = \frac{e^{-(x^2 + y^2)/(2\sigma^2)}}{\sum_{x,y} e^{-(x^2 + y^2)/(2\sigma^2)}}
$$

- **L72–L73** — Tamanho padrão 3; desvio padrão `sigma` padrão 1,0.
- **L74–L81** — Docstring.
- **L82** — Valida o tamanho com o auxiliar novo.
- **L83** — Converte `sigma` para `float`.
- **L84–L85** — Rejeita `NaN`, `±inf` e valores ≤ 0.
- **L87** — Denominador do expoente, `2σ²`.
- **L88–L90** — Comentário explicando o caso numérico extremo a seguir.
- **L91–L92** — Para σ minúsculo (ex.: `1e-200`), `σ²` dá `1e-400`, abaixo do menor `float64`, e vira **0** (*underflow*). Dividir por zero geraria `NaN`; então devolve a identidade, que é o limite matemático (com σ → 0, todo o peso vai para o centro).
- **L94** — Raio (3 → 1; 5 → 2).
- **L95** — Coordenadas centradas: raio 1 → `[-1, 0, 1]`.
- **L96** — `np.meshgrid` cria as matrizes 2D `xx` (coordenada x de cada posição) e `yy` (coordenada y).
- **L97** — Avalia a exponencial em cada posição (a constante $1/2\pi\sigma^2$ é dispensada, porque some na normalização).
- **L98** — Divide pela soma: os pesos somam exatamente 1.

**Uso:** no Requisito 2, é o filtro principal da Etapa 3 (3×3, σ = 0,8).

### 3.6 `sobel_x()`, `sobel_y()` e `laplaciano()` — L101–L117

```python
    # ------------------------------------------------------------------
    # Kernels derivativos (soma dos pesos = 0)
    # ------------------------------------------------------------------
    @staticmethod
    def sobel_x() -> np.ndarray:
        """Sobel horizontal: responde a bordas verticais (variação ao longo de x)."""
        return np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], dtype=np.float64)

    @staticmethod
    def sobel_y() -> np.ndarray:
        """Sobel vertical: responde a bordas horizontais (variação ao longo de y)."""
        return np.array([[-1, -2, -1], [0, 0, 0], [1, 2, 1]], dtype=np.float64)

    @staticmethod
    def laplaciano() -> np.ndarray:
        """Laplaciano de 4 vizinhos: aproximação discreta da segunda derivada."""
        return np.array([[0, 1, 0], [1, -4, 1], [0, 1, 0]], dtype=np.float64)
```

- **L101–L103** — Comentário de seção: kernels derivativos têm soma 0 (região constante → resposta 0).
- **L104–L107** — **Sobel horizontal** $G_x$: "direita − esquerda", com peso 2 na linha central. Realça **bordas verticais**.

  $$G_x = \begin{bmatrix} -1 & 0 & 1 \\ -2 & 0 & 2 \\ -1 & 0 & 1 \end{bmatrix}$$

- **L109–L112** — **Sobel vertical** $G_y$: "baixo − cima" (transposta de $G_x$). Realça **bordas horizontais**.

  $$G_y = \begin{bmatrix} -1 & -2 & -1 \\ 0 & 0 & 0 \\ 1 & 2 & 1 \end{bmatrix}$$

- **L114–L117** — **Laplaciano** de 4 vizinhos, aproximação de $\nabla^2 f = \partial^2 f/\partial x^2 + \partial^2 f/\partial y^2$. Isotrópico.

  $$L = \begin{bmatrix} 0 & 1 & 0 \\ 1 & -4 & 1 \\ 0 & 1 & 0 \end{bmatrix}$$

---

## 4. `src/imagem.py` — entrada e saída de imagens

### Cabeçalho e constantes — L1–L20

```python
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
```

- **L1–L5** — Docstring do módulo: este arquivo é a ponte entre `uint8` (disco) e `float64` (cálculo).
- **L7** — `Path` (`pathlib`): caminhos independentes do sistema operacional.
- **L9** — NumPy.
- **L10** — `Image` do Pillow.
- **L12** — Comentário: origem dos pesos.
- **L13** — **Constantes novas.** Desempacotamento de tupla: atribui os três pesos de luminância de uma vez.
- **L15** — Comentário.
- **L16** — **Constante nova** `EPS_MAXIMO_NULO = 1e-12`: abaixo desse máximo, a matriz é tratada como nula (antes era o literal `1e-12` dentro de `para_uint8`).
- **L19–L20** — Classe sem estado e docstring.

### 4.1 `carregar(caminho, modo="RGB")` — L22–L40

```python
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
```

- **L22–L23** — Estático; aceita `str` ou `Path`.
- **L24–L33** — Docstring: modos aceitos, formato de retorno e que a matriz é uma cópia gravável.
- **L34** — Abre o arquivo num `with`, que o fecha ao sair do bloco, mesmo se houver erro.
- **L35** — `im.convert(modo)` padroniza a entrada: paleta indexada (`"P"`), TIFF 16 bits, imagem com alfa etc. viram exatamente `"RGB"`, `"L"` ou `"RGBA"`.
- **L36** — `tobytes()` devolve os pixels como bytes crus; `np.frombuffer` os interpreta como vetor `uint8`, sem cópia.
- **L37** — `size` do Pillow é `(largura, altura)`, ordem inversa à do NumPy (o comentário novo avisa).
- **L38–L39** — Modo cinza: transforma o vetor em `(altura, largura)`. O `.copy()` é necessário porque o array de `frombuffer` é **somente leitura**.
- **L40** — Demais modos: `(altura, largura, n_canais)`, com `n_canais = len(im_conv.getbands())` (3 em RGB, 4 em RGBA).

### 4.2 `para_cinza(imagem)` — L42–L59

```python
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
```

- **L42–L51** — Assinatura e docstring.
- **L52** — Converte para `float64`.
- **L53–L54** — Já é cinza: devolve.
- **L55–L56** — `(H, W, 1)`: remove o eixo unitário.
- **L57–L58** — Três ou mais canais: $L = 0{,}299R + 0{,}587G + 0{,}114B$, agora escrito com as constantes `PESO_R/G/B`. O alfa, se houver, é ignorado.
- **L59** — Qualquer outro formato (ex.: 2 canais) é erro.

### 4.3 `para_uint8(matriz, modo="clip")` — L61–L87

```python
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
```

- **L61–L74** — Assinatura e docstring com os dois modos e quando usar cada um.
- **L75** — Converte para `float64`.
- **L77–L78** — **`"clip"`**: arredonda, satura em `[0, 255]` e converte. Sem o `clip`, `256` viraria `0` e `-1` viraria `255`.
- **L80** — **`"abs_norm"`**, para filtros derivativos.
- **L81** — Valor absoluto: bordas "claro→escuro" (negativas) e "escuro→claro" (positivas) ficam igualmente visíveis.
- **L82** — Maior valor absoluto (0 se a matriz for vazia).
- **L83–L84** — Abaixo de `EPS_MAXIMO_NULO` (sem bordas): tudo preto, sem divisão por zero.
- **L85** — Normalização linear: o maior `|x|` vira 255.
- **L87** — Modo desconhecido gera erro.

### 4.4 `salvar(cls, matriz, caminho, modo="clip")` — L89–L105

```python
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
```

- **L89–L90** — Método de classe (chama `cls.para_uint8`); devolve `Path`.
- **L91–L97** — Docstring.
- **L98** — Converte o caminho para `Path`.
- **L99** — Cria as pastas que faltarem (`parents=True`), sem erro se já existirem (`exist_ok=True`).
- **L100** — Converte para `uint8` no modo escolhido.
- **L101** — Comentário novo: o motivo da próxima linha.
- **L102–L103** — Remove o eixo unitário de `(H, W, 1)`.
- **L104** — `Image.fromarray` cria a imagem (2D → `"L"`, `(H,W,3)` → `"RGB"`); `.save` escolhe o formato pela extensão.
- **L105** — Devolve o caminho.

---

## 5. `src/filtros.py` — fachada de filtros espaciais

Padrão de projeto **Fachada** (*Facade*): esconde `Kernels` + `Correlacao2D` + `ManipuladorImagem` atrás de métodos simples como `filtro.sobel(img)`.

### Cabeçalho — L1–L16

```python
"""Filtros espaciais de alto nível (média, Gaussiano, Sobel, Laplaciano).

Fachada fina sobre :class:`~src.correlacao.Correlacao2D`: cada método só
escolhe o kernel certo. É a interface que o Requisito 2 usa para reaproveitar
o Requisito 1.
"""

import numpy as np

from .correlacao import Correlacao2D
from .imagem import ManipuladorImagem
from .kernels import Kernels


class FiltroEspacial:
    """Filtros espaciais de alto nível apoiados em Correlacao2D (prontos para o Requisito 2)."""
```

- **L1–L6** — Docstring do módulo: "fachada fina", cada método só escolhe o kernel.
- **L8** — NumPy (usado em `np.hypot`).
- **L10–L12** — Importações relativas dos três módulos do Requisito 1.
- **L15–L16** — Classe e docstring. Diferente das anteriores, esta **tem estado** (a flag `didatica`).

### 5.1 `__init__(self, didatica=False)` — L18–L24

```python
    def __init__(self, didatica: bool = False) -> None:
        """
        Args:
            didatica: Se True, todas as correlações usam a versão com laços
                explícitos (lenta, mas espelha a fórmula).
        """
        self.didatica = didatica
```

- **L18** — Construtor (`FiltroEspacial()` ou `FiltroEspacial(didatica=True)`).
- **L19–L23** — Docstring do parâmetro.
- **L24** — Guarda a flag: todos os filtros desta instância usam o mesmo motor.

### 5.2 `aplicar(self, imagem, kernel)` — L26–L28

```python
    def aplicar(self, imagem: np.ndarray, kernel: np.ndarray) -> np.ndarray:
        """Correlaciona ``imagem`` com um kernel arbitrário; retorna float64."""
        return Correlacao2D.correlacionar(imagem, kernel, didatica=self.didatica)
```

- **L26–L27** — Assinatura e docstring.
- **L28** — Repassa para `Correlacao2D.correlacionar`. **Todos** os métodos abaixo passam por aqui, o que garante que toda filtragem do projeto usa o Requisito 1.

### 5.3 `media` — L30–L32 · 5.4 `gaussiano` — L34–L36

```python
    def media(self, imagem: np.ndarray, altura: int = 3, largura: int | None = None) -> np.ndarray:
        """Suavização por média ``altura x largura`` (quadrada se ``largura`` for None)."""
        return self.aplicar(imagem, Kernels.media(altura, largura))

    def gaussiano(self, imagem: np.ndarray, tamanho: int = 5, sigma: float = 1.0) -> np.ndarray:
        """Suavização Gaussiana ``tamanho x tamanho`` com desvio ``sigma``."""
        return self.aplicar(imagem, Kernels.gaussiano(tamanho, sigma))
```

- **L30–L31** — `media`: assinatura e docstring.
- **L32** — Gera o kernel de média e o aplica (cinza ou cor).
- **L34–L35** — `gaussiano`: aqui o tamanho **padrão é 5** (em `Kernels.gaussiano` é 3).
- **L36** — Gera o kernel Gaussiano e o aplica.

### 5.5 `sobel(self, imagem)` — L38–L51

```python
    def sobel(self, imagem: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Gradiente de Sobel sobre a imagem em escala de cinza.

        Bordas são uma propriedade da intensidade, não da cor, por isso a
        imagem é convertida para cinza antes.

        Returns:
            ``(gx, gy, magnitude)`` em float64, com ``magnitude = sqrt(gx² + gy²)``.
        """
        cinza = ManipuladorImagem.para_cinza(imagem)
        gx = self.aplicar(cinza, Kernels.sobel_x())
        gy = self.aplicar(cinza, Kernels.sobel_y())
        magnitude = np.hypot(gx, gy)
        return gx, gy, magnitude
```

- **L38** — Devolve uma tupla de três matrizes.
- **L39–L46** — Docstring: por que converte para cinza e o que devolve.
- **L47** — Converte para cinza (a saída fica 2D mesmo com entrada colorida).
- **L48** — Correlação com $G_x$.
- **L49** — Correlação com $G_y$.
- **L50** — Magnitude $\sqrt{G_x^2 + G_y^2}$ via `np.hypot` (numericamente estável).
- **L51** — Devolve `(gx, gy, magnitude)`. São **2 chamadas** à correlação.

### 5.6 `laplaciano(self, imagem)` — L53–L56

```python
    def laplaciano(self, imagem: np.ndarray) -> np.ndarray:
        """Resposta do Laplaciano (float64, com sinal) sobre a imagem em escala de cinza."""
        cinza = ManipuladorImagem.para_cinza(imagem)
        return self.aplicar(cinza, Kernels.laplaciano())
```

- **L53–L54** — Assinatura e docstring ("com sinal": a saída tem negativos).
- **L55** — Converte para cinza.
- **L56** — Correlação com o Laplaciano (1 chamada).

> **Correlação × convolução nos filtros:** o pipeline usa `correlacionar`, então os kernels não são girados. Gaussiano, média e Laplaciano são simétricos, e para eles correlação e convolução coincidem. Para Sobel, a convolução só inverteria o sinal de $G_x$ e $G_y$ (porque $\operatorname{rot}_{180°}(G_x) = -G_x$), sem alterar a magnitude.

---

## 6. `src/segmentacao.py` — Etapas 1 e 2 do Requisito 2

- **Etapa 1 — Segmentação:** localizar os 3 gráficos de `Figure1.png`, descartar a legenda e recortar a área útil de cada um.
- **Calibração:** usar a grade do gráfico como régua, para saber quantos pixels valem 50 ms, quantos valem 100% de amplitude e onde fica a linha `y = 0`.
- **Etapa 2 — Limpeza:** remover grade, eixos e textos, deixando só a curva azul.

### Cabeçalho do módulo — L1–L25

```python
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
```

- **L1–L17** — Docstring do módulo: as duas etapas, um diagrama do fluxo entre os métodos e o aviso de que os limiares foram calibrados para o estilo visual de `Figure1.png`.
- **L19** — `dataclass`, para `RoiGrafico`.
- **L20** — `NamedTuple` (novo), para `GeometriaPlot`.
- **L22** — NumPy.
- **L23** — Duas operações morfológicas/topológicas do SciPy (nenhuma é filtragem linear): `binary_dilation` (dilatação binária) e `label` (rotulação de componentes conexos).
- **L25** — `ManipuladorImagem`, para a conversão para cinza.

### 6.1 Constantes do módulo — L27–L66 *(novas)*

```python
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
```

Na versão anterior, todos estes valores eram números escritos direto dentro das funções. Agora cada um tem nome e comentário. Os valores são **os mesmos**.

| Linha | Constante | Valor | Para quê |
|---|---|---|---|
| L30 | `LIMIAR_BRANCO` | 248,0 | Cinza acima disso = fundo branco. |
| L31 | `LIMIAR_LINHA_GRADE` | 240,0 | Pixel acromático abaixo disso pode ser grade/eixo. |
| L32 | `LIMIAR_ACROMATICO` | 20 | `max(R,G,B) − min(R,G,B) < 20` → pixel sem cor (branco, cinza ou preto). |
| L37 | `FRAC_COLUNA_MARGEM` | 0,55 | Coluna com > 55% de pixels não brancos = margem cinza dos painéis. |
| L38 | `LARGURA_FAIXA_MARGEM` | 16 | Largura (px) da faixa de margem analisada. |
| L39 | `FOLGA_LINHAS_PAINEL` | 5 | Lacuna máxima (px) entre linhas de um mesmo painel. |
| L40 | `ALTURA_MIN_PAINEL` | 120 | Blocos mais baixos que isso são legenda ou ruído. |
| L41 | `NUM_PAINEIS_ESPERADOS` | 3 | Normal, Still e VSD. |
| L48 | `MARGEM_ESQ_MEDIANA`, `MARGEM_DIR_MEDIANA` | 40, 15 | Colunas ignoradas ao calcular a mediana de cada linha (rótulos do eixo y e borda). |
| L49 | `FRAC_PIXELS_GRADE` | 0,45 | Linha/coluna é grade se ≥ 45% dos pixels forem cinza escuro. |
| L50 | `FOLGA_GRADE` | 2 | Linhas de grade de 1–3 px viram um único grupo. |
| L51–L52 | `MARGEM_ESQ_GRADE_V`, `MARGEM_DIR_GRADE_V` | 15, 3 | Grupos verticais colados nas bordas do painel são descartados. |
| L53 | `MARGEM_GRADE_H` | 5 | O mesmo para linhas horizontais no topo/base. |
| L54 | `MIN_LINHAS_GRADE_H` | 4 | Mínimo de linhas horizontais detectadas. |
| L56 | `INTERVALOS_GRADE_H` | 6 | De +75% a −75% em passos de 25%. |
| L57 | `PCT_POR_INTERVALO_H` | 25,0 | Cada intervalo vertical vale 25%. |
| L63 | `ESTRUTURA_PONTE` | `ones((3, 15))` | Elemento estruturante da dilatação (ponte horizontal). |
| L65 | `VIZINHANCA_8` | `ones((3, 3))` | Conectividade-8 na rotulação. |
| L66 | `FRAC_LARGURA_MIN_SECUNDARIA` | 0,15 | Largura mínima (fração) de um "pedaço" de curva. |

As demais linhas (L27–L29, L34–L36, L43–L47, L55, L59–L62, L64) são comentários de seção ou de explicação.

### 6.2 Dataclass `RoiGrafico` — L69–L88

```python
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
```

Estrutura de dados (sem lógica) com **tudo** o que se sabe sobre um subgráfico depois das Etapas 1 e 2. É o "contrato" com as etapas seguintes. **Não mudou na refatoração.**

- **L69** — `@dataclass` gera o construtor a partir dos campos; aceita argumentos por nome ou na ordem dos campos.
- **L70–L71** — Declaração e docstring.
- **L73** — `nome`: identificador para arquivos (`"normal"`, `"still"`, `"vsd"`).
- **L74** — `rotulo`: texto para títulos (`"(a) Normal"`...).
- **L75** — `t_inicio`: instante (s) do áudio original em que o trecho começa, conforme a legenda.
- **L76** — `t_fim`: `t_inicio + duração detectada`.
- **L77** — `bbox_plot`: caixa da área útil **em coordenadas de `Figure1.png`**, `(y0, y1, x0, x1)`.
- **L78** — `roi_painel`: recorte RGB da faixa inteira do painel.
- **L79** — `roi_plot`: recorte RGB só da área útil.
- **L80** — `y_zero`: linha (fracionária) da amplitude zero, a partir do topo de `roi_plot`.
- **L81** — `px_por_100pct`: pixels verticais por 100% de amplitude.
- **L82** — `dx_grade`: espaçamento horizontal (px) entre linhas verticais da grade (= 50 ms).
- **L83** — `n_intervalos_tempo`: número de intervalos de 50 ms (10).
- **L84** — `duracao_s`: `n_intervalos × 0,050` (= 0,500 s).
- **L85** — `mapa_azul`: proeminência azul; grade e eixos zerados, textos ainda presentes.
- **L86** — `mascara_curva`: `True` só nos pixels da curva.
- **L87** — `mascara_textos_removidos`: pixels azuis descartados (rótulos).
- **L88** — `mapa_curva_limpa`: `mapa_azul` zerado fora da curva (entrada da Etapa 3).

Valores reais obtidos para `Figure1.png`:

| Sinal | `bbox_plot` (y0, y1, x0, x1) | `roi_plot` (L×A) | `y_zero` | `px_por_100pct` | `dx_grade` |
|---|---|---|---:|---:|---:|
| normal | (7, 231, 32, 699) | 668 × 225 | 112,00 | 114,00 | 66,50 |
| still | (279, 486, 32, 698) | 667 × 208 | 103,75 | 105,67 | 66,75 |
| vsd | (533, 741, 29, 695) | 667 × 209 | 104,25 | 105,67 | 66,50 |

### 6.3 `GeometriaPlot` (NamedTuple) — L91–L102 *(novo)*

```python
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
```

**Novo na refatoração.** Antes, `_detectar_area_util` devolvia uma tupla anônima de 6 elementos, e quem a recebia precisava lembrar a ordem. Agora devolve uma `GeometriaPlot`: uma tupla em que cada posição tem nome (`geo.y_zero` em vez de `geo[1]`). Como herda de `tuple`, é imutável e continua podendo ser desempacotada.

- **L91** — Herdar de `NamedTuple` transforma as anotações da classe em campos nomeados.
- **L92–L95** — Docstring: as coordenadas são **relativas ao painel**, e não à figura inteira.
- **L97** — `bbox`: `(y0, y1, x0, x1)` da área útil dentro do painel.
- **L98** — `y_zero`: linha do 0%, relativa a `y0`.
- **L99** — `px_por_100pct`: escala vertical.
- **L100** — `dx_grade`: espaçamento horizontal mediano.
- **L101** — `n_intervalos`: número de intervalos de tempo.
- **L102** — `duracao_s`: `n_intervalos × PASSO_GRADE_S`.

### 6.4 Classe `SegmentadorGraficos`: constantes e construtor — L105–L135

```python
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
```

- **L105–L106** — Declaração e docstring.
- **L108–L110** — Comentário (novo) explicando o formato de cada tupla.
- **L111–L115** — `ESPEC_SUBGRAFICOS`: **atributo de classe**, uma tupla por painel **na ordem vertical**: `(nome, rótulo, t_início, t_fim_referência)`. Os tempos vêm da legenda de `Figure1.png` (Tomas et al., 2011). O fim de referência não é usado (`_t_fim_ref`, L416); o fim real é recalculado pela grade.
- **L116** — Comentário.
- **L117** — `PASSO_GRADE_S = 0.050`: cada intervalo da grade vertical vale **50 ms**.
- **L119–L124** — Construtor com três parâmetros de sensibilidade e *type hints*:
  - `limiar_azul=20.0`: proeminência mínima para um pixel ser "azul";
  - `area_min_curva_frac=0.05`: componente com ≥ 5% da área do maior pode ser curva (se também for largo o bastante);
  - `largura_min_curva_frac=0.45`: componente com ≥ 45% da largura do gráfico é sempre curva.
- **L125–L132** — Docstring dos parâmetros.
- **L133–L135** — Guarda os parâmetros como `float`.

### 6.5 `_agrupar_indices(indices, folga=2)` — L137–L164

```python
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
```

- **L137–L139** — Comentário de seção ("Utilitários").
- **L140–L141** — Estático; recebe um vetor **ordenado** (como o de `np.where`) e devolve uma lista de arrays.
- **L142–L148** — Docstring com exemplo: `[3, 4, 5, 9, 10]` com folga 2 → `[[3, 4, 5], [9, 10]]` (de 5 para 9 a distância é 4 > 2).
- **L149–L150** — Entrada vazia → lista vazia.
- **L152** — Grupos fechados.
- **L153** — Abre o primeiro grupo.
- **L155** — Percorre os demais índices.
- **L156** — Distância até o último índice do grupo aberto.
- **L157–L158** — Se ≤ `folga`, entra no grupo atual.
- **L159–L161** — Senão, fecha o grupo (como `np.array`) e abre outro.
- **L163** — Fecha o último grupo.
- **L164** — Devolve a lista.

### 6.6 `_proeminencia_azul(rgb)` — L166–L178

```python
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
```

**Peça central da Etapa 2:** $P_B = \max(0,\, B - \max(R, G))$.

| Elemento | Cor típica (R, G, B) | $P_B$ |
|---|---|---:|
| Fundo branco | (255, 255, 255) | 0 |
| Grade cinza | (200, 200, 200) | 0 |
| Eixo / texto preto | (0, 0, 0) | 0 |
| Curva azul | (20, 50, 220) | 170 |

- **L166–L174** — Assinatura e docstring com a fórmula e a intuição.
- **L175–L177** — Separa R, G e B e converte para `float64`. Em `uint8`, um resultado negativo daria a volta (ex.: `20 − 50` viraria `226`).
- **L178** — `np.maximum(r, g)` é o máximo elemento a elemento; a subtração de B seguida de `np.maximum(0.0, ...)` zera os negativos.

### 6.7 `_garantir_rgb(imagem)` — L180–L189

```python
    @staticmethod
    def _garantir_rgb(imagem: np.ndarray) -> np.ndarray:
        """Garante matriz RGB ``(H, W, 3)``, descartando canal alfa em imagens RGBA.

        Raises:
            ValueError: Se a imagem não tiver ao menos 3 canais.
        """
        if imagem.ndim != 3 or imagem.shape[2] < 3:
            raise ValueError("imagem deve ser 3D com ao menos 3 canais (RGB ou RGBA).")
        return imagem[:, :, :3]
```

- **L180–L186** — Assinatura e docstring.
- **L187–L188** — Exige imagem 3D com ≥ 3 canais (imagem em cinza não serve, porque a segmentação depende do azul).
- **L189** — Devolve só R, G e B. É uma *view*, sem cópia.

### 6.8 `_centros_dos_grupos(grupos, minimo, maximo)` — L191–L194 *(novo)*

```python
    @staticmethod
    def _centros_dos_grupos(grupos: list[np.ndarray], minimo: float, maximo: float) -> list[float]:
        """Centro (média) de cada grupo, mantendo só os que ficam em ``(minimo, maximo)``."""
        return [float(np.mean(g)) for g in grupos if minimo < np.mean(g) < maximo]
```

**Novo na refatoração.** A mesma *list comprehension* era repetida para a grade vertical e para a horizontal; agora as duas chamam este auxiliar.

- **L191–L193** — Recebe os grupos de `_agrupar_indices` e os limites (exclusivos).
- **L194** — Para cada grupo, calcula o **centro** (média dos índices, com precisão subpixel) e mantém só os que ficam **estritamente** entre `minimo` e `maximo`. `minimo < x < maximo` é uma comparação encadeada do Python.

### 6.9 `detectar_faixas_paineis(self, imagem_rgb)` — L196–L235

```python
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
```

**Etapa 1a.** A ideia: cada painel tem, à esquerda, uma faixa cinza vertical (onde ficam os números do eixo Y), que só existe na altura dos painéis.

- **L196–L198** — Comentário de seção.
- **L199** — Devolve uma lista de pares `(início, fim)`.
- **L200–L212** — Docstring com a estratégia, o retorno e as exceções.
- **L213** — Garante RGB e converte para cinza.
- **L215** — Comentário do passo 1.
- **L216** — `cinza < LIMIAR_BRANCO` marca pixels não brancos; `np.mean(..., axis=0)` dá a **fração por coluna**. Uma coluna da margem cinza atravessa os 3 painéis e tem fração alta.
- **L217** — Colunas com mais de 55% (`FRAC_COLUNA_MARGEM`).
- **L218–L219** — Nenhuma coluna → a figura não tem o formato esperado.
- **L220** — `x_ini`: a **primeira** dessas colunas. Como é detectada dinamicamente, a imagem pode ter margem branca extra à esquerda (testado com +20 px).
- **L221** — `x_fim`: 16 colunas depois (`LARGURA_FAIXA_MARGEM`), sem passar da borda.
- **L223** — Comentário do passo 2.
- **L224** — Para **cada linha**, a média de intensidade nessa faixa de 16 px.
- **L225** — Linhas não brancas na faixa.
- **L226** — Agrupa linhas contíguas tolerando lacunas de até 5 px.
- **L228** — Comentário do passo 3.
- **L229** — *List comprehension* (na versão anterior era um laço `for`): mantém só os grupos com ≥ 120 linhas (`ALTURA_MIN_PAINEL`) e guarda `(primeira, última)` linha de cada um.
- **L231–L234** — Exige exatamente 3 painéis; senão, `RuntimeError` com o que foi encontrado.
- **L235** — Devolve. Em `Figure1.png`: `[(5, 246), (277, 502), (533, 756)]`.

### 6.10 `_detectar_area_util(self, painel_rgb)` — L237–L325

**Etapa 1b + calibração.** Dentro de um painel: área branca, linhas da grade e, a partir delas, as escalas de tempo e amplitude.

```python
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
```

**Preparação (L237–L260)**

- **L237–L239** — Comentário de seção: "grade = régua".
- **L240** — Devolve uma `GeometriaPlot` (antes, uma tupla anônima).
- **L241–L253** — Docstring com os três passos e as exceções.
- **L254** — Garante 3 canais.
- **L255** — Versão em cinza do painel.
- **L256–L257** — Comentários: o que é acromático e por que `int16`.
- **L258** — Maior canal de cada pixel, em `int16`.
- **L259** — Menor canal de cada pixel, em `int16`.
- **L260** — Máscara **acromática**: diferença entre o maior e o menor canal < 20. Na versão anterior, as L258–L260 eram uma única expressão.

```python
        # 1. Extensão vertical da área útil branca (exclui barra inferior cinza de legenda/ticks).
        mediana_linha = np.median(cinza[:, MARGEM_ESQ_MEDIANA:-MARGEM_DIR_MEDIANA], axis=1)
        linhas_brancas = np.where(mediana_linha > LIMIAR_BRANCO)[0]
        if len(linhas_brancas) == 0:
            raise RuntimeError("Não foi possível localizar o fundo branco da área útil do gráfico.")
        ry0, ry1 = int(linhas_brancas[0]), int(linhas_brancas[-1])

        faixa_cinza = cinza[ry0 : ry1 + 1]
        faixa_acromatica = acromatico[ry0 : ry1 + 1]
```

**Passo 1 — limites verticais da área branca (L262–L270)**

- **L262** — Comentário.
- **L263** — Para cada linha, a **mediana** do cinza, ignorando 40 colunas à esquerda e 15 à direita. A mediana é robusta: uma linha atravessada pela curva ou por linhas verticais continua com mediana branca.
- **L264** — Linhas com mediana > 248 (brancas).
- **L265–L266** — Nenhuma → erro.
- **L267** — `ry0` e `ry1`: primeira e última linha branca. Isso exclui a barra cinza inferior com os números do eixo do tempo.
- **L269** — Cinza restrito às linhas `ry0..ry1`.
- **L270** — Máscara acromática restrita às mesmas linhas.

```python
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
```

**Passo 2 — grade vertical e escala de tempo (L272–L289)**

- **L272** — Comentário.
- **L273** — Um pixel é "de grade" se for acromático **e** mais escuro que 240 (variável nova `eh_pixel_grade`).
- **L274** — Fração de pixels de grade em **cada coluna**. Uma linha vertical da grade atravessa o gráfico inteiro e tem fração alta.
- **L275** — Colunas com mais de 45%.
- **L276–L280** — Agrupa colunas vizinhas (folga 2, porque uma linha pode ter 2–3 px) e calcula os centros com o auxiliar novo `_centros_dos_grupos`, descartando os que estão a menos de 15 px da borda esquerda ou de 3 px da direita do painel.
- **L281–L282** — São necessárias ≥ 2 linhas verticais.
- **L284** — `x0`: primeira linha vertical, a borda esquerda (t = 0).
- **L285** — `x1`: última linha vertical, a borda direita (t = fim).
- **L286** — Comentário: por que mediana.
- **L287** — `dx_grade`: espaçamento **mediano** entre centros (≈ 66,5 px).
- **L288** — Intervalos = distância total ÷ espaçamento, arredondado (para `normal`: (699 − 32) ÷ 66,5 ≈ **10**).
- **L289** — Duração = `10 × 0,050 s = 0,500 s`.

```python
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
```

**Passo 3 — grade horizontal e escala de amplitude (L291–L325)**

- **L291** — Comentário: as linhas do eixo Y vão de +75% a −75%.
- **L292–L293** — Recorta cinza e máscara acromática na área útil `[ry0..ry1] × [x0..x1]`.
- **L294** — Pixels de grade dentro da área útil.
- **L295** — Fração de pixels de grade em **cada linha**.
- **L296** — Linhas com mais de 45%.
- **L297–L301** — Agrupa e calcula os centros, descartando os que estão a menos de 5 px do topo ou da base.
- **L302–L303** — Exige ≥ 4 linhas horizontais.
- **L305–L306** — Comentário: por que a próxima verificação importa.
- **L307** — `passo_h`: espaçamento mediano entre linhas horizontais (25% em pixels).
- **L308** — Quantos passos de 25% há entre a linha mais alta e a mais baixa.
- **L309–L312** — **Guarda de segurança:** de +75% a −75% são exatamente 6 passos (`INTERVALOS_GRADE_H`). Se não forem, a calibração sairia errada; então aborta com `RuntimeError` (testado em `testar_requisito2.py`).
- **L314** — `y_zero`: ponto médio entre +75% e −75%, a linha do 0%. Calcular pelas extremas torna o resultado robusto mesmo se a linha do zero estiver coberta pela curva.
- **L315** — Pixels por 25% = distância total ÷ 6.
- **L316** — Pixels por 100% = (100 ÷ 25) × pixels por 25% = 4 × pixels por 25%. Para `normal`: 171 px ÷ 6 = 28,5 px por 25% → **114 px por 100%**.
- **L318–L325** — Devolve uma `GeometriaPlot` com argumentos nomeados, o que torna explícito o que é cada valor. As coordenadas são relativas ao painel.

### 6.11 `_remover_textos_e_ruidos(self, mapa_azul)` — L327–L398

**Etapa 2, remoção de textos.** Os rótulos `S1`, `S2`, `systole`, `SM` e `VSD` têm a **mesma cor** da curva, então a separação é por **forma**: a curva é um objeto conexo muito **largo**; um rótulo é pequeno e isolado.

```python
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
```

- **L327–L329** — Comentário de seção.
- **L330** — Devolve três matrizes.
- **L331–L350** — Docstring com os 3 passos e um detalhe importante: as máscaras saem dos **pixels originais**, ou seja, a dilatação decide quem se agrupa com quem, mas não engorda a curva.
- **L351** — Limiarização: proeminência > 20 vira `True` (curva **e** textos).
- **L352–L353** — Nenhum pixel azul → ROI errada.
- **L355–L356** — Comentário.
- **L357** — **Dilatação binária** com `ESTRUTURA_PONTE` (3 linhas × 15 colunas): cada pixel `True` "se espalha" 1 px na vertical e 7 px para cada lado na horizontal. Religa trechos da curva separados por interrupções de até ~14 px de largura, sem unir textos que estão **acima** da curva.
- **L358** — `label` rotula os componentes conexos da máscara dilatada com conectividade-8 (`VIZINHANCA_8`). Devolve a matriz `rotulos` (0 = fundo, 1..n = componentes) e `n_componentes`.
- **L360** — Largura total da ROI.

```python
        # Área de cada componente, contando só os pixels azuis ORIGINAIS (os que a
        # dilatação acrescentou não contam). Multiplicar pela máscara zera o rótulo
        # desses pixels extras, e o bincount conta quantas vezes cada rótulo aparece.
        rotulo_dos_pixels_azuis = rotulos * mascara_bruta
        contagem_por_rotulo = np.bincount(rotulo_dos_pixels_azuis.ravel())
        areas = contagem_por_rotulo[1:]  # posição 0 = fundo; areas[k] é o componente k + 1
        area_max = int(areas.max())
```

- **L362–L364** — Comentário explicando o cálculo das áreas.
- **L365** — `rotulos * mascara_bruta`: zera o rótulo dos pixels que só existem por causa da dilatação.
- **L366** — `ravel()` achata a matriz; `np.bincount` conta quantas vezes aparece cada rótulo.
- **L367** — `[1:]` descarta a contagem do rótulo 0 (fundo). Assim, `areas[k]` é a área do componente `k + 1`. Na versão anterior, as L365–L367 eram uma única expressão.
- **L368** — Área do maior componente.

```python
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
```

- **L370** — Máscara da curva, inicialmente vazia.
- **L371** — Percorre os componentes (rótulos 1 a `n_componentes`).
- **L372** — Pixels **originais** deste componente.
- **L373–L374** — Sem pixel original (não deveria acontecer): pula.
- **L375** — Coordenadas dos pixels (`linhas`, `colunas`; antes `ys`, `xs`).
- **L376** — Área.
- **L377** — Largura (extensão horizontal).
- **L379–L382** — Comentário com o critério.
- **L383** — `eh_largo`: ocupa ≥ 45% da largura total.
- **L384–L387** — `eh_pedaco_grande`: área ≥ 5% da do maior componente **e** largura ≥ 15% (`FRAC_LARGURA_MIN_SECUNDARIA`). Preserva pedaços grandes da curva quando uma oclusão larga a parte em dois. Um rótulo curto como `S1` ocupa poucas dezenas de pixels de largura, bem menos de 15% dos ~668 px do gráfico, e falha nos dois critérios. Na versão anterior, os dois testes estavam numa única expressão `eh_curva`; agora cada um tem nome.
- **L388–L389** — Se passar em qualquer um, marca os pixels como curva.

```python
        # Caso extremo: garante ao menos o maior componente conexo.
        if not np.any(mascara_curva):
            maior_id = int(np.argmax(areas)) + 1  # +1 desfaz o deslocamento de areas = contagem[1:]
            mascara_curva = mascara_bruta & (rotulos == maior_id)

        mascara_textos = mascara_bruta & (~mascara_curva)
        mapa_curva_limpa = np.where(mascara_curva, mapa_azul, 0.0)
        return mascara_curva, mascara_textos, mapa_curva_limpa
```

- **L391** — Comentário.
- **L392–L394** — *Fallback*: se nada passou, usa o maior componente. O `+ 1` desfaz o deslocamento de `areas = contagem[1:]` (o comentário novo explica).
- **L396** — Textos = pixels azuis que **não** são curva (`~` é a negação elemento a elemento).
- **L397** — Mapa limpo: intensidade azul dentro da curva, zero fora.
- **L398** — Devolve as três matrizes. Em `Figure1.png`, foram removidos 608, 460 e 500 pixels de texto (Normal, Still e VSD).

### 6.12 `segmentar(self, imagem_rgb)` — L400–L451

```python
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
```

**Ponto de entrada público das Etapas 1 e 2.**

- **L400–L402** — Comentário de seção.
- **L403–L411** — Assinatura e docstring.
- **L412** — Garante RGB (aceita RGBA).
- **L413** — Detecta as 3 faixas dos painéis.
- **L414** — Lista de resultados.
- **L416–L418** — `zip` emparelha cada faixa (de cima para baixo) com sua especificação. A desestruturação separa os campos; `_t_fim_ref` tem `_` porque não é usado.
- **L419** — Comentário (novo): Etapa 1.
- **L420** — Recorta o painel (todas as colunas) com `.copy()`, para que o `RoiGrafico` tenha memória própria.
- **L421** — Detecta a área útil e recebe a `GeometriaPlot` em `geo`.
- **L422** — Desempacota a caixa (relativa ao painel).
- **L423** — Recorta a área útil.
- **L425** — Comentário (novo): Etapa 2, "grade/eixos saem pela cor; textos, pela forma".
- **L426** — Proeminência azul (remove grade e eixos).
- **L427** — Remove os textos azuis.
- **L429–L449** — Cria o `RoiGrafico` lendo os campos de `geo` por nome:
  - **L434** — `t_fim` arredondado a 6 casas (evita `6.165000000000001`);
  - **L435** — comentário novo;
  - **L436** — `bbox_plot` em coordenadas **globais**: soma-se `y0_painel` às linhas; as colunas já são globais porque o painel tem a largura inteira da imagem.
- **L451** — Devolve a lista com 3 `RoiGrafico`.

---

## 7. `src/extracao_audio.py` — Etapas 3, 4 e 5 do Requisito 2

### Cabeçalho e constantes — L1–L31

```python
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
```

- **L1–L13** — Docstring do módulo com as quatro etapas. Destaque: o Gaussiano é o que alimenta a extração; Sobel e Laplaciano são gerados para análise visual.
- **L15** — `wave`: lê e escreve WAV PCM (biblioteca padrão).
- **L16** — `dataclass`.
- **L17** — `Path`.
- **L19** — NumPy.
- **L20** — `PchipInterpolator`: interpolação cúbica de Hermite que preserva a forma.
- **L21** — `distance_transform_edt`: transformada de distância euclidiana (para cada pixel `True`, a distância ao `False` mais próximo).
- **L23–L24** — `FiltroEspacial` (Requisito 1) e `RoiGrafico`.
- **L26–L27** — **Constante nova** `EPS_PESO_CENTROIDE = 1e-9`: abaixo dessa soma de pesos, a coluna não tem informação para o centroide.
- **L28–L29** — **Constante nova** `EPS_PICO_NULO = 1e-12`: abaixo desse pico, o sinal é nulo.
- **L30–L31** — **Constante nova** `PCM16_MAX = 32767.0`: maior valor positivo de `int16`.

### 7.1 Dataclass `SinalReconstruido` — L34–L49

```python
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
```

Reúne tudo o que foi produzido para um sinal. **Não mudou.**

- **L38** — `roi`: o `RoiGrafico` de origem.
- **L39–L41** — Mapas da Etapa 3: Gaussiano, magnitude de Sobel e Laplaciano.
- **L42** — `y_extraido`: uma posição vertical (fracionária, em px) por coluna.
- **L43** — `colunas_interpoladas`: colunas sem curva, preenchidas por interpolação.
- **L44** — `sinal_percentual`: sinal na resolução de pixels, em **fração** (1,0 = 100%), sem DC.
- **L45** — `fs` (5.000 Hz).
- **L46** — `t_audio`: 2.500 instantes de 0 a 0,4998 s.
- **L47** — `sinal_5khz_fisico`: sinal a 5 kHz em escala física (antes da normalização de pico); é o usado em métricas e figuras, porque permite comparar amplitudes entre os 3 sinais.
- **L48** — `pcm_int16`: amostras finais do `.wav`.
- **L49** — `taxa_aderencia_mascara`: métrica de qualidade.

### 7.2 `ExtratorSinalAudio.__init__(...)` — L52–L76

```python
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
```

- **L52–L53** — Declaração e docstring.
- **L55–L62** — Construtor com padrões: `fs=5000` (exigido pela especificação); Gaussiano 3×3 com σ = 0,8 (pequeno, para não apagar picos estreitos); `ganho_pico=0.95` (pico a 95% do fundo de escala); `didatica=False`.
- **L63–L71** — Docstring explicando cada escolha.
- **L72–L75** — Guarda os parâmetros com o tipo correto.
- **L76** — Cria o `FiltroEspacial`. **É aqui que o Requisito 2 se conecta ao Requisito 1.**

### 7.3 `filtrar_estrutura(self, mapa_curva_limpa)` — L78–L92

```python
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
```

**Etapa 3.**

- **L78–L80** — Comentário de seção.
- **L81–L86** — Assinatura e docstring.
- **L87–L89** — **Gaussiano 3×3, σ = 0,8** (1 chamada à correlação). O mapa suavizado alimenta o centroide da extração: os pesos variam suavemente entre pixels vizinhos, o que dá posição **subpixel** e reduz o efeito "escada" da rasterização.
- **L90** — **Sobel** sobre o mapa suavizado (2 chamadas: Gx e Gy). `_, _, magnitude_sobel` descarta Gx e Gy e guarda só a magnitude (diagnóstico visual).
- **L91** — **Laplaciano** (1 chamada; diagnóstico).
- **L92** — Devolve os três mapas. Total: **4 chamadas** à correlação por gráfico, **12** nos três, número auditado por `testar_requisito2.py`.

### 7.4 `_extremos_plato(valores, tol=1e-6)` — L94–L129

```python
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
```

Detecta mínimos e máximos locais num vetor 1D, **inclusive platôs**. Num gráfico rasterizado, um pico costuma ter 2+ pixels seguidos na mesma altura, e o teste ingênuo falha.

- **L94–L96** — Comentário de seção (Etapa 3b).
- **L97–L98** — Estático; `tol` é a tolerância para considerar dois valores iguais.
- **L99–L110** — Docstring com o exemplo `[5, 3, 3, 3, 5]`.
- **L111** — Tamanho.
- **L112–L113** — Máscaras de saída, todas `False`.
- **L114** — `i`: início do platô atual.
- **L115** — Percorre de platô em platô.
- **L116** — Comentário.
- **L117–L119** — Estende `j` enquanto o próximo valor for igual (dentro de `tol`) ao início do platô.
- **L120** — `tem_vizinhos` (nome novo): o platô só é avaliado se tiver vizinho dos **dois** lados.
- **L121** — Se tiver vizinhos:
- **L122** — `desce_e_sobe`: o platô é estritamente menor que o vizinho anterior e o posterior, ou seja, é um **mínimo**;
- **L123** — `sobe_e_desce`: estritamente maior que os dois, ou seja, um **máximo**;
- **L124–L127** — marca o platô inteiro (`[i : j + 1]`) na máscara correspondente. Na versão anterior, as condições ficavam direto no `if`; agora têm nome.
- **L128** — Salta para o próximo platô (custo linear).
- **L129** — Devolve as duas máscaras.

> **Orientação do eixo:** em coordenadas de imagem, `y` cresce para baixo. Um **mínimo** de `y` é um **pico** do sinal, e um **máximo** de `y` é um **vale**.

### 7.5 `extrair_curva_1d(self, roi, mapa_suavizado)` — L131–L228

O núcleo da digitalização: transforma o traço 2D numa série 1D `y(x)`. Na refatoração, três partes viraram métodos próprios (`_interpolar_lacunas`, `_estimar_meia_espessura`, `_taxa_aderencia`, nas seções 7.6 a 7.8).

```python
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
```

**Abertura (L131–L163)**

- **L131–L133** — Assinatura: devolve `(y_refinado, colunas_interpoladas, taxa_aderencia)`.
- **L134–L156** — Docstring com os 4 passos do algoritmo.
- **L157** — Dimensões.
- **L158** — `indices_linha` (antes `ys_idx`): `[0, 1, 2, ..., altura−1]`, a altura de cada linha, usada no centroide.
- **L160** — Comentário.
- **L161–L163** — Três vetores do tamanho da largura, preenchidos com `NaN` ("sem dado"): `y_centroide` (centroide ponderado), `y_topo` (pixel de curva mais alto) e `y_base` (mais baixo).

```python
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
```

**Passo 1 — centroide ponderado por coluna (L165–L185)**

- **L165** — Comentário do passo.
- **L166** — Percorre cada coluna `x`.
- **L167** — Linhas em que a coluna `x` tem pixel de curva.
- **L168–L169** — Nenhuma: **cláusula de guarda** com `continue` (nova; antes era um `if` que envolvia todo o bloco). A coluna fica `NaN`.
- **L171–L172** — Primeira e última linha do traço nesta coluna.
- **L173–L174** — Guarda o topo e a base.
- **L176–L178** — Comentário: por que restringir a janela.
- **L179–L180** — Janela vertical `[inicio_janela, fim_janela)` com 1 px de folga em cada lado (o Gaussiano espalha intensidade para fora da máscara). O `+ 2` é `+1` de folga mais `+1` porque o fim da fatia é exclusivo.
- **L181** — Pesos: valores do mapa suavizado na janela (negativos, se houvesse, seriam zerados).
- **L182** — Soma dos pesos.
- **L183–L185** — Se a soma passar de `EPS_PESO_CENTROIDE`, calcula o **centroide**:

$$
y_{\text{centroide}}(x) = \frac{\sum_y y \cdot w(y, x)}{\sum_y w(y, x)}
$$

  `np.dot` faz a soma dos produtos; o resultado é fracionário (subpixel).

```python
        # --- 2. Preenchimento de oclusões --------------------------------
        colunas_interpoladas = np.where(np.isnan(y_centroide))[0]
        y_centroide = self._interpolar_lacunas(y_centroide)
        y_topo = self._interpolar_lacunas(y_topo)
        y_base = self._interpolar_lacunas(y_base)
```

**Passo 2 — oclusões (L187–L191)**

- **L187** — Comentário.
- **L188** — Índices das colunas sem centroide (oclusões, ou as bordas da ROI, onde estão as linhas verticais acromáticas da grade). Em `Figure1.png`, Normal e Still têm só as duas colunas das bordas interpoladas (Normal: `[0, 667]`); VSD, nenhuma.
- **L189–L191** — Preenche os `NaN` das três séries com o auxiliar novo `_interpolar_lacunas` (seção 7.6). Antes, eram três chamadas a `np.interp` com máscaras repetidas.

```python
        # --- 3. Refinamento de picos e vales ----------------------------
        meia_espessura = self._estimar_meia_espessura(roi.mascara_curva)

        # Os extremos são detectados em três séries: centroide, topo e base.
        # Em y de imagem, um pico do sinal é um MÍNIMO de y (e um vale é um máximo).
        minimo_centroide, maximo_centroide = self._extremos_plato(y_centroide)
        minimo_topo, _ = self._extremos_plato(y_topo)
        _, maximo_base = self._extremos_plato(y_base)
```

**Passo 3a — preparação do refinamento (L193–L200)**

- **L193** — Comentário.
- **L194** — Meia espessura do traço, pelo auxiliar novo `_estimar_meia_espessura` (seção 7.7).
- **L196–L197** — Comentário: em `y` de imagem, pico = mínimo.
- **L198** — Extremos do centroide (picos = mínimos, vales = máximos).
- **L199** — Mínimos do **topo** do traço (picos vistos pela borda superior).
- **L200** — Máximos da **base** do traço (vales vistos pela borda inferior).

```python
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
```

**Passo 3b — refinamento de picos e vales (L202–L223)**

**O problema:** num pico agudo (S1, S2, oscilações do VSD), o traço sobe e desce quase na vertical. Nessas colunas a máscara cobre uma faixa vertical alta, e o centroide cai **no meio da faixa**, "achatando" o pico. **A solução:** nos pontos de virada, usar a borda externa do traço menos a meia espessura, que é onde fica o eixo central do traço no topo do pico.

- **L202** — `y_refinado` começa como cópia do centroide.
- **L203** — Percorre as colunas internas.
- **L204–L205** — Comentário.
- **L206** — Extensão vertical do traço nesta coluna.
- **L207–L208** — Se não passar da espessura normal (`2·meia + 2` px de tolerância), é trecho "calmo" e o centroide já serve.
- **L210–L211** — Comentário: só conta do lado certo do zero.
- **L212** — `acima_do_zero` (variável nova): `y < y_zero`, lembrando que `y` cresce para baixo.
- **L213** — `abaixo_do_zero`.
- **L214** — É **pico** se o centroide for mínimo local, ou se o topo for mínimo local **e** o ponto estiver acima do zero.
- **L215** — É **vale**, com a lógica espelhada.
- **L217** — Comentário: coluna ambígua não é alterada.
- **L218–L220** — Só pico: `borda_externa = topo + meia_espessura`; `y_refinado = min(centroide, borda_externa)`. O `min` garante que o ponto só **sobe**, ou seja, a amplitude só aumenta.
- **L221–L223** — Só vale: `borda_externa = base − meia_espessura`; `max(...)` garante que o ponto só **desce**.

```python
        # --- 4. Aderência à máscara real da curva -----------------------
        taxa_aderencia = self._taxa_aderencia(roi.mascara_curva, y_refinado)

        return y_refinado, colunas_interpoladas, taxa_aderencia
```

**Passo 4 — aderência (L225–L228)**

- **L225** — Comentário.
- **L226** — Aderência calculada pelo auxiliar novo `_taxa_aderencia` (seção 7.8).
- **L228** — Devolve a curva refinada, as colunas interpoladas e a aderência.

### 7.6 `_interpolar_lacunas(serie)` — L230–L239 *(novo)*

```python
    @staticmethod
    def _interpolar_lacunas(serie: np.ndarray) -> np.ndarray:
        """Preenche os NaN de ``serie`` por interpolação linear entre os vizinhos válidos.

        Antes do primeiro / depois do último valor válido, repete o valor da ponta
        (comportamento padrão de ``np.interp``).
        """
        posicoes = np.arange(len(serie), dtype=np.float64)
        validos = ~np.isnan(serie)
        return np.interp(posicoes, posicoes[validos], serie[validos])
```

- **L230–L236** — Assinatura e docstring: interpolação linear; nas pontas, repete o valor válido mais próximo.
- **L237** — Posições `0, 1, ..., n−1`.
- **L238** — Máscara dos valores válidos (não `NaN`).
- **L239** — `np.interp(x_novo, x_conhecido, y_conhecido)` avalia a reta entre os pontos válidos em todas as posições. Nos válidos, devolve o próprio valor; nos `NaN`, o interpolado.

### 7.7 `_estimar_meia_espessura(mascara_curva)` — L241–L261 *(novo)*

```python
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
```

Medir `y_base − y_topo` não serve como espessura: em trechos inclinados, a extensão vertical de uma coluna é muito maior que a espessura do traço.

- **L241–L254** — Assinatura e docstring com a justificativa completa.
- **L255** — Transformada de distância: cada pixel da curva recebe a distância euclidiana até o fundo mais próximo. No **eixo central** do traço, esse valor é o raio, seja qual for a inclinação.
- **L256** — Maior distância em cada coluna (o raio do traço ali).
- **L257** — Descarta colunas sem curva (raio 0).
- **L258–L259** — Sem nenhuma coluna com curva: 1 px.
- **L260** — **Percentil 25** dos raios: valor conservador, que ignora colunas onde o traço engrossa (cruzamentos, picos).
- **L261** — Subtrai 1 (a EDT conta o próprio pixel central: num traço de 3 px, o centro tem distância 2 e a meia espessura é 1), com mínimo de 1 px.

### 7.8 `_taxa_aderencia(mascara_curva, y_refinado)` — L263–L275 *(novo)*

```python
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
```

- **L263–L265** — Assinatura e docstring.
- **L266** — Altura da máscara.
- **L267** — Colunas com pelo menos um pixel de curva.
- **L269** — Contador de acertos.
- **L270** — Para cada coluna com curva:
- **L271** — arredonda `y_refinado[x]` para a linha inteira mais próxima e limita a `[0, altura−1]`;
- **L272–L273** — se esse pixel for curva, conta um acerto. Antes, isso era um `sum(...)` com *generator expression*; agora é um laço explícito, mais fácil de ler.
- **L275** — Taxa = acertos ÷ colunas (`max(..., 1)` evita divisão por zero). Em `Figure1.png`: **100%** nos três gráficos.

### 7.9 `reamostrar_e_quantizar(self, roi, y_extraido)` — L277–L322

```python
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
```

**Etapa 4.**

- **L277–L279** — Comentário de seção.
- **L280–L282** — Assinatura: devolve 4 arrays.
- **L283–L294** — Docstring descrevendo cada retorno.
- **L295** — Número de colunas (≈ 668).
- **L297–L298** — Comentário do passo 1.
- **L299** — **Pixel → amplitude física**: `y_zero − y` inverte o eixo e mede a distância ao zero; dividir por `px_por_100pct` passa para fração. Ex.: `y_zero = 112`, `px_por_100pct = 114`, `y = 55` → `(112 − 55)/114 = 0,50` = +50%.
- **L300** — Remove o **DC** (média). Áudio com DC gera um "clique" no início e desperdiça faixa dinâmica.

```python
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
```

- **L302–L303** — Comentário do passo 2.
- **L304** — Instante de cada coluna: `largura` pontos de 0 a `duracao_s` **inclusive** (a primeira coluna é t = 0 e a última, t = 0,5 s).
- **L305** — Número de amostras: `0,5 × 5.000 = 2.500`.
- **L306** — Instantes das amostras: `k/fs`, `k = 0..2499` (`endpoint=False`, convenção de amostragem digital).
- **L308–L309** — Comentário do passo 3: por que PCHIP.
- **L310** — Cria o interpolador **PCHIP**. Diferente de uma spline cúbica comum, **não cria oscilações falsas** (*overshoot*) perto de transições bruscas: entre dois pontos, o valor interpolado fica sempre entre eles.
- **L311** — Avalia nos 2.500 instantes (~3,7× mais pontos que colunas).
- **L312** — Remove o DC residual da interpolação.

```python
        # 4. Normaliza o pico para ganho_pico (ex.: 95% do fundo de escala) e quantiza.
        pico = float(np.max(np.abs(sinal_5k_fisico)))
        if pico < EPS_PICO_NULO:
            sinal_5k_norm = np.zeros_like(sinal_5k_fisico)
        else:
            sinal_5k_norm = self.ganho_pico * (sinal_5k_fisico / pico)

        pcm_int16 = np.clip(np.round(sinal_5k_norm * PCM16_MAX), -32768, 32767).astype(np.int16)
        return sinal_fisico, t_audio, sinal_5k_fisico, pcm_int16
```

- **L314** — Comentário do passo 4.
- **L315** — Maior valor absoluto.
- **L316–L317** — Sinal nulo (abaixo de `EPS_PICO_NULO`): evita divisão por zero.
- **L318–L319** — **Normalização de pico**: divide pelo pico (fica em `[-1, 1]`) e multiplica por 0,95.
- **L321** — **Quantização PCM 16 bits**: multiplica por `PCM16_MAX` (32767), arredonda, satura em `[-32768, 32767]` e converte para `int16`. O pico vira `0,95 × 32767 ≈ 31129` (o `pcm_max` das métricas).
- **L322** — Devolve os 4 arrays.

### 7.10 `salvar_wav(pcm_int16, caminho, fs=5000)` — L324–L346

```python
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
```

**Etapa 5.**

- **L324–L326** — Comentário de seção.
- **L327–L336** — Assinatura e docstring.
- **L337** — Converte o caminho.
- **L338** — Cria a pasta `audio/` se precisar.
- **L339** — Formato binário do WAV: `"<i2"` = inteiro com sinal de 2 bytes, **little-endian**.
- **L341** — Abre para escrita binária com o módulo `wave`.
- **L342** — 1 canal (mono).
- **L343** — 2 bytes por amostra (16 bits).
- **L344** — 5.000 Hz.
- **L345** — Escreve as amostras; o cabeçalho RIFF/WAVE é montado ao fechar.
- **L346** — Devolve o caminho.

### 7.11 `processar(self, roi, dir_wav=None)` — L348–L379

```python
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
```

**Ponto de entrada público das Etapas 3–5.**

- **L348–L350** — Comentário de seção.
- **L351–L358** — Assinatura e docstring.
- **L359** — Etapa 3: filtragem com o Requisito 1.
- **L360** — Etapa 3b: extração 1D.
- **L361** — Etapa 4: escala, reamostragem e quantização.
- **L363–L364** — Etapa 5, **só se** `dir_wav` for informado. O arquivo leva o nome da ROI (`normal.wav`...). Os testes sintéticos chamam sem pasta.
- **L366–L379** — Empacota tudo num `SinalReconstruido`.

---

## 8. `src/analise_espectral.py` — métricas, figuras e análise espectral

Camada de **pós-análise e evidências**: imagens intermediárias, figuras comparativas e JSON de métricas. Foi o arquivo mais reorganizado: as funções grandes viraram várias funções pequenas, e os números soltos viraram constantes.

> **Importante:** a FFT e a STFT deste módulo atuam **só em 1D, sobre os áudios já reconstruídos**, para comparar com o artigo de referência. Elas **não** participam da filtragem de imagem nem da geração dos `.wav`.

### Mapa do arquivo

| Linhas | Bloco | Conteúdo |
|---|---|---|
| L1–L29 | Cabeçalho | Docstring e importações. |
| L31–L59 | Constantes | Limiares, bandas, cores, parâmetros da STFT. |
| L62–L64 | Função de módulo | `_limitar`. |
| L67–L110 | Tipo | `MetricasSinal` (*TypedDict*). |
| L113–L129 | Classe | `AnalisadorAudio` e seus dicionários de classe. |
| L131–L248 | Utilitários de sinal | `_espectro_fft`, `_contar_cruzamentos_zero`, `_freq_pico`, `_centroide_espectral`, `_rms_pct`, `_zcr_hz`, `_fracao_banda`, `_janela_sistole`, `_recortar_sistole`. |
| L250–L329 | Métricas | `calcular_metricas`. |
| L331–L352 | Utilitários de visualização | `_cor`, `_imagem_diagnostico_textos`, `_salvar_figura`. |
| L354–L445 | Figuras por sinal | `salvar_intermediarias`, `_plotar_pipeline_sinal`. |
| L447–L575 | Figuras comparativas | `salvar_visao_geral_segmentacao`, `salvar_comparativo_formas_onda`, `salvar_analise_espectral`, `_salvar_comparativo_fft`, `_salvar_espectrogramas`. |
| L577–L607 | Ponto de entrada | `gerar_relatorio_artefatos`. |

### Cabeçalho — L1–L29

```python
"""Requisito 2 — análise e relatório: figuras intermediárias, métricas e espectros.

Não altera os sinais; só mede e desenha. Gera:

- ``intermediarias/<sinal>/``: uma imagem por etapa do pipeline (01 a 09);
- ``figuras_relatorio/``: comparativos entre os 3 sinais (ROIs, formas de
  onda, FFT, espectrogramas);
- ``metricas_reconstrucao.json``: métricas geométricas, temporais e espectrais
  (esquema em :class:`MetricasSinal`).

As faixas de frequência seguem o artigo de referência (Tomas et al., 2011):
o sopro de Still é um tom de banda estreita em 90–170 Hz, e o sopro de VSD
tem energia de banda larga acima de 170 Hz.
"""

import json
from pathlib import Path
from typing import TypedDict

import matplotlib

matplotlib.use("Agg")  # Backend sem janela: gera arquivos mesmo sem display.
import matplotlib.pyplot as plt  # noqa: E402  (precisa vir depois do matplotlib.use)
import numpy as np
from matplotlib.figure import Figure
from scipy.signal import spectrogram

from .extracao_audio import SinalReconstruido
from .imagem import ManipuladorImagem
```

- **L1–L14** — Docstring do módulo: "não altera os sinais; só mede e desenha", a lista do que é gerado e a origem das bandas de frequência (Tomas et al., 2011).
- **L16** — `json`, para gravar as métricas.
- **L17** — `Path`.
- **L18** — `TypedDict` (novo), para `MetricasSinal`.
- **L20** — Pacote `matplotlib`.
- **L22** — `matplotlib.use("Agg")`: *backend* que desenha em memória e grava arquivos, **sem abrir janelas**. Precisa vir **antes** de importar `pyplot`. Permite rodar em servidor, SSH ou WSL sem interface gráfica.
- **L23** — `pyplot`. O comentário `# noqa: E402` silencia o aviso dos verificadores de estilo (flake8/ruff) sobre "import fora do topo", que aqui é intencional.
- **L24** — NumPy (inclui `np.fft`).
- **L25** — `Figure` (novo), usado só como *type hint* em `_salvar_figura`.
- **L26** — `spectrogram` do SciPy (STFT).
- **L28–L29** — `SinalReconstruido` e `ManipuladorImagem`.

### 8.1 Constantes do módulo — L31–L59 *(novas)*

```python
# ----------------------------------------------------------------------
# Constantes de análise
# ----------------------------------------------------------------------
# Somado ao denominador das frações de energia para nunca dividir por zero.
EPS_ENERGIA = 1e-12
# Frequência mínima na busca do pico: ignora as componentes de baixíssima
# frequência (variações lentas da forma de onda), para que o pico reflita o
# conteúdo tonal do sinal.
FREQ_MIN_PICO_CICLO_HZ = 30.0
FREQ_MIN_PICO_SISTOLE_HZ = 40.0

# Bandas (Hz) usadas nas frações de energia.
BANDA_BAIXA = (10.0, 80.0)    # Baixas frequências
BANDA_STILL = (90.0, 170.0)   # Tom musical de Still
BANDA_VSD = (170.0, 500.0)    # Sopro de banda larga do VSD

# Visualização
DPI_FIGURAS = 160
FREQ_MAX_PLOT_HZ = 600.0
COR_PADRAO = "#1d4ed8"
COR_DIAG_CURVA = [25, 65, 210]     # Azul: pixels mantidos como curva
COR_DIAG_TEXTO = [220, 38, 38]     # Vermelho: pixels removidos como texto

# Espectrograma (STFT): janela de 160 amostras = 32 ms a 5 kHz, com 90% de
# sobreposição para um eixo de tempo suave.
STFT_NPERSEG = 160
STFT_NOVERLAP = 144
STFT_NFFT = 512
STFT_FAIXA_DINAMICA_DB = 45.0
```

| Linha | Constante | Valor | Para quê |
|---|---|---|---|
| L35 | `EPS_ENERGIA` | 1e-12 | Somado ao denominador das frações de energia (evita divisão por zero). |
| L39 | `FREQ_MIN_PICO_CICLO_HZ` | 30,0 | Piso da busca do pico no ciclo completo. |
| L40 | `FREQ_MIN_PICO_SISTOLE_HZ` | 40,0 | Piso da busca do pico na sístole. |
| L43 | `BANDA_BAIXA` | (10, 80) Hz | Componentes graves de S1/S2. |
| L44 | `BANDA_STILL` | (90, 170) Hz | Tom musical do sopro de Still. |
| L45 | `BANDA_VSD` | (170, 500) Hz | Sopro de banda larga do VSD. |
| L48 | `DPI_FIGURAS` | 160 | Resolução das figuras. |
| L49 | `FREQ_MAX_PLOT_HZ` | 600,0 | Limite do eixo de frequência nos gráficos. |
| L50 | `COR_PADRAO` | `#1d4ed8` | Cor de reserva para sinais desconhecidos. |
| L51 | `COR_DIAG_CURVA` | azul (25, 65, 210) | Pixels mantidos como curva no diagnóstico. |
| L52 | `COR_DIAG_TEXTO` | vermelho (220, 38, 38) | Pixels removidos como texto. |
| L56 | `STFT_NPERSEG` | 160 | Janela de 160 amostras = **32 ms** a 5 kHz. |
| L57 | `STFT_NOVERLAP` | 144 | Sobreposição de 144 amostras (90%), passo de 16 amostras = **3,2 ms**. |
| L58 | `STFT_NFFT` | 512 | Cada janela é completada com zeros até 512 pontos (passo de frequência ≈ **9,8 Hz**). |
| L59 | `STFT_FAIXA_DINAMICA_DB` | 45,0 | Faixa de cores do espectrograma: do máximo até 45 dB abaixo. |

As demais linhas do bloco (L31–L34, L36–L38, L42, L47, L54–L55) são comentários.

### 8.2 Função de módulo `_limitar(valor, minimo, maximo)` — L62–L64 *(nova)*

```python
def _limitar(valor: int, minimo: int, maximo: int) -> int:
    """Prende ``valor`` no intervalo ``[minimo, maximo]``."""
    return max(minimo, min(valor, maximo))
```

- **L62–L63** — Função de módulo (fora da classe), com docstring.
- **L64** — `min(valor, maximo)` corta por cima; `max(minimo, ...)` corta por baixo. Ex.: `_limitar(-3, 0, 10) = 0`, `_limitar(15, 0, 10) = 10`. Substitui as expressões `max(0, min(..., len))` repetidas na versão anterior.

### 8.3 `MetricasSinal` (TypedDict) — L67–L110 *(novo)*

```python
class MetricasSinal(TypedDict):
    """Esquema de uma entrada de ``metricas_reconstrucao.json`` (uma por sinal)."""

    # Identificação e geometria
    nome: str
    rotulo: str
    intervalo_tempo_s: list[float]
    duracao_s: float
    largura_plot_px: int
    altura_plot_px: int
    n_intervalos_grade: int
    dx_grade_px: float
    y_zero_px: float
    px_por_100pct: float
    pixels_curva: int
    pixels_textos_removidos: int
    colunas_interpoladas: list[int]
    taxa_aderencia_mascara_pct: float
    # Áudio
    fs_hz: int
    n_amostras_wav: int
    amplitude_min_pct: float
    amplitude_max_pct: float
    # Ciclo completo
    rms_ciclo_pct: float
    rms_sistole_pct: float
    zcr_ciclo_hz: float
    zcr_sistole_hz: float
    freq_pico_ciclo_hz: float
    centroide_espectral_ciclo_hz: float
    energia_ciclo_10_80hz_pct: float
    energia_ciclo_90_170hz_pct: float
    energia_ciclo_170_500hz_pct: float
    # Janela sistólica
    janela_sistole_s: list[float]
    freq_pico_sistole_hz: float
    centroide_espectral_sistole_hz: float
    energia_sistole_10_80hz_pct: float
    energia_sistole_90_170hz_pct: float
    energia_sistole_170_500hz_pct: float
    # PCM
    pcm_min: int
    pcm_max: int
    dc_offset_pcm: float
```

**Novo na refatoração.** Um `TypedDict` **não cria um tipo novo em tempo de execução**: o valor devolvido por `calcular_metricas` continua sendo um `dict` comum. A classe só **documenta** quais chaves o dicionário tem e o tipo de cada valor, o que serve de leitura e de verificação estática (mypy, editores).

- **L67–L68** — Declaração e docstring.
- **L70–L84** — Identificação e geometria (14 chaves).
- **L85–L89** — Áudio: taxa, número de amostras e faixa de amplitude.
- **L90–L99** — Medidas temporais e espectrais do ciclo (com as duas RMS e as duas ZCR).
- **L100–L106** — Medidas da janela sistólica.
- **L107–L110** — Estatísticas do PCM.

O significado de cada chave está na tabela da seção 8.10.

### 8.4 Classe `AnalisadorAudio` e dicionários — L113–L129

```python
class AnalisadorAudio:
    """Gera imagens intermediárias do pipeline, métricas quantitativas e análises espectrais."""

    # Janelas aproximadas da sístole (entre fim de S1 e início de S2) em segundos relativos ao gráfico.
    # É nesse trecho que os 3 casos diferem: silêncio (Normal), tom de 90–170 Hz
    # (Still) e sopro de banda larga (VSD).
    JANELA_SISTOLE_S = {
        "normal": (0.160, 0.355),
        "still": (0.165, 0.345),
        "vsd": (0.115, 0.355),
    }

    CORES_SINAIS = {
        "normal": "#1d4ed8",
        "still": "#0f766e",
        "vsd": "#b91c1c",
    }
```

- **L113–L114** — Declaração e docstring.
- **L116–L118** — Comentário (ampliado na refatoração) explicando por que a sístole importa.
- **L119–L123** — `JANELA_SISTOLE_S`: intervalo da **sístole** (entre o fim de S1 e o início de S2), em segundos **relativos ao início do trecho de 0,5 s**, para cada sinal. Os valores foram definidos por inspeção visual das formas de onda.
- **L125–L129** — `CORES_SINAIS`: uma cor fixa por sinal (azul, verde-azulado, vermelho), usada em todas as figuras.

### 8.5 `_espectro_fft(sinal, fs)` — L131–L161

```python
    # ==================================================================
    # Utilitários de processamento de sinal
    # ==================================================================
    @staticmethod
    def _espectro_fft(sinal: np.ndarray, fs: float) -> tuple[np.ndarray, np.ndarray]:
        """Espectro de amplitude unilateral com janela de Hann.

        Normalizado para que uma senoide de amplitude A apareça com pico ≈ A
        (e um nível DC de valor A apareça como A no bin 0), independente do
        tamanho do sinal.

        Returns:
            ``(frequencias_hz, magnitude)``. Arrays vazios se o sinal for vazio.
        """
        n = len(sinal)
        if n == 0:
            return np.array([], dtype=np.float64), np.array([], dtype=np.float64)
        janela = np.hanning(n)
        soma_janela = float(np.sum(janela))
        freqs = np.fft.rfftfreq(n, d=1.0 / fs)
        # np.hanning(1) == [0]: janela degenerada, sem energia.
        if soma_janela <= 0.0:
            return freqs, np.zeros_like(freqs)
        # Fator 2: a rfft guarda só metade do espectro; dividir pela soma da
        # janela compensa a atenuação que ela introduz.
        espectro = np.abs(np.fft.rfft(sinal * janela)) * (2.0 / soma_janela)
        # Bins DC (k=0) e Nyquist (quando n é par) não têm par conjugado -> metade do ganho.
        espectro[0] *= 0.5
        if n % 2 == 0:
            espectro[-1] *= 0.5
        return freqs, espectro
```

Espectro de **amplitude** unilateral, calibrado: uma senoide de amplitude `A` aparece com pico ≈ `A`.

- **L131–L133** — Comentário de seção ("Utilitários de processamento de sinal").
- **L134–L135** — Estático; recebe o sinal 1D e a taxa de amostragem.
- **L136–L144** — Docstring: a normalização garante pico ≈ A independentemente do tamanho do sinal.
- **L145** — Número de amostras.
- **L146–L147** — Sinal vazio: vetores vazios.
- **L148** — **Janela de Hann**, $w[n] = 0{,}5 - 0{,}5\cos(2\pi n/(N-1))$: atenua as bordas e reduz o **vazamento espectral**.
- **L149** — Soma dos pesos da janela (variável renomeada de `soma_j` para `soma_janela`).
- **L150** — Frequências de cada *bin*: `0, fs/N, ..., fs/2`. Com N = 2.500 e fs = 5.000, a resolução é **2 Hz**.
- **L151** — Comentário. **Atenção: o exemplo está errado.** `np.hanning(1)` vale `[1.]` (soma 1), não `[0]`. A janela com soma zero é `np.hanning(2) == [0., 0.]`. O código não é afetado, porque testa a soma e não o tamanho.
- **L152–L153** — Janela de soma zero → espectro zero (evita divisão por zero).
- **L154–L155** — Comentário: o fator 2 e a divisão pela soma.
- **L156** — `np.fft.rfft` calcula a FFT de sinal **real** (só frequências ≥ 0); `np.abs` dá a magnitude. Multiplicar por `2/soma_janela` corrige a atenuação da janela e soma a metade negativa (simétrica) do espectro.
- **L157** — Comentário.
- **L158** — Bin **DC** não tem par simétrico: divide por 2.
- **L159–L160** — Com N par, o bin de **Nyquist** também não tem: divide por 2.
- **L161** — Devolve `(freqs, espectro)`.

Teste em `testar_requisito2.py`: para `0,5 + 0,3·cos(πn)`, o espectro dá exatamente 0,5 (DC) e 0,3 (Nyquist).

### 8.6 `_contar_cruzamentos_zero(sinal)` — L163–L173

```python
    @staticmethod
    def _contar_cruzamentos_zero(sinal: np.ndarray) -> int:
        """Conta trocas reais de sinal, ignorando amostras exatamente iguais a zero.

        Ex.: ``[-1, 0, -1]`` não cruza zero (só encosta), então retorna 0.
        """
        nao_zero = np.asarray(sinal, dtype=np.float64)
        nao_zero = nao_zero[nao_zero != 0.0]
        if len(nao_zero) < 2:
            return 0
        return int(np.sum(np.diff(np.signbit(nao_zero))))
```

- **L163–L168** — Assinatura e docstring com exemplo.
- **L169** — Converte para `float64`.
- **L170** — Remove amostras **exatamente zero** (para que "encostar" no zero não conte).
- **L171–L172** — Com menos de 2 amostras não há cruzamento.
- **L173** — `np.signbit` dá `True` para negativos; `np.diff` sobre booleanos dá `True` onde o valor muda; a soma conta as trocas.

### 8.7 `_freq_pico(freqs, mag, f_min)` — L175–L190

```python
    @staticmethod
    def _freq_pico(freqs: np.ndarray, mag: np.ndarray, f_min: float) -> float:
        """Frequência de maior magnitude a partir de ``f_min``; 0.0 se não houver energia."""
        if len(freqs) == 0:
            return 0.0
        acima_do_minimo = freqs >= f_min
        if not np.any(acima_do_minimo):
            return 0.0

        freqs_candidatas = freqs[acima_do_minimo]
        mag_candidatas = mag[acima_do_minimo]
        if float(np.max(mag_candidatas)) <= 1e-12:
            return 0.0  # Espectro todo nulo: não há pico de verdade.

        indice_do_pico = int(np.argmax(mag_candidatas))
        return float(freqs_candidatas[indice_do_pico])
```

Reescrita em passos nomeados (antes era uma linha densa).

- **L175–L177** — Assinatura e docstring.
- **L178–L179** — Espectro vazio → 0.
- **L180** — Máscara das frequências ≥ `f_min` (ignora DC e variações lentas).
- **L181–L182** — Nenhuma frequência válida → 0. Antes, este teste e o da L186 estavam juntos.
- **L184–L185** — Frequências e magnitudes candidatas.
- **L186–L187** — Espectro todo nulo → 0.
- **L189** — Posição do máximo entre as candidatas.
- **L190** — Frequência correspondente.

### 8.8 `_centroide_espectral`, `_rms_pct`, `_zcr_hz` e `_fracao_banda` — L192–L225 *(novos)*

```python
    @staticmethod
    def _centroide_espectral(freqs: np.ndarray, energia: np.ndarray, energia_total: float) -> float:
        """Média das frequências ponderada pela energia (o "centro de massa" do espectro)."""
        if len(freqs) == 0:
            return 0.0
        return float(np.sum(freqs * energia) / energia_total)

    @staticmethod
    def _rms_pct(sinal: np.ndarray) -> float:
        """Valor RMS (raiz da média dos quadrados) em % do fundo de escala; 0.0 se vazio."""
        if len(sinal) == 0:
            return 0.0
        return float(np.sqrt(np.mean(sinal**2)) * 100.0)

    @classmethod
    def _zcr_hz(cls, sinal: np.ndarray, duracao_s: float) -> float:
        """Taxa de cruzamentos por zero, em Hz.

        Uma senoide de f Hz cruza o zero 2f vezes por segundo, daí a divisão por 2.
        """
        if duracao_s <= 0.0:
            return 0.0
        return float(cls._contar_cruzamentos_zero(sinal) / (2.0 * duracao_s))

    @staticmethod
    def _fracao_banda(
        freqs: np.ndarray, energia: np.ndarray, banda: tuple[float, float], energia_total: float
    ) -> float:
        """Percentual da energia total contida em ``[f_min, f_max)``."""
        if len(freqs) == 0:
            return 0.0
        f_min, f_max = banda
        mascara = (freqs >= f_min) & (freqs < f_max)
        return float(np.sum(energia[mascara]) / energia_total * 100.0)
```

Quatro cálculos que antes estavam embutidos em `calcular_metricas` e agora são métodos próprios.

**`_centroide_espectral` (L192–L197)**

- **L192–L194** — Assinatura e docstring.
- **L195–L196** — Espectro vazio → 0.
- **L197** — $\bar f = \sum f \cdot E(f) / E_{\text{total}}$, o "centro de massa" do espectro. Quanto mais alto, mais agudo ou áspero é o som.

**`_rms_pct` (L199–L204)**

- **L199–L201** — Assinatura e docstring.
- **L202–L203** — Vazio → 0.
- **L204** — $\text{RMS} = \sqrt{\overline{x^2}}$, multiplicado por 100 (em %). Mede a "intensidade" do sinal.

**`_zcr_hz` (L206–L214)**

- **L206–L207** — Método **de classe** (chama `cls._contar_cruzamentos_zero`).
- **L208–L211** — Docstring: uma senoide de `f` Hz cruza o zero `2f` vezes por segundo.
- **L212–L213** — Duração ≤ 0 → 0.
- **L214** — ZCR = cruzamentos ÷ (2 × duração), em Hz: um estimador simples da frequência dominante.

**`_fracao_banda` (L216–L225)**

- **L216–L219** — Assinatura (a banda vem como tupla `(f_min, f_max)`).
- **L220** — Docstring.
- **L221–L222** — Vazio → 0.
- **L223** — Desempacota a banda.
- **L224** — Máscara das frequências em `[f_min, f_max)`.
- **L225** — Energia da banda ÷ energia total × 100. Antes, era uma função aninhada dentro de `calcular_metricas`.

### 8.9 `_janela_sistole` e `_recortar_sistole` — L227–L248 *(novos)*

```python
    def _janela_sistole(self, resultado: SinalReconstruido) -> tuple[float, float]:
        """Janela sistólica ``(t0, t1)`` em s; sinais desconhecidos usam o trecho inteiro."""
        return self.JANELA_SISTOLE_S.get(resultado.roi.nome, (0.0, resultado.roi.duracao_s))

    def _recortar_sistole(self, resultado: SinalReconstruido) -> np.ndarray:
        """Trecho de ``sinal_5khz_fisico`` dentro da janela sistólica.

        Os índices são limitados a ``[0, len(sinal)]`` e o fim nunca fica antes
        do início, então uma janela fora do sinal devolve um array vazio em vez
        de quebrar.
        """
        sinal = resultado.sinal_5khz_fisico
        fs = resultado.fs
        t_inicio, t_fim = self._janela_sistole(resultado)

        # Segundos -> índice de amostra (amostra n acontece em n / fs segundos).
        amostra_inicio = int(round(t_inicio * fs))
        amostra_fim = int(round(t_fim * fs))

        inicio = _limitar(amostra_inicio, 0, len(sinal))
        fim = _limitar(amostra_fim, inicio, len(sinal))
        return sinal[inicio:fim]
```

Antes, o recorte da sístole aparecia **duas vezes** (em `calcular_metricas` e na figura de FFT). Agora fica num lugar só.

**`_janela_sistole` (L227–L229)**

- **L227–L228** — Assinatura e docstring.
- **L229** — `.get(nome, padrão)` devolve a janela do sinal ou, para nomes desconhecidos (ex.: sinais sintéticos dos testes), o trecho inteiro `(0, duração)`.

**`_recortar_sistole` (L231–L248)**

- **L231–L237** — Assinatura e docstring: índices limitados, e uma janela fora do sinal dá array vazio em vez de erro.
- **L238–L239** — Atalhos para o sinal e a taxa.
- **L240** — Início e fim da janela em segundos.
- **L242** — Comentário: a amostra `n` acontece em `n/fs` s.
- **L243–L244** — Segundos → índice de amostra (`t × fs`, arredondado).
- **L246** — Início limitado a `[0, len]`.
- **L247** — Fim limitado a `[inicio, len]` (nunca antes do início).
- **L248** — Devolve o trecho.

### 8.10 `calcular_metricas(self, resultado)` — L250–L329

```python
    # ==================================================================
    # Métricas
    # ==================================================================
    def calcular_metricas(self, resultado: SinalReconstruido) -> MetricasSinal:
        """Calcula métricas temporais e espectrais do ciclo completo e da janela sistólica.

        - RMS: intensidade média (em % do fundo de escala do gráfico).
        - ZCR (taxa de cruzamentos por zero, em Hz): estimativa grosseira da
          frequência dominante; sopros elevam a ZCR.
        - Pico e centroide espectral: onde está a energia no eixo de frequência.
        - Frações de energia por banda: assinatura de cada patologia.
        """
        roi = resultado.roi
        fs = resultado.fs
        sinal = resultado.sinal_5khz_fisico

        # --- Ciclo completo ---------------------------------------------
        freqs_ciclo, mag_ciclo = self._espectro_fft(sinal, fs)
        energia_ciclo = mag_ciclo**2
        energia_total_ciclo = float(np.sum(energia_ciclo)) + EPS_ENERGIA
        duracao_ciclo_s = max(float(roi.duracao_s), 1e-12)

        # --- Sístole isolada (onde ocorrem o silêncio Normal, o sopro de Still e o sopro VSD) ---
        janela_sistole = self._janela_sistole(resultado)
        sistole = self._recortar_sistole(resultado)
        duracao_sistole_s = len(sistole) / float(fs)
        freqs_sistole, mag_sistole = self._espectro_fft(sistole, fs)
        energia_sistole = mag_sistole**2
        energia_total_sistole = float(np.sum(energia_sistole)) + EPS_ENERGIA

        def pct_banda_ciclo(banda: tuple[float, float]) -> float:
            return round(self._fracao_banda(freqs_ciclo, energia_ciclo, banda, energia_total_ciclo), 2)

        def pct_banda_sistole(banda: tuple[float, float]) -> float:
            return round(self._fracao_banda(freqs_sistole, energia_sistole, banda, energia_total_sistole), 2)

        freq_pico_ciclo = self._freq_pico(freqs_ciclo, mag_ciclo, FREQ_MIN_PICO_CICLO_HZ)
        freq_pico_sistole = self._freq_pico(freqs_sistole, mag_sistole, FREQ_MIN_PICO_SISTOLE_HZ)
        centroide_ciclo = self._centroide_espectral(freqs_ciclo, energia_ciclo, energia_total_ciclo)
        centroide_sistole = self._centroide_espectral(freqs_sistole, energia_sistole, energia_total_sistole)
```

**Cálculos (L250–L289)**

- **L250–L252** — Comentário de seção ("Métricas").
- **L253** — Devolve um `MetricasSinal`.
- **L254–L261** — Docstring: o que cada família de métrica mede.
- **L262–L264** — Atalhos: ROI, taxa e sinal físico a 5 kHz (antes da normalização de pico, o que permite comparar amplitudes entre os 3 sinais).
- **L266** — Comentário: ciclo completo.
- **L267** — Espectro do ciclo (0,5 s).
- **L268** — Energia por bin = magnitude² (Parseval).
- **L269** — Energia total + `EPS_ENERGIA`.
- **L270** — Duração do ciclo (com piso, para nunca dividir por zero).
- **L272** — Comentário: sístole.
- **L273** — Janela sistólica (para registrar no JSON).
- **L274** — Recorte da sístole.
- **L275** — Duração real do recorte.
- **L276** — Espectro só da sístole.
- **L277–L278** — Energia por bin e total da sístole.
- **L280–L284** — **Duas funções aninhadas** (*closures*): enxergam as variáveis locais do ciclo ou da sístole e só recebem a banda. Assim, cada chave do dicionário fica com uma chamada curta, como `pct_banda_ciclo(BANDA_STILL)`.
- **L286** — Frequência de pico do ciclo (acima de 30 Hz).
- **L287** — Frequência de pico da sístole (acima de 40 Hz).
- **L288** — Centroide espectral do ciclo.
- **L289** — Centroide espectral da sístole.

```python
        # A ordem das chaves define a ordem no JSON.
        return {
            "nome": roi.nome,
            "rotulo": roi.rotulo,
            "intervalo_tempo_s": [roi.t_inicio, roi.t_fim],
            "duracao_s": round(roi.duracao_s, 4),
            "largura_plot_px": int(roi.roi_plot.shape[1]),
            "altura_plot_px": int(roi.roi_plot.shape[0]),
            "n_intervalos_grade": int(roi.n_intervalos_tempo),
            "dx_grade_px": round(roi.dx_grade, 2),
            "y_zero_px": round(roi.y_zero, 2),
            "px_por_100pct": round(roi.px_por_100pct, 2),
            "pixels_curva": int(roi.mascara_curva.sum()),
            "pixels_textos_removidos": int(roi.mascara_textos_removidos.sum()),
            "colunas_interpoladas": [int(c) for c in resultado.colunas_interpoladas],
            "taxa_aderencia_mascara_pct": round(resultado.taxa_aderencia_mascara * 100.0, 2),
            "fs_hz": int(fs),
            "n_amostras_wav": int(len(resultado.pcm_int16)),
            "amplitude_min_pct": round(float(resultado.sinal_percentual.min() * 100.0), 2),
            "amplitude_max_pct": round(float(resultado.sinal_percentual.max() * 100.0), 2),
            "rms_ciclo_pct": round(self._rms_pct(sinal), 2),
            "rms_sistole_pct": round(self._rms_pct(sistole), 2),
            "zcr_ciclo_hz": round(self._zcr_hz(sinal, duracao_ciclo_s), 1),
            "zcr_sistole_hz": round(self._zcr_hz(sistole, duracao_sistole_s), 1),
            "freq_pico_ciclo_hz": round(freq_pico_ciclo, 1),
            "centroide_espectral_ciclo_hz": round(centroide_ciclo, 1),
            "energia_ciclo_10_80hz_pct": pct_banda_ciclo(BANDA_BAIXA),
            "energia_ciclo_90_170hz_pct": pct_banda_ciclo(BANDA_STILL),
            "energia_ciclo_170_500hz_pct": pct_banda_ciclo(BANDA_VSD),
            "janela_sistole_s": list(janela_sistole),
            "freq_pico_sistole_hz": round(freq_pico_sistole, 1),
            "centroide_espectral_sistole_hz": round(centroide_sistole, 1),
            "energia_sistole_10_80hz_pct": pct_banda_sistole(BANDA_BAIXA),
            "energia_sistole_90_170hz_pct": pct_banda_sistole(BANDA_STILL),
            "energia_sistole_170_500hz_pct": pct_banda_sistole(BANDA_VSD),
            "pcm_min": int(resultado.pcm_int16.min()),
            "pcm_max": int(resultado.pcm_int16.max()),
            "dc_offset_pcm": round(float(np.mean(resultado.pcm_int16)), 4),
        }
```

**Dicionário de saída (L291–L329).** Todos os valores são convertidos para tipos nativos do Python (`int(...)`, `float(...)`, `round(...)`, `list(...)`), porque o `json` não serializa tipos NumPy como `np.int64`.

- **L291** — Comentário: a ordem das chaves é a ordem no JSON (desde o Python 3.7, dicionários preservam a ordem de inserção).

| Linhas | Chave(s) | Significado |
|---|---|---|
| L293–L296 | `nome`, `rotulo`, `intervalo_tempo_s`, `duracao_s` | Identificação e intervalo original. |
| L297–L298 | `largura_plot_px`, `altura_plot_px` | Dimensões da área útil. |
| L299–L302 | `n_intervalos_grade`, `dx_grade_px`, `y_zero_px`, `px_por_100pct` | Calibração geométrica. |
| L303–L304 | `pixels_curva`, `pixels_textos_removidos` | Tamanho das máscaras. |
| L305 | `colunas_interpoladas` | Colunas preenchidas por interpolação. |
| L306 | `taxa_aderencia_mascara_pct` | Aderência em %. |
| L307–L308 | `fs_hz`, `n_amostras_wav` | 5000 e 2500. |
| L309–L310 | `amplitude_min_pct`, `amplitude_max_pct` | Faixa do sinal na escala do gráfico. |
| L311–L312 | `rms_ciclo_pct`, `rms_sistole_pct` | Intensidade RMS (via `_rms_pct`). |
| L313–L314 | `zcr_ciclo_hz`, `zcr_sistole_hz` | Cruzamentos por zero (via `_zcr_hz`). |
| L315–L316 | `freq_pico_ciclo_hz`, `centroide_espectral_ciclo_hz` | Frequência dominante e centroide do ciclo. |
| L317–L319 | `energia_ciclo_*_pct` | % da energia do ciclo nas bandas baixa, Still e VSD. |
| L320 | `janela_sistole_s` | Janela usada (a tupla vira lista para o JSON). |
| L321–L322 | `freq_pico_sistole_hz`, `centroide_espectral_sistole_hz` | O mesmo para a sístole. |
| L323–L325 | `energia_sistole_*_pct` | % da energia sistólica por banda. |
| L326–L328 | `pcm_min`, `pcm_max`, `dc_offset_pcm` | Extremos e média do PCM (média ≈ 0 confirma ausência de DC). |

### 8.11 `_cor`, `_imagem_diagnostico_textos` e `_salvar_figura` — L331–L352 *(novos)*

```python
    # ==================================================================
    # Utilitários de visualização
    # ==================================================================
    def _cor(self, nome: str) -> str:
        """Cor fixa de cada sinal, para ser reconhecível em todas as figuras."""
        return self.CORES_SINAIS.get(nome, COR_PADRAO)

    @staticmethod
    def _imagem_diagnostico_textos(resultado: SinalReconstruido) -> np.ndarray:
        """RGB branco com a curva mantida em azul e os textos removidos em vermelho."""
        roi = resultado.roi
        diag_rgb = np.full_like(roi.roi_plot, 255, dtype=np.uint8)
        diag_rgb[roi.mascara_curva] = COR_DIAG_CURVA
        diag_rgb[roi.mascara_textos_removidos] = COR_DIAG_TEXTO
        return diag_rgb

    @staticmethod
    def _salvar_figura(fig: Figure, caminho: str | Path) -> None:
        """Grava a figura (criando a pasta) e libera a memória do matplotlib."""
        Path(caminho).parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(caminho, dpi=DPI_FIGURAS)
        plt.close(fig)
```

Três auxiliares que eliminam código repetido nas funções de figura.

- **L331–L333** — Comentário de seção.
- **L334–L336** — `_cor`: cor do sinal, ou `COR_PADRAO` se o nome não estiver no dicionário. Antes, `self.CORES_SINAIS.get(nome, "#1d4ed8")` aparecia em 4 lugares.
- **L338–L345** — `_imagem_diagnostico_textos`: monta a imagem de diagnóstico (antes duplicada em `salvar_intermediarias` e em `_plotar_pipeline_sinal`):
  - **L341** — atalho para a ROI;
  - **L342** — tela branca do tamanho da ROI;
  - **L343** — pinta de azul os pixels da curva (indexação booleana);
  - **L344** — pinta de vermelho os textos removidos;
  - **L345** — devolve a imagem.
- **L347–L352** — `_salvar_figura`: substitui as linhas "cria pasta + `savefig` + `close`" que se repetiam ao fim de cada figura:
  - **L350** — cria a pasta;
  - **L351** — grava a `DPI_FIGURAS` (160);
  - **L352** — `plt.close` libera a memória. Sem isso, o Matplotlib acumularia figuras abertas e emitiria avisos.

### 8.12 `salvar_intermediarias(self, resultado, dir_saida)` — L354–L389

```python
    # ==================================================================
    # Figuras por sinal (intermediárias)
    # ==================================================================
    def salvar_intermediarias(self, resultado: SinalReconstruido, dir_saida: str | Path) -> Path:
        """Salva as imagens de cada etapa de um sinal em ``intermediarias/<nome>/``.

        Returns:
            A pasta criada.
        """
        roi = resultado.roi
        pasta = Path(dir_saida) / "intermediarias" / roi.nome
        pasta.mkdir(parents=True, exist_ok=True)

        # Etapa 1: ROI original do painel e área útil do gráfico.
        ManipuladorImagem.salvar(roi.roi_painel, pasta / "01_roi_painel.png", modo="clip")
        ManipuladorImagem.salvar(roi.roi_plot, pasta / "02_roi_plot.png", modo="clip")

        # Etapa 2a: remoção de grade e eixos por proeminência azul (textos azuis ainda visíveis).
        ManipuladorImagem.salvar(roi.mapa_azul, pasta / "03_sem_grid_eixos.png", modo="abs_norm")

        # Etapa 2b: diagnóstico visual da remoção de textos (curva em azul, textos removidos em vermelho).
        ManipuladorImagem.salvar(
            self._imagem_diagnostico_textos(resultado), pasta / "04_mascara_curva_vs_textos.png", modo="clip"
        )

        # Etapa 2c: mapa limpo da curva (sem grade, eixos nem rótulos).
        ManipuladorImagem.salvar(roi.mapa_curva_limpa, pasta / "05_curva_limpa.png", modo="abs_norm")

        # Etapa 3: filtros espaciais do Requisito 1 sobre a curva limpa.
        ManipuladorImagem.salvar(resultado.mapa_suavizado, pasta / "06_gaussiano_req1.png", modo="abs_norm")
        ManipuladorImagem.salvar(resultado.sobel_magnitude, pasta / "07_sobel_magnitude_req1.png", modo="abs_norm")
        ManipuladorImagem.salvar(resultado.laplaciano, pasta / "08_laplaciano_req1.png", modo="abs_norm")

        # Etapa 4: sobreposição da curva 1D extraída sobre a ROI original + figura resumo do pipeline.
        self._plotar_pipeline_sinal(resultado, pasta / "09_pipeline_completo.png")
        return pasta
```

Grava as **9 imagens passo a passo** de um sinal.

- **L354–L356** — Comentário de seção.
- **L357–L362** — Assinatura e docstring.
- **L363** — Atalho para a ROI.
- **L364** — Pasta `intermediarias/<nome>/` (o operador `/` de `Path` concatena caminhos).
- **L365** — Cria a pasta.
- **L367–L369** — `01_roi_painel.png` e `02_roi_plot.png` (RGB, modo `clip`).
- **L371–L372** — `03_sem_grid_eixos.png`: proeminência azul (`abs_norm`). Grade e eixos somem; textos ainda aparecem.
- **L374–L377** — `04_mascara_curva_vs_textos.png`, feita com o auxiliar novo.
- **L379–L380** — `05_curva_limpa.png`: só a curva.
- **L382–L385** — `06`, `07` e `08`: Gaussiano, magnitude de Sobel e Laplaciano (Requisito 1), em `abs_norm`.
- **L387–L388** — `09_pipeline_completo.png` (próxima seção).
- **L389** — Devolve a pasta.

### 8.13 `_plotar_pipeline_sinal(self, res, caminho)` — L391–L445

```python
    def _plotar_pipeline_sinal(self, res: SinalReconstruido, caminho: str | Path) -> None:
        """Figura-resumo com 6 painéis empilhados, um por etapa do pipeline."""
        roi = res.roi
        fig, axes = plt.subplots(6, 1, figsize=(11, 13), constrained_layout=True)
        fig.suptitle(
            f"Pipeline Automatizado — {roi.rotulo} ({roi.t_inicio:.3f}–{roi.t_fim:.3f} s)",
            fontsize=13,
            fontweight="bold",
        )
        ax_roi, ax_azul, ax_textos, ax_sobel, ax_sobreposicao, ax_sinal = axes

        # 1. ROI recortada + linha de zero calibrada.
        ax_roi.imshow(roi.roi_plot)
        ax_roi.axhline(roi.y_zero, color="lime", lw=0.8, ls="--", alpha=0.8, label="y = 0 detectado")
        ax_roi.set_title("1. ROI segmentada automaticamente (com linha y = 0 calibrada)")
        ax_roi.legend(loc="upper right", fontsize=8)
        ax_roi.axis("off")

        # 2. Remoção de grade e eixos (proeminência azul).
        ax_azul.imshow(roi.mapa_azul, cmap="magma")
        ax_azul.set_title("2. Remoção de grade e eixos (proeminência azul — textos azuis ainda presentes)")
        ax_azul.axis("off")

        # 3. Remoção de textos azuis (componentes conexos).
        ax_textos.imshow(self._imagem_diagnostico_textos(res))
        ax_textos.set_title("3. Remoção de textos/rótulos por componentes conexos (azul = curva, vermelho = removido)")
        ax_textos.axis("off")

        # 4. Filtragem espacial do Requisito 1 (Gaussiano + Sobel).
        ax_sobel.imshow(res.sobel_magnitude, cmap="inferno")
        ax_sobel.set_title("4. Filtragem espacial do Requisito 1 (Gaussiano 3×3 + Magnitude de Sobel)")
        ax_sobel.axis("off")
```

Figura vertical com 6 painéis, a jornada completa de um sinal.

- **L391–L393** — Assinatura, docstring e atalho.
- **L394** — **6 linhas × 1 coluna** de eixos, 11 × 13 polegadas. `constrained_layout=True` ajusta os espaçamentos automaticamente.
- **L395–L399** — Título geral com rótulo e intervalo (`:.3f` = 3 casas).
- **L400** — **Novo:** desempacota os 6 eixos em variáveis com nome (`ax_roi`, `ax_azul`...), em vez de `axes[0]`, `axes[1]`...
- **L402–L407** — **Painel 1:** ROI original com uma linha tracejada verde-limão (`axhline`, `ls="--"`) em `y_zero`; legenda; eixos ocultos (`axis("off")`).
- **L409–L412** — **Painel 2:** proeminência azul com o mapa de cores `magma`.
- **L414–L417** — **Painel 3:** imagem de diagnóstico azul/vermelho (auxiliar novo).
- **L419–L422** — **Painel 4:** magnitude de Sobel com o mapa `inferno`.

```python
        # 5. Sobreposição da curva 1D extraída sobre a ROI original.
        xs = np.arange(roi.roi_plot.shape[1])
        ax_sobreposicao.imshow(roi.roi_plot)
        ax_sobreposicao.plot(xs, res.y_extraido, color="#ef4444", lw=1.1, label="Curva 1D extraída")
        ax_sobreposicao.set_title(
            f"5. Validação visual: sobreposição da curva extraída (aderência à máscara: {res.taxa_aderencia_mascara * 100:.1f}%)"
        )
        ax_sobreposicao.legend(loc="upper right", fontsize=8)
        ax_sobreposicao.axis("off")

        # 6. Sinal 1D reamostrado, no tempo absoluto do áudio original.
        t_abs = roi.t_inicio + res.t_audio
        ax_sinal.plot(t_abs, res.sinal_5khz_fisico * 100.0, color=self._cor(roi.nome), lw=1.0)
        ax_sinal.axhline(0.0, color="#64748b", lw=0.7, ls=":")
        ax_sinal.set_xlim(roi.t_inicio, roi.t_fim)
        ax_sinal.set_ylim(-100, 100)
        ax_sinal.set_xlabel("Tempo (s)")
        ax_sinal.set_ylabel("Amplitude (%)")
        ax_sinal.set_title(f"6. Sinal reconstruído e reamostrado ({res.fs} Hz, {len(res.pcm_int16)} amostras, 16 bits PCM)")
        ax_sinal.grid(True, alpha=0.3)

        self._salvar_figura(fig, caminho)
```

- **L424–L432** — **Painel 5:** sobre a ROI original, a curva `y_extraido` em vermelho (um `y` por coluna `x`). É a principal validação visual: a linha vermelha deve seguir o traço azul. O título mostra a aderência.
- **L434–L443** — **Painel 6:** o sinal reamostrado:
  - **L435** — tempo absoluto (ex.: 5,665 a 6,165 s);
  - **L436** — plota em %, com a cor do sinal;
  - **L437** — linha pontilhada no zero;
  - **L438–L439** — limites (tempo do trecho; −100% a +100%);
  - **L440–L442** — rótulos e título;
  - **L443** — grade leve.
- **L445** — Grava e fecha (auxiliar novo).

### 8.14 `salvar_visao_geral_segmentacao(...)` — L447–L471

```python
    # ==================================================================
    # Figuras comparativas (os 3 sinais juntos)
    # ==================================================================
    def salvar_visao_geral_segmentacao(
        self, imagem_rgb: np.ndarray, resultados: list[SinalReconstruido], caminho: str | Path
    ) -> None:
        """Mostra Figure1.png original com as 3 ROIs detectadas automaticamente destacadas."""
        fig, ax = plt.subplots(figsize=(7.5, 9.2), constrained_layout=True)
        ax.imshow(imagem_rgb)
        for res in resultados:
            y0, y1, x0, x1 = res.roi.bbox_plot
            cor = self._cor(res.roi.nome)
            ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, edgecolor=cor, lw=2.2))
            ax.text(
                x0 + 6,
                y0 + 16,
                f"{res.roi.rotulo} [{x1 - x0 + 1}×{y1 - y0 + 1} px | {res.roi.duracao_s:.3f} s]",
                color="white",
                fontsize=8.5,
                fontweight="bold",
                bbox=dict(facecolor=cor, edgecolor="none", alpha=0.85, pad=2.5),
            )
        ax.set_title("Segmentação Automática das ROIs em Figure1.png (legenda inferior descartada)")
        ax.axis("off")
        self._salvar_figura(fig, caminho)
```

Gera `01_segmentacao_rois.png`, a prova visual da Etapa 1.

- **L447–L449** — Comentário de seção ("os 3 sinais juntos").
- **L450–L453** — Assinatura e docstring.
- **L454** — Figura com um eixo, em retrato.
- **L455** — Desenha a imagem original.
- **L456** — Para cada sinal:
- **L457** — caixa global `(y0, y1, x0, x1)`;
- **L458** — cor do sinal;
- **L459** — adiciona um retângulo sem preenchimento (o Matplotlib espera canto `(x, y)`, largura e altura). Antes, eram duas linhas (`rect = ...` e `add_patch(rect)`);
- **L460–L468** — rótulo em letras brancas sobre fundo da cor do sinal (ex.: `(a) Normal [668×225 px | 0.500 s]`). O `+ 1` nas dimensões existe porque `x1` e `y1` são inclusivos.
- **L469–L470** — Título e eixos ocultos.
- **L471** — Grava e fecha.

### 8.15 `salvar_comparativo_formas_onda(...)` — L473–L499

```python
    def salvar_comparativo_formas_onda(self, resultados: list[SinalReconstruido], caminho: str | Path) -> None:
        """Formas de onda reconstruídas, uma por linha, com a janela sistólica destacada."""
        fig, axes = plt.subplots(3, 1, figsize=(11, 7.5), sharex=True, constrained_layout=True)
        fig.suptitle(
            "Comparativo das Formas de Onda Reconstruídas (fs = 5.000 Hz, 2.500 amostras)",
            fontsize=13,
            fontweight="bold",
        )

        for ax, res in zip(axes, resultados):
            cor = self._cor(res.roi.nome)
            t0, t1 = self._janela_sistole(res)
            ax.axvspan(t0, t1, color=cor, alpha=0.09, label=f"Janela sistólica ({t0:.3f}–{t1:.3f} s)")
            ax.plot(res.t_audio, res.sinal_5khz_fisico * 100.0, color=cor, lw=1.0)
            ax.axhline(0.0, color="#64748b", lw=0.7, ls=":")
            ax.set_ylim(-100, 100)
            ax.set_ylabel("Amplitude (%)")
            ax.set_title(
                f"{res.roi.rotulo} — Trecho original [{res.roi.t_inicio:.3f}, {res.roi.t_fim:.3f}] s | "
                f"Pico: [{res.sinal_percentual.min()*100:.1f}%, {res.sinal_percentual.max()*100:.1f}%]"
            )
            ax.grid(True, alpha=0.3)
            ax.legend(loc="upper right", fontsize=8.5)

        axes[-1].set_xlabel("Tempo relativo no trecho extraído (s)")
        axes[-1].set_xlim(0.0, max(r.roi.duracao_s for r in resultados))
        self._salvar_figura(fig, caminho)
```

Gera `02_comparativo_formas_onda.png`: as 3 formas de onda **na mesma escala**.

- **L473–L474** — Assinatura e docstring.
- **L475** — 3 eixos empilhados que **compartilham o eixo x** (`sharex=True`).
- **L476–L480** — Título geral.
- **L482** — Emparelha cada eixo com um sinal.
- **L483** — Cor (auxiliar novo).
- **L484** — Janela sistólica (auxiliar novo).
- **L485** — `axvspan` sombreia a faixa da sístole.
- **L486** — Sinal em %.
- **L487** — Linha do zero.
- **L488–L489** — Escala fixa de −100% a +100% (a mesma nos três) e rótulo.
- **L490–L493** — Título com intervalo e faixa de amplitude (duas *f-strings* adjacentes, que o Python concatena).
- **L494–L495** — Grade e legenda.
- **L497** — Rótulo do eixo x só no último gráfico.
- **L498** — Eixo x de 0 à maior duração.
- **L499** — Grava e fecha.

### 8.16 `salvar_analise_espectral(...)` — L501–L506

```python
    def salvar_analise_espectral(
        self, resultados: list[SinalReconstruido], caminho_fft: str | Path, caminho_spec: str | Path
    ) -> None:
        """Gera os comparativos de FFT (ciclo completo × sístole) e os espectrogramas STFT."""
        self._salvar_comparativo_fft(resultados, caminho_fft)
        self._salvar_espectrogramas(resultados, caminho_spec)
```

Na versão anterior, esta função tinha 64 linhas e desenhava as duas figuras. Agora só delega.

- **L501–L504** — Assinatura (mantida, para não quebrar quem chama) e docstring.
- **L505** — Figura de FFT.
- **L506** — Figura de espectrogramas.

### 8.17 `_salvar_comparativo_fft(self, resultados, caminho)` — L508–L535 *(novo, extraído)*

```python
    def _salvar_comparativo_fft(self, resultados: list[SinalReconstruido], caminho: str | Path) -> None:
        """FFT lado a lado: ciclo completo (esquerda) e só a sístole (direita)."""
        fig, (ax_ciclo, ax_sistole) = plt.subplots(1, 2, figsize=(12.5, 4.8), constrained_layout=True)
        fig.suptitle("Análise Espectral (FFT) dos Sinais Reconstruídos (fs = 5.000 Hz)", fontsize=13, fontweight="bold")

        # Faixas de referência do artigo, desenhadas antes das curvas (ficam ao fundo).
        for ax in (ax_ciclo, ax_sistole):
            ax.axvspan(*BANDA_STILL, color="#0f766e", alpha=0.10, label="Faixa Still (90–170 Hz)")
            ax.axvspan(*BANDA_VSD, color="#b91c1c", alpha=0.06, label="Faixa alta VSD (170–500 Hz)")

        for res in resultados:
            cor = self._cor(res.roi.nome)
            freqs_ciclo, mag_ciclo = self._espectro_fft(res.sinal_5khz_fisico, res.fs)
            ax_ciclo.plot(freqs_ciclo, mag_ciclo, color=cor, lw=1.4, label=res.roi.rotulo)

            freqs_sistole, mag_sistole = self._espectro_fft(self._recortar_sistole(res), res.fs)
            ax_sistole.plot(freqs_sistole, mag_sistole, color=cor, lw=1.5, label=res.roi.rotulo)

        ax_ciclo.set_title("Ciclo Cardíaco Completo (0,500 s)")
        ax_sistole.set_title("Apenas Sístole (entre S1 e S2)")
        for ax in (ax_ciclo, ax_sistole):
            ax.set_xlim(0, FREQ_MAX_PLOT_HZ)
            ax.set_xlabel("Frequência (Hz)")
            ax.set_ylabel("Magnitude espectral (escala física)")
            ax.grid(True, alpha=0.3)
            ax.legend(loc="upper right", fontsize=8.5)

        self._salvar_figura(fig, caminho)
```

Gera `03_comparativo_fft.png`.

- **L508–L509** — Assinatura e docstring.
- **L510** — Dois eixos lado a lado, já desempacotados em `ax_ciclo` e `ax_sistole`.
- **L511** — Título.
- **L513** — Comentário: as faixas são desenhadas primeiro para ficarem ao fundo.
- **L514–L516** — Em ambos os eixos, sombreia 90–170 Hz e 170–500 Hz. `*BANDA_STILL` **desempacota** a tupla em dois argumentos (`axvspan(90.0, 170.0, ...)`).
- **L518** — Para cada sinal:
- **L519** — cor;
- **L520–L521** — FFT do ciclo completo, no eixo da esquerda;
- **L523–L524** — FFT da sístole (com o auxiliar `_recortar_sistole`), no eixo da direita.
- **L526–L527** — Títulos.
- **L528–L533** — Configuração comum: x de 0 a 600 Hz, rótulos, grade e legenda.
- **L535** — Grava e fecha.

### 8.18 `_salvar_espectrogramas(self, resultados, caminho)` — L537–L575 *(novo, extraído)*

```python
    def _salvar_espectrogramas(self, resultados: list[SinalReconstruido], caminho: str | Path) -> None:
        """Espectrogramas STFT em dB (análogos à Figura 2 do artigo de referência)."""
        fig, axes = plt.subplots(3, 1, figsize=(11, 8.2), sharex=True, constrained_layout=True)
        fig.suptitle("Espectrogramas (STFT) dos Áudios Reconstruídos (0–600 Hz)", fontsize=13, fontweight="bold")

        for ax, res in zip(axes, resultados):
            f_stft, t_stft, sxx = spectrogram(
                res.sinal_5khz_fisico,
                fs=res.fs,
                window="hann",
                nperseg=STFT_NPERSEG,
                noverlap=STFT_NOVERLAP,
                nfft=STFT_NFFT,
                mode="psd",
            )
            ate_freq_max = f_stft <= FREQ_MAX_PLOT_HZ
            sxx_db = 10.0 * np.log10(sxx[ate_freq_max, :] + 1e-12)
            # Escala de cor relativa ao máximo de cada sinal: mostra os 45 dB
            # mais fortes e não deixa o ruído de fundo dominar a imagem.
            vmax = float(np.max(sxx_db))
            im = ax.pcolormesh(
                t_stft,
                f_stft[ate_freq_max],
                sxx_db,
                shading="gouraud",
                cmap="turbo",
                vmin=vmax - STFT_FAIXA_DINAMICA_DB,
                vmax=vmax,
            )
            # Limites da faixa de Still.
            ax.axhline(BANDA_STILL[0], color="white", lw=0.6, ls="--", alpha=0.6)
            ax.axhline(BANDA_STILL[1], color="white", lw=0.6, ls="--", alpha=0.6)
            ax.set_ylabel("Freq. (Hz)")
            ax.set_title(f"{res.roi.rotulo} — Densidade espectral de potência (dB)")
            fig.colorbar(im, ax=ax, pad=0.01, label="dB")

        axes[-1].set_xlabel("Tempo relativo (s)")
        axes[-1].set_xlim(0.0, max(r.roi.duracao_s for r in resultados))
        self._salvar_figura(fig, caminho)
```

Gera `04_comparativo_espectrogramas.png`: **como o conteúdo de frequência muda ao longo do tempo**, análogo à Figura 2 do artigo de Tomas et al. (2011).

- **L537–L538** — Assinatura e docstring.
- **L539–L540** — 3 eixos empilhados com x compartilhado; título.
- **L542** — Para cada sinal:
- **L543–L551** — **STFT** com `scipy.signal.spectrogram`: janela de Hann de 160 amostras (32 ms), 144 de sobreposição (passo de 3,2 ms), FFT de 512 pontos (≈ 9,8 Hz por bin) e `mode="psd"` (densidade espectral de potência). Devolve frequências, tempos e a matriz frequência × tempo.
- **L552** — Máscara das frequências ≤ 600 Hz (variável renomeada de `mask_f` para `ate_freq_max`).
- **L553** — Converte para **decibéis**, $10 \log_{10}(\text{PSD})$; o `+ 1e-12` evita `log(0)`.
- **L554–L555** — Comentário (novo): por que a escala de cor é relativa.
- **L556** — Máximo em dB.
- **L557–L565** — Desenha com `pcolormesh` (sombreamento `gouraud`, mapa `turbo`), com cores de `vmax − 45 dB` a `vmax`.
- **L566** — Comentário.
- **L567–L568** — Linhas brancas tracejadas em 90 e 170 Hz (`BANDA_STILL[0]` e `[1]`).
- **L569–L570** — Rótulo e título.
- **L571** — Barra de cores em dB.
- **L573–L575** — Rótulo e limite do eixo x; grava e fecha.

### 8.19 `gerar_relatorio_artefatos(self, imagem_rgb, resultados, dir_saida)` — L577–L607

```python
    # ==================================================================
    # Ponto de entrada do relatório
    # ==================================================================
    def gerar_relatorio_artefatos(
        self, imagem_rgb: np.ndarray, resultados: list[SinalReconstruido], dir_saida: str | Path
    ) -> tuple[list[MetricasSinal], Path]:
        """Salva todas as figuras intermediárias, os comparativos espectrais e as métricas JSON.

        Returns:
            ``(lista_de_metricas, caminho_do_json)``.
        """
        base = Path(dir_saida)
        base.mkdir(parents=True, exist_ok=True)

        metricas = []
        for res in resultados:
            self.salvar_intermediarias(res, base)
            metricas.append(self.calcular_metricas(res))

        figuras = base / "figuras_relatorio"
        self.salvar_visao_geral_segmentacao(imagem_rgb, resultados, figuras / "01_segmentacao_rois.png")
        self.salvar_comparativo_formas_onda(resultados, figuras / "02_comparativo_formas_onda.png")
        self.salvar_analise_espectral(
            resultados,
            figuras / "03_comparativo_fft.png",
            figuras / "04_comparativo_espectrogramas.png",
        )

        caminho_json = base / "metricas_reconstrucao.json"
        caminho_json.write_text(json.dumps(metricas, indent=2, ensure_ascii=False), encoding="utf-8")
        return metricas, caminho_json
```

**Ponto de entrada público da camada de relatórios**, chamado por `reconstruir_audio.py`.

- **L577–L579** — Comentário de seção.
- **L580–L582** — Assinatura: devolve `(lista de MetricasSinal, caminho do JSON)`.
- **L583–L587** — Docstring.
- **L588–L589** — Cria a pasta base (`resultados/requisito2/`).
- **L591–L594** — Para cada sinal, salva as 9 imagens intermediárias e calcula as métricas.
- **L596** — Subpasta das figuras comparativas.
- **L597** — `01_segmentacao_rois.png`.
- **L598** — `02_comparativo_formas_onda.png`.
- **L599–L603** — `03_comparativo_fft.png` e `04_comparativo_espectrogramas.png`.
- **L605** — Caminho do JSON.
- **L606** — Serializa com `indent=2` (legível) e `ensure_ascii=False` (caracteres não ASCII gravados como estão), em UTF-8.
- **L607** — Devolve métricas e caminho.

---

# Parte II — Scripts executáveis da raiz do projeto

Os três `.py` da raiz são os **pontos de entrada**: os arquivos que se executam com `python3 <arquivo>.py`. Todos importam de `src/` e calculam a raiz do projeto pelo próprio caminho (`Path(__file__)`), então funcionam a partir de qualquer pasta.

| Script | O que faz | Grava em |
|---|---|---|
| `reconstruir_audio.py` | Executa o Requisito 2 inteiro e imprime uma tabela-resumo. | `resultados/requisito2/` |
| `testar_requisito1.py` | Valida matematicamente o Requisito 1 e gera as imagens filtradas. | `resultados/requisito1/` |
| `testar_requisito2.py` | Testes sintéticos + pipeline real + verificação de todos os entregáveis. | `resultados/requisito2/` |

---

## 9. `reconstruir_audio.py` — pipeline do Requisito 2

### Cabeçalho e constantes — L1–L30

```python
"""Requisito 2: reconstrói os 3 áudios cardíacos a partir de Figure1.png.

Uso::

    python reconstruir_audio.py

Pipeline (cada etapa vive em um módulo de ``src/``)::

    Figure1.png
      │  Etapas 1–2  SegmentadorGraficos.segmentar        -> 3 ROIs com a curva isolada
      │  Etapas 3–5  ExtratorSinalAudio.processar (x3)    -> sinal 1D, 5 kHz, .wav
      ▼  Relatório   AnalisadorAudio.gerar_relatorio_artefatos -> figuras + métricas JSON
    resultados/requisito2/
"""

from pathlib import Path

from src import (
    AnalisadorAudio,
    ExtratorSinalAudio,
    ManipuladorImagem,
    SegmentadorGraficos,
)
from src.analise_espectral import MetricasSinal
from src.extracao_audio import SinalReconstruido

RAIZ_PROJETO = Path(__file__).resolve().parent

# Parâmetros exigidos pela especificação do trabalho.
TAXA_AMOSTRAGEM_HZ = 5000
```

- **L1–L14** — Docstring do módulo (nova): como usar e um diagrama de qual método faz cada etapa.
- **L16** — `Path`.
- **L18–L23** — Importa as quatro classes do pacote `src`, uma por linha (formato que facilita a leitura e os *diffs*).
- **L24** — **Novo:** `MetricasSinal`, só para os *type hints*. Importado direto do submódulo, porque não está em `src.__all__`.
- **L25** — **Novo:** `SinalReconstruido`, também para *type hints*.
- **L27** — `RAIZ_PROJETO`: pasta deste arquivo. `__file__` é o caminho do script; `.resolve()` o torna absoluto; `.parent` pega a pasta. `testar_requisito2.py` importa esta constante.
- **L29–L30** — **Constante nova** `TAXA_AMOSTRAGEM_HZ = 5000`, o valor exigido pela especificação.

### 9.1 Classe `PipelineRequisito2` e `__init__` — L33–L52

```python
class PipelineRequisito2:
    """Orquestra o pipeline automatizado completo de reconstrução de áudio de Figure1.png."""

    def __init__(self, caminho_figura: str | Path | None = None, dir_saida: str | Path | None = None) -> None:
        """
        Args:
            caminho_figura: Imagem de entrada. Padrão: ``Figure1.png`` na raiz do projeto.
            dir_saida: Pasta de resultados. Padrão: ``resultados/requisito2``.
        """
        self.caminho_figura = (
            RAIZ_PROJETO / "Figure1.png" if caminho_figura is None else Path(caminho_figura)
        )
        self.dir_saida = (
            RAIZ_PROJETO / "resultados" / "requisito2" if dir_saida is None else Path(dir_saida)
        )
        self.segmentador = SegmentadorGraficos()
        self.extrator = ExtratorSinalAudio(
            fs=TAXA_AMOSTRAGEM_HZ, tamanho_gauss=3, sigma_gauss=0.8, ganho_pico=0.95
        )
        self.analisador = AnalisadorAudio()
```

- **L33–L34** — Declaração e docstring.
- **L36** — Construtor com dois parâmetros opcionais (`str`, `Path` ou `None`).
- **L37–L41** — Docstring dos parâmetros.
- **L42–L44** — Caminho da figura: `Figure1.png` na raiz por padrão (os parênteses só quebram a expressão em linhas).
- **L45–L47** — Pasta de saída: `resultados/requisito2/` por padrão.
- **L48** — Segmentador (Etapas 1 e 2).
- **L49–L51** — Extrator (Etapas 3–5) com os parâmetros explícitos: `TAXA_AMOSTRAGEM_HZ`, Gaussiano 3×3 com σ = 0,8 e pico de 95%.
- **L52** — Analisador (figuras e métricas).

### 9.2 `executar(self)` — L54–L81

```python
    def executar(self) -> tuple[list[SinalReconstruido], list[MetricasSinal]]:
        """Roda o pipeline de ponta a ponta e imprime um resumo no terminal.

        Returns:
            ``(resultados, metricas)``: um :class:`SinalReconstruido` e um
            dicionário de métricas por gráfico, na ordem Normal, Still, VSD.
        """
        imagem_rgb = ManipuladorImagem.carregar(self.caminho_figura, modo="RGB")

        # Etapas 1–2: segmentação das ROIs e limpeza da curva.
        rois = self.segmentador.segmentar(imagem_rgb)

        # Etapas 3–5: filtragem, extração 1D, reamostragem e gravação do .wav.
        dir_wav = self.dir_saida / "audio"
        resultados = [self.extrator.processar(roi, dir_wav=dir_wav) for roi in rois]

        # Relatório: imagens intermediárias, comparativos e métricas.
        metricas, caminho_json = self.analisador.gerar_relatorio_artefatos(
            imagem_rgb, resultados, self.dir_saida
        )

        print(f"[OK] Pipeline Requisito 2 concluído para {self.caminho_figura} {imagem_rgb.shape}")
        print(f"     Áudios WAV salvos em: {dir_wav}/")
        print(f"     Métricas salvas em:   {caminho_json}")
        print()
        self._imprimir_tabela_resumo(metricas)

        return resultados, metricas
```

- **L54** — Devolve uma tupla com a lista de `SinalReconstruido` e a lista de métricas.
- **L55–L60** — Docstring.
- **L61** — Carrega `Figure1.png` como RGB `uint8`, `(867, 707, 3)`.
- **L63** — Comentário (novo).
- **L64** — **Etapas 1 e 2**: 3 `RoiGrafico`.
- **L66** — Comentário.
- **L67** — Pasta dos áudios.
- **L68** — **Etapas 3, 4 e 5** para cada ROI (*list comprehension*); grava um `.wav` por sinal.
- **L70** — Comentário.
- **L71–L73** — Imagens intermediárias, figuras comparativas e JSON.
- **L75–L78** — Mensagens de sucesso com os caminhos e uma linha vazia.
- **L79** — Imprime a tabela-resumo (agora em um método próprio).
- **L81** — Devolve resultados e métricas (usados por `testar_requisito2.py`).

### 9.3 `_imprimir_tabela_resumo(metricas)` — L83–L116 *(novo)*

```python
    @staticmethod
    def _imprimir_tabela_resumo(metricas: list[MetricasSinal]) -> None:
        """Tabela com as principais métricas de cada sinal (geometria, aderência e sístole)."""
        # Formato de cada coluna: '<N' alinha à esquerda em N caracteres, '>N' à direita,
        # '.Kf' mostra K casas decimais. Cabeçalho e linhas usam as mesmas larguras.
        cabecalho = [
            f"{'Sinal':<12}",
            f"{'Plot (px)':<11}",
            f"{'Dur (s)':>7}",
            f"{'Ader(%)':>8}",
            f"{'Faixa (%)':<17}",
            f"{'RMS Sis':>8}",
            f"{'Pico Sis':>9}",
            f"{'E[90-170]':>10}",
            f"{'E[170-500]':>11}",
        ]
        print(" ".join(cabecalho))
        print("-" * 102)

        for m in metricas:
            tamanho_plot = f"{m['largura_plot_px']}x{m['altura_plot_px']:<6}"
            faixa = f"[{m['amplitude_min_pct']:5.1f}, {m['amplitude_max_pct']:5.1f}]"
            colunas = [
                f"{m['rotulo']:<12}",
                tamanho_plot,
                f"{m['duracao_s']:>7.3f}",
                f"{m['taxa_aderencia_mascara_pct']:>8.1f}",
                f"{faixa:<17}",
                f"{m['rms_sistole_pct']:>7.2f}%",
                f"{m['freq_pico_sistole_hz']:>7.1f}Hz",
                f"{m['energia_sistole_90_170hz_pct']:>9.1f}%",
                f"{m['energia_sistole_170_500hz_pct']:>10.1f}%",
            ]
            print(" ".join(colunas))
```

**Novo na refatoração.** Antes, a tabela era impressa dentro de `executar` com *f-strings* longas e concatenadas. Agora cada coluna é um item de lista, e a saída no terminal é **idêntica** à anterior.

- **L83–L85** — Método estático (não usa `self`), com docstring.
- **L86–L87** — Comentário explicando a mini-linguagem de formatação: `<N` alinha à esquerda em N caracteres, `>N` à direita, `.Kf` mostra K casas decimais.
- **L88–L98** — Cabeçalho: uma lista de 9 *f-strings*, cada uma com o título da coluna alinhado na largura certa.
- **L99** — `" ".join(...)` junta os itens com um espaço e imprime.
- **L100** — Linha separadora de 102 hífens.
- **L102** — Uma linha por sinal.
- **L103** — Dimensões da ROI, ex.: `668x225   `.
- **L104** — Faixa de amplitude, ex.: `[-72.8,  93.0]` (`5.1f` = largura 5, 1 casa).
- **L105–L115** — As 9 colunas, nas mesmas larguras do cabeçalho: rótulo, tamanho, duração, aderência, faixa, RMS sistólico, frequência de pico da sístole e energia nas bandas 90–170 Hz e 170–500 Hz.
- **L116** — Imprime a linha.

### 9.4 Ponto de entrada — L119–L120

```python
if __name__ == "__main__":
    PipelineRequisito2().executar()
```

- **L119** — `__name__` vale `"__main__"` só quando o arquivo é executado diretamente. Quando é importado (como em `testar_requisito2.py`), o bloco não roda.
- **L120** — Cria o pipeline com os padrões e o executa.

---

## 10. `testar_requisito1.py` — validação e resultados do Requisito 1

### Cabeçalho e constantes — L1–L36

```python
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
```

- **L1–L16** — Docstring do módulo (nova): como usar e os três blocos de validação.
- **L18** — `time`, para cronometrar as duas versões.
- **L19** — **Novo:** `Callable`, para o *type hint* de `_esperar_value_error`.
- **L20** — `Path`.
- **L22–L25** — Matplotlib sem janela (`Agg`) e `pyplot`. O `# noqa: E402` silencia o aviso de "import fora do topo".
- **L26** — NumPy.
- **L27** — `correlate` e `convolve` do SciPy, usados **só como gabarito**.
- **L29** — Classes do Requisito 1.
- **L31** — Raiz do projeto (onde estão as imagens).
- **L33** — **Constante nova** `IMAGENS_ENTRADA`: as três imagens do trabalho.
- **L35–L36** — **Constante nova** `ALTURA_MAX_KERNEL_DIDATICA = 7`: a versão didática só é testada em kernels com até 7 linhas.

### 10.1 Função `_esperar_value_error(funcao)` — L39–L45 *(nova)*

```python
def _esperar_value_error(funcao: Callable[[], object]) -> None:
    """Falha se ``funcao()`` NÃO lançar ``ValueError``."""
    try:
        funcao()
    except ValueError:
        return
    raise AssertionError("Entrada inválida deveria lançar ValueError.")
```

**Nova na refatoração.** Substitui o laço `for fn in (...): try/except` da versão anterior.

- **L39** — Recebe uma **função sem argumentos** (`Callable[[], object]`); na prática, uma `lambda` que embrulha a chamada inválida.
- **L40** — Docstring.
- **L41–L42** — Executa a função.
- **L43–L44** — Se lançar `ValueError`, é o esperado: `return` encerra sem erro.
- **L45** — Se **não** lançar nada, o fluxo chega aqui e lança `AssertionError`, derrubando o teste. A lógica é mais clara que a anterior, em que o `AssertionError` ficava dentro do `try`.

### 10.2 Classe `ValidadorRequisito1` e `__init__` — L48–L61

```python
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
```

- **L48–L49** — Declaração e docstring.
- **L51–L55** — `NOMES_COMPARATIVO`: nome do mosaico de cada imagem de entrada.
- **L57** — Construtor; pasta de saída configurável.
- **L58–L60** — `resultados/requisito1/` por padrão.
- **L61** — Um `FiltroEspacial` com o motor rápido.

### 10.3 `validar_matematica(self)` — L63–L116

```python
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
```

**Teste 1 — equivalência com o gabarito (L63–L88)**

- **L63–L65** — Comentário de seção.
- **L66–L67** — Assinatura e docstring.
- **L68** — Gerador aleatório com **semente fixa 0** (o comentário novo explica: teste reprodutível).
- **L69** — Imagem aleatória 37×53 de inteiros em `[0, 256)`. Dimensões ímpares e diferentes entre si pegam erros de troca entre linhas e colunas.
- **L71–L72** — Comentário: `mode="constant", cval=0` no SciPy equivale ao zero padding próprio.
- **L73** — 7 formatos de kernel: ímpar (3×3), pares (2×2, 4×4), retangulares (1×5, 3×7, 2×5) e **maior que a imagem** (41×55).
- **L74** — Kernel aleatório de distribuição normal (com negativos e assimétrico), o caso mais exigente.
- **L75** — Referência do SciPy.
- **L76** — Versão rápida própria.
- **L77** — Mesma forma da entrada e tipo `float64`. `assert` interrompe o programa com `AssertionError` se a condição for falsa.
- **L78** — `np.allclose` compara elemento a elemento com tolerância de ponto flutuante.
- **L80–L82** — O mesmo para a **convolução**.
- **L84** — A versão didática só é testada se o kernel tiver ≤ 7 linhas (no 41×55 seriam ~4,4 milhões de iterações em Python puro).
- **L85–L88** — Correlação e convolução didáticas contra o mesmo gabarito.

```python
        # 2. Teste do impulso: correlacionar um impulso devolve o kernel GIRADO 180°;
        #    convolucionar devolve o kernel original. É isso que distingue as duas operações.
        impulso = np.zeros((7, 7))
        impulso[3, 3] = 1.0
        h = np.arange(1, 10).reshape(3, 3)
        assert np.array_equal(Correlacao2D.correlacionar(impulso, h)[2:5, 2:5], h[::-1, ::-1])
        assert np.array_equal(Correlacao2D.convolucionar(impulso, h)[2:5, 2:5], h)
```

**Teste 2 — impulso unitário (L90–L96)**

- **L90–L91** — Comentário com o resultado esperado.
- **L92–L93** — Imagem 7×7 zerada com 1 no centro (um **impulso**).
- **L94** — Kernel `[[1,2,3],[4,5,6],[7,8,9]]`.
- **L95** — A **correlação** de um impulso devolve o kernel **girado 180°** em volta dele. O pixel `(i, j)` só "enxerga" o impulso quando `(i + u − 1, j + v − 1) = (3, 3)`, ou seja, pega `h[4 − i, 4 − j]`, com os índices invertidos.
- **L96** — A **convolução** devolve o kernel **original** ("resposta ao impulso"). `np.array_equal` exige igualdade exata.

```python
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
```

**Testes 3 e 4 — casos de borda e entradas inválidas (L98–L116)**

- **L98** — Comentário.
- **L99** — Kernel **identidade** devolve a própria imagem.
- **L100–L102** — Imagem **RGBA** 15×20×4: a saída tem 3 canais (alfa descartado).
- **L104–L105** — Sobel sobre `(8, 8, 1)` devolve matrizes 2D `(8, 8)`. `a == b == c == d` é uma comparação encadeada.
- **L106** — Comentário (novo).
- **L107** — `gaussiano(3, 1e-200)` tem de virar a identidade (proteção contra *underflow*).
- **L108** — Comentário (novo).
- **L109** — Em `abs_norm`, uma matriz constante 100 vira 255, e não zero.
- **L111** — Comentário do bloco 4.
- **L112** — σ = NaN tem de dar `ValueError`.
- **L113** — Tamanho não inteiro (2,1) tem de dar `ValueError`.
- **L114** — Imagem com 0 canais tem de dar `ValueError`. Cada chamada vai embrulhada numa `lambda`, para ser executada só dentro de `_esperar_value_error`.
- **L116** — Mensagem de sucesso.

### 10.4 `validar_exemplos_imagens(self)` — L118–L154

```python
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
```

**Valores conferidos à mão (L118–L135)**

- **L118–L120** — Comentário de seção.
- **L121–L122** — Assinatura e docstring.
- **L123–L126** — Comentário (novo) com a conta esperada de cada pixel.
- **L127** — Carrega `Shapes.png` (400×800×3).
- **L128** — Média 3×3.
- **L129** — Pixel `(100, 428)`, numa quina de forma branca: 5 dos 9 vizinhos valem 255, então a média é `5·255/9 ≈ 141,67`.
- **L130** — Canto `(0, 0)`: só 4 dos 9 vizinhos existem; os outros 5 são **zeros do padding**. Média `4·255/9 ≈ 113,33`: prova direta de que o zero padding está correto.
- **L132** — Comentário.
- **L133–L134** — Carrega `testpat.1k.color2.tif` (1024×1024×3) e aplica a média 3×3.
- **L135** — No pixel `(677, 204)`, as somas da vizinhança são 502, 502 e 1942 (R, G, B); as médias são essas somas ÷ 9.

```python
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
```

**Benchmark (L137–L154)**

- **L137** — Comentário.
- **L138** — Recorte 128×128 de `Shapes.png` em cinza.
- **L139** — Gaussiano 5×5, σ = 1 (variável renomeada de `k` para `kernel`).
- **L141–L143** — Cronometra a versão **didática** com `time.perf_counter()` (relógio de alta resolução). As variáveis foram renomeadas (`t0` → `inicio`, `t_did` → `tempo_didatica`).
- **L145–L147** — Cronometra a versão **rápida**.
- **L149** — As duas têm de produzir o mesmo resultado.
- **L150–L154** — Imprime tempos e ganho (`max(..., 1e-9)` evita divisão por zero). Numa execução real: didática ≈ 0,14 s, rápida ≈ 0,0007 s, ganho ≈ **210×**.

### 10.5 `_salvar_comparativo(self, nome_arq, img, ...)` — L156–L196

```python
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
```

Mosaico 2×4 com o resultado de cada filtro numa imagem.

- **L156–L158** — Comentário de seção.
- **L159–L170** — Assinatura em várias linhas com nomes descritivos (antes: `m3`, `m9`, `gauss`, `gx`, `gy`, `mag`, `lap`).
- **L171** — Docstring.
- **L172** — Destino: `resultados/requisito1/figuras_relatorio/comparativo_<nome>.png`.
- **L173** — Cria a pasta.
- **L175** — Comentário (novo): por que cada painel usa um modo.
- **L176–L185** — 8 tuplas `(título, imagem uint8, mapa de cores)`. Os filtros de suavização usam `clip` e cores originais (`None`); os derivativos usam `abs_norm` e cinza (`"gray"`). A "Média 9×9" mostra o **escurecimento nas bordas** causado pelo zero padding.
- **L187** — Altura e largura (`shape[:2]` ignora os canais).
- **L188** — Grade 2 × 4 de eixos.
- **L189** — Título com nome e dimensões.
- **L190** — `axes.ravel()` achata a grade numa sequência de 8 eixos, emparelhados com os painéis.
- **L191–L194** — Desenha, põe o título e remove as marcações.
- **L195–L196** — Grava a 140 DPI e fecha.

### 10.6 `aplicar_filtros_imagens(self)` — L198–L234

```python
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
```

Cumpre o item "testar com as imagens anexas".

- **L198–L199** — Assinatura e docstring.
- **L200** — Percorre `IMAGENS_ENTRADA`.
- **L201** — Caminho completo.
- **L202** — Carrega em RGB.
- **L203** — Pasta com o nome **sem extensão** (`caminho.stem`): `Shapes/`, `testpat.1k.color2/`, `Figure1/`.
- **L205–L209** — Calcula os filtros reaproveitados no mosaico: médias 3×3 e 9×9, Gaussiano 5×5 (σ = 1,2), Sobel e Laplaciano.
- **L211** — Comentário.
- **L212–L216** — Grava os filtros de suavização em modo `clip`: identidade, média 3×3, média 9×9, média **1×5** (kernel retangular, borra só na horizontal) e Gaussiano.
- **L217** — Comentário.
- **L218–L221** — Grava os derivativos em `abs_norm`: Sobel Gx, Gy, magnitude e Laplaciano. São **9 PNGs** por imagem no total.
- **L223–L233** — Gera o mosaico passando os argumentos **por nome** (novo), o que evita trocar a ordem por engano.
- **L234** — Mensagem de progresso.

### 10.7 `executar(self)` e ponto de entrada — L236–L244

```python
    def executar(self) -> None:
        """Roda os três blocos de validação em sequência."""
        self.validar_matematica()
        self.validar_exemplos_imagens()
        self.aplicar_filtros_imagens()


if __name__ == "__main__":
    ValidadorRequisito1().executar()
```

- **L236–L237** — Assinatura e docstring.
- **L238–L240** — Matemática → exemplos e benchmark → imagens. Se qualquer `assert` falhar, a execução para ali.
- **L243–L244** — Ponto de entrada de `python3 testar_requisito1.py`.

---

## 11. `testar_requisito2.py` — testes de aceitação do Requisito 2

### Cabeçalho e constantes — L1–L37

```python
"""Validação do Requisito 2 (pipeline de reconstrução de áudio).

Uso::

    python testar_requisito2.py

Duas partes:

1. ``validar_sinal_sintetico``: gráficos sintéticos com resposta conhecida
   (senoides de 120 Hz e 300 Hz, oclusões, rótulos azuis, topo plano). Como
   a frequência e a amplitude reais são conhecidas, dá para medir o erro de
   cada etapa isoladamente.
2. ``executar``: roda o pipeline real em ``Figure1.png`` e verifica que o
   Requisito 1 é de fato usado, a segmentação e a calibração, o formato dos
   ``.wav``, as assinaturas espectrais do artigo e a geração das figuras.
"""

import wave
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path

import numpy as np

from reconstruir_audio import RAIZ_PROJETO, PipelineRequisito2
from src import (
    AnalisadorAudio,
    Correlacao2D,
    ExtratorSinalAudio,
    ManipuladorImagem,
    RoiGrafico,
    SegmentadorGraficos,
)

# Cor usada para desenhar curvas e rótulos sintéticos (azul como em Figure1.png).
AZUL_CURVA = [20, 50, 220]
NOMES_SINAIS = ("normal", "still", "vsd")
```

- **L1–L16** — Docstring do módulo (nova): as duas partes da validação.
- **L18** — `wave`, para **ler** os `.wav` gerados.
- **L19** — **Novo:** `Callable` e `Iterator`, para *type hints*.
- **L20** — **Novo:** `contextmanager`, decorador que transforma um gerador num gerenciador de contexto (`with`).
- **L21** — `Path`.
- **L23** — NumPy.
- **L25** — Pipeline e `RAIZ_PROJETO` do outro script. Como ele protege a execução com `if __name__ == "__main__"`, importá-lo não roda o pipeline.
- **L26–L33** — Classes de `src` usadas nos testes.
- **L35–L36** — **Constante nova** `AZUL_CURVA = [20, 50, 220]`: a cor dos desenhos sintéticos (antes repetida como literal).
- **L37** — **Constante nova** `NOMES_SINAIS`: os três nomes esperados.

### 11.1 Função `_desenhar_senoide(...)` — L40–L62 *(nova)*

```python
# ----------------------------------------------------------------------
# Helpers para montar gráficos sintéticos
# ----------------------------------------------------------------------
def _desenhar_senoide(
    plot: np.ndarray, freq_hz: float, amp: float, y_zero: float, px_100: float, duracao_s: float
) -> np.ndarray:
    """Desenha (in-place) uma senoide azul contínua, com traço de ~3 px, sobre ``plot``.

    Cada coluna é preenchida verticalmente até a próxima amostra, para que o
    traço não fique com buracos em trechos íngremes.

    Returns:
        O próprio ``plot``, para encadear.
    """
    altura, largura = plot.shape[:2]
    t_px = np.linspace(0.0, duracao_s, largura, endpoint=True)
    ys_curva = y_zero - amp * px_100 * np.sin(2.0 * np.pi * freq_hz * t_px)
    for x in range(largura):
        y0 = int(round(ys_curva[x]))
        y1 = int(round(ys_curva[min(x + 1, largura - 1)]))
        lo, hi = max(1, min(y0, y1) - 1), min(altura - 2, max(y0, y1) + 1)
        plot[lo : hi + 1, x] = AZUL_CURVA
    return plot
```

**Nova na refatoração.** Antes, o desenho da senoide era repetido no teste de 120 Hz e no de 300 Hz (escrito de formas ligeiramente diferentes, mas com o mesmo traço). Agora os dois usam esta função.

- **L40–L42** — Comentário de seção ("Helpers").
- **L43–L45** — Recebe a imagem e os parâmetros da senoide e da calibração.
- **L46–L53** — Docstring: desenha **in-place** (modifica `plot` diretamente) e devolve o próprio `plot`.
- **L54** — Dimensões.
- **L55** — Instante de cada coluna.
- **L56** — Posição vertical ideal, `y = y_zero − A·px_100·sin(2πft)` (o sinal de menos inverte o eixo).
- **L57–L61** — Rasteriza a curva: em cada coluna, pinta de azul o segmento vertical entre o ponto atual e o próximo, com 1 px de folga (traço de ~3 px, sem buracos em trechos íngremes). `max(1, ...)` e `min(altura − 2, ...)` mantêm o desenho dentro da imagem.
- **L62** — Devolve `plot`.

### 11.2 Função `_roi_sintetica(...)` — L65–L99 *(nova)*

```python
def _roi_sintetica(
    seg: SegmentadorGraficos,
    nome: str,
    plot: np.ndarray,
    y_zero: float,
    px_100: float,
    dx_grade: float,
    duracao_s: float,
) -> RoiGrafico:
    """Passa ``plot`` pela Etapa 2 (limpeza) e embrulha o resultado numa RoiGrafico.

    Pula a Etapa 1 (detecção da grade), informando a calibração diretamente:
    o objetivo é testar as etapas seguintes com valores exatos.
    """
    altura, largura = plot.shape[:2]
    mapa_azul = seg._proeminencia_azul(plot)
    mascara_curva, mascara_textos, mapa_limpo = seg._remover_textos_e_ruidos(mapa_azul)
    return RoiGrafico(
        nome=nome,
        rotulo=nome,
        t_inicio=0.0,
        t_fim=duracao_s,
        bbox_plot=(0, altura - 1, 0, largura - 1),
        roi_painel=plot,
        roi_plot=plot,
        y_zero=y_zero,
        px_por_100pct=px_100,
        dx_grade=dx_grade,
        n_intervalos_tempo=10,
        duracao_s=duracao_s,
        mapa_azul=mapa_azul,
        mascara_curva=mascara_curva,
        mascara_textos_removidos=mascara_textos,
        mapa_curva_limpa=mapa_limpo,
    )
```

**Nova na refatoração.** Antes, cada teste montava o `RoiGrafico` à mão (três deles com 16 argumentos **posicionais** numa linha só). Agora há uma única função, com argumentos nomeados.

- **L65–L73** — Recebe o segmentador, um nome, a imagem e a calibração conhecida.
- **L74–L78** — Docstring: **pula a Etapa 1** (detecção da grade) e informa a calibração exata, para testar as etapas seguintes isoladamente.
- **L79** — Dimensões.
- **L80** — Proeminência azul (Etapa 2a).
- **L81** — Remoção de textos (Etapa 2b).
- **L82–L99** — Monta o `RoiGrafico`: a imagem inteira é a área útil (`bbox_plot` cobre tudo), o rótulo é o próprio nome e há sempre 10 intervalos de tempo.

### 11.3 Função `_esperar_runtime_error(funcao, mensagem)` — L102–L108 *(nova)*

```python
def _esperar_runtime_error(funcao: Callable[[], object], mensagem: str) -> None:
    """Falha com ``mensagem`` se ``funcao()`` NÃO lançar ``RuntimeError``."""
    try:
        funcao()
    except RuntimeError:
        return
    raise AssertionError(mensagem)
```

Análoga a `_esperar_value_error` (seção 10.1), mas para `RuntimeError` e com mensagem configurável.

- **L102–L103** — Assinatura e docstring.
- **L104–L107** — Executa; se lançar `RuntimeError`, é o esperado e retorna.
- **L108** — Se não lançar, falha com a mensagem dada.

### 11.4 Gerenciador de contexto `_contar_chamadas_correlacao()` — L111–L136 *(novo)*

```python
@contextmanager
def _contar_chamadas_correlacao() -> Iterator[dict[str, int]]:
    """Conta quantas vezes ``Correlacao2D.correlacionar`` é chamado dentro do bloco ``with``.

    Troca temporariamente o método por uma versão que incrementa um contador e
    depois chama o original. Ao sair do bloco (mesmo com erro), o método
    original é restaurado.

    Uso::

        with _contar_chamadas_correlacao() as contador:
            ...
        print(contador["n"])
    """
    contador = {"n": 0}
    funcao_original = Correlacao2D.correlacionar.__func__  # a função "crua", sem o classmethod

    def correlacionar_rastreado(cls, imagem, kernel, didatica=False):
        contador["n"] += 1
        return funcao_original(cls, imagem, kernel, didatica=didatica)

    Correlacao2D.correlacionar = classmethod(correlacionar_rastreado)
    try:
        yield contador
    finally:
        Correlacao2D.correlacionar = classmethod(funcao_original)
```

**Novo na refatoração.** A técnica (*monkey patching*: trocar um método temporariamente durante a execução) já existia dentro de `executar`; agora está isolada num **gerenciador de contexto**, usado com `with`.

**Como funciona um `@contextmanager`:** o código antes do `yield` roda ao **entrar** no `with`; o valor entregue pelo `yield` é o que fica em `as contador`; o código depois do `yield` (aqui, no `finally`) roda ao **sair** do `with`, mesmo se houver exceção.

- **L111** — `@contextmanager` transforma a função geradora num gerenciador de contexto.
- **L112** — Assinatura: entrega um dicionário `{str: int}`.
- **L113–L124** — Docstring com a explicação e um exemplo de uso.
- **L125** — Contador num **dicionário**: uma função interna não pode reatribuir uma variável inteira externa sem `nonlocal`, mas pode alterar o conteúdo de um dicionário.
- **L126** — `Correlacao2D.correlacionar` é um método já ligado à classe; `.__func__` extrai a função crua que está por baixo.
- **L128–L130** — Função "espiã": incrementa o contador e chama a original com os mesmos argumentos. O comportamento não muda, só passa a ser contado.
- **L132** — Substitui o método na classe, embrulhado com `classmethod(...)`. A partir daqui, toda chamada (inclusive dentro de `FiltroEspacial.aplicar`) passa pela espiã. Antes da refatoração, `@classmethod` era aplicado como decorador; o efeito é o mesmo.
- **L133–L134** — `yield` entrega o contador ao bloco `with` e **pausa** aqui até o bloco terminar.
- **L135–L136** — `finally` **sempre** roda ao sair e restaura o método original. Assim o *patch* não "vaza" para o resto do programa.

### 11.5 Função `_amplitude_robusta(sinal)` — L139–L141 *(nova)*

```python
def _amplitude_robusta(sinal: np.ndarray) -> float:
    """Amplitude pelo percentil 99 de ``|sinal|``, robusta a um ou outro pico espúrio."""
    return float(np.percentile(np.abs(sinal), 99))
```

- **L139–L140** — Assinatura e docstring.
- **L141** — **Percentil 99** do valor absoluto: mais robusto que o máximo puro contra um ou outro pico espúrio. Antes, essa expressão aparecia três vezes.

### 11.6 Classe `ValidadorRequisito2` e `__init__` — L144–L150

```python
class ValidadorRequisito2:
    """Valida todas as etapas do pipeline automatizado, os arquivos WAV e os achados espectrais."""

    def __init__(self, dir_saida: str | Path | None = None) -> None:
        self.dir_saida = (
            RAIZ_PROJETO / "resultados" / "requisito2" if dir_saida is None else Path(dir_saida)
        )
```

- **L144–L145** — Declaração e docstring.
- **L147–L150** — Pasta de saída configurável (padrão `resultados/requisito2/`), o que permite rodar os testes numa pasta temporária.

### 11.7 `validar_sinal_sintetico(self)` — L152–L255

Constrói imagens **artificiais** em que se sabe exatamente qual sinal deveria sair e verifica se o pipeline o recupera.

#### Caso base — senoide de 120 Hz (L152–L191)

```python
    # ------------------------------------------------------------------
    # Parte 1 — testes sintéticos (resposta conhecida)
    # ------------------------------------------------------------------
    def validar_sinal_sintetico(self) -> None:
        """Valida remoção de rótulo azul, interpolação de oclusão interna, frequência e amplitude."""
        altura, largura = 220, 601
        y_zero, px_100, duracao_s = 110.0, 100.0, 0.500
        freq_real, amp_real = 120.0, 0.50
        seg = SegmentadorGraficos()
        ext = ExtratorSinalAudio(fs=5000)

        # --- Caso base: senoide de 120 Hz com grade, eixo, oclusão e rótulo ---
        plot = np.full((altura, largura, 3), 255, dtype=np.uint8)
        # Grade acromática (cinza) e eixo horizontal preto y = 0: devem sumir na Etapa 2.
        # São desenhados ANTES da curva, que fica por cima, como no gráfico real.
        for y_g in (35, 60, 85, 135, 160, 185):
            plot[y_g, :] = [200, 200, 200]
        plot[int(y_zero), :] = [0, 0, 0]
        _desenhar_senoide(plot, freq_real, amp_real, y_zero, px_100, duracao_s)
        # Oclusão interna real (6 px de barra preta apagando totalmente a curva no meio).
        plot[:, 297:303] = [0, 0, 0]
        # Rótulo azul isolado no canto superior (simula 'S1'/'SM' da mesma cor da curva).
        plot[10:24, 40:60] = AZUL_CURVA

        roi = _roi_sintetica(seg, "sintetico", plot, y_zero, px_100, dx_grade=60.0, duracao_s=duracao_s)
        assert roi.mascara_textos_removidos.sum() >= 200, (
            f"Rótulo azul sintético não removido: {roi.mascara_textos_removidos.sum()}"
        )

        res = ext.processar(roi)
        assert len(res.colunas_interpoladas) >= 4, (
            f"Oclusão interna não interpolada: {res.colunas_interpoladas}"
        )
        freqs, mag = AnalisadorAudio._espectro_fft(res.sinal_5khz_fisico, res.fs)
        freq_est = float(freqs[int(np.argmax(mag))])
        assert abs(freq_est - freq_real) <= 2.0, f"Frequência estimada {freq_est} Hz != {freq_real} Hz"

        amp_est = _amplitude_robusta(res.sinal_5khz_fisico)
        assert abs(amp_est - amp_real) <= 0.05, f"Amplitude estimada {amp_est:.3f} != {amp_real}"
        assert abs(float(np.mean(res.sinal_5khz_fisico))) < 1e-6  # DC removido
```

- **L152–L154** — Comentário de seção.
- **L155–L156** — Assinatura e docstring.
- **L157** — Imagem sintética 220×601.
- **L158** — Calibração conhecida: zero na linha 110, 100 px = 100%, 0,5 s.
- **L159** — Sinal-alvo: **120 Hz**, amplitude **0,50**.
- **L160–L161** — Segmentador e extrator, criados uma vez e reaproveitados em todos os casos.
- **L163** — Comentário do caso.
- **L164** — Tela branca RGB.
- **L165–L166** — Comentário: grade e eixo são desenhados antes da curva, como no gráfico real.
- **L167–L168** — 6 linhas horizontais **cinza** (±25%, ±50%, ±75%).
- **L169** — Eixo **preto** em `y = 0`.
- **L170** — Desenha a senoide com o auxiliar novo.
- **L171–L172** — **Oclusão**: barra preta de 6 colunas (297–302) que apaga a curva. O pipeline tem de interpolar esse trecho.
- **L173–L174** — **Rótulo falso**: retângulo azul 14×20 (280 px), da mesma cor da curva, longe dela. Tem de ser removido.
- **L176** — Monta a ROI pelo auxiliar novo (Etapa 2 incluída).
- **L177–L179** — ≥ 200 pixels classificados como texto.
- **L181** — Etapas 3 e 4 (sem `.wav`).
- **L182–L184** — As colunas da oclusão aparecem como interpoladas (≥ 4).
- **L185** — Espectro do sinal reconstruído.
- **L186** — Frequência do maior pico.
- **L187** — No máximo **2 Hz** de erro (a resolução da FFT).
- **L189** — Amplitude robusta (auxiliar novo).
- **L190** — No máximo 0,05 de erro sobre 0,50.
- **L191** — Média ≈ 0 (DC removido).

#### Guarda contra grade incompleta (L193–L204)

```python
        # --- Guarda contra grade horizontal incompleta -------------------
        # Só 5 linhas (4 intervalos) em vez de 7 (6 intervalos, de +75% a -75%):
        # aceitar isso calibraria a amplitude errada sem aviso.
        painel_incompleto = np.full((220, 700, 3), 255, dtype=np.uint8)
        painel_incompleto[:, 30] = [100, 100, 100]
        painel_incompleto[:, 690] = [100, 100, 100]
        for y_g in (55, 85, 115, 145, 175):  # falta +75% e -75%
            painel_incompleto[y_g, 30:691] = [180, 180, 180]
        _esperar_runtime_error(
            lambda: seg._detectar_area_util(painel_incompleto),
            "Deveria rejeitar grade horizontal com menos de 6 intervalos.",
        )
```

- **L193–L195** — Comentário: por que rejeitar.
- **L196** — Painel branco 220×700.
- **L197–L198** — Duas linhas verticais cinza (bordas do gráfico).
- **L199–L200** — Só **5** linhas horizontais (4 intervalos em vez de 6).
- **L201–L204** — `_detectar_area_util` **tem** de lançar `RuntimeError` (a guarda das L309–L312 de `segmentacao.py`).

#### Regressões (L206–L231)

```python
        # --- Regressões ---------------------------------------------------
        # 1. Alta frequência (300 Hz): amplitude preservada sem inflar meia_espessura.
        plot_hf = np.full((altura, 667, 3), 255, dtype=np.uint8)
        _desenhar_senoide(plot_hf, 300.0, amp_real, y_zero, px_100, duracao_s)
        roi_hf = _roi_sintetica(seg, "hf", plot_hf, y_zero, px_100, dx_grade=66.6, duracao_s=duracao_s)
        res_hf = ext.processar(roi_hf)
        assert abs(_amplitude_robusta(res_hf.sinal_5khz_fisico) - amp_real) <= 0.05

        # 2a. Pico de topo plano: linha de base em y≈110 + coluna de 5 px subindo até y=30.
        #     O ponto extraído no topo deve ficar na borda externa (≈31), sem "entalhe" no meio.
        plot_flat = np.full((220, 200, 3), 255, dtype=np.uint8)
        plot_flat[109:112, :] = AZUL_CURVA
        plot_flat[30:112, 98:103] = AZUL_CURVA
        roi_flat = _roi_sintetica(seg, "flat", plot_flat, y_zero=110.0, px_100=100.0, dx_grade=20.0, duracao_s=0.5)
        res_flat = ext.processar(roi_flat)
        y_no_topo = res_flat.y_extraido[100]  # coluna central da coluna azul (98..102)
        assert abs(y_no_topo - 31.0) <= 1.5, f"Entalhe no topo plano: {res_flat.y_extraido[98:103]}"

        # 2b. Oclusão de 6 px perto da borda esquerda (<15% da largura): o pedaço à
        #     esquerda é estreito, mas é curva e não pode ser descartado como texto.
        plot_borda = plot.copy()
        plot_borda[:, 60:66] = [0, 0, 0]
        mapa_azul_borda = seg._proeminencia_azul(plot_borda)
        mascara_curva_borda, _, _ = seg._remover_textos_e_ruidos(mapa_azul_borda)
        pixels_antes_da_oclusao = mascara_curva_borda[:, :60].sum()
        assert pixels_antes_da_oclusao > 500, "Segmento válido à esquerda de oclusão na borda foi descartado."
```

**Regressão 1 — 300 Hz (L207–L212)**

- **L206** — Comentário de seção.
- **L207** — Comentário do caso.
- **L208** — Imagem 220×667.
- **L209** — Senoide de **300 Hz** (150 ciclos em 667 colunas, ~4,4 px por ciclo, com inclinações muito altas, como no VSD).
- **L210** — Monta a ROI.
- **L211** — Processa.
- **L212** — A amplitude continua ≈ 0,50. Se a meia espessura fosse estimada pela extensão vertical (e não pela EDT), sairia enorme em trechos íngremes e o refinamento de picos erraria a amplitude.

**Regressão 2a — topo plano (L214–L222)**

- **L214–L215** — Comentário com o resultado esperado.
- **L216** — Imagem 220×200.
- **L217** — Linha de base horizontal (linhas 109–111).
- **L218** — "Torre" de 5 colunas (98–102) subindo até a linha 30: um pico **de topo plano**.
- **L219–L220** — Monta a ROI e processa.
- **L221** — Valor extraído na coluna central (100).
- **L222** — Tem de ficar perto de 31 (topo 30 + meia espessura ≈ 1), sem "entalhe" no meio do platô. Isso valida `_extremos_plato`.

**Regressão 2b — oclusão perto da borda (L224–L231)**

- **L224–L225** — Comentário.
- **L226** — Copia a senoide do caso base.
- **L227** — Oclusão de 6 px nas colunas 60–65. O trecho à esquerda (60 colunas, só 10% da largura) não passaria sozinho no critério de "é curva".
- **L228–L229** — Proeminência e limpeza.
- **L230** — Pixels de curva à esquerda da oclusão.
- **L231** — Tem de haver > 500. Funciona porque a dilatação 3×15 "pula" a oclusão de 6 px e liga esse trecho ao resto da curva.

#### Robustez em `Figure1.png` e unitários do analisador (L233–L255)

```python
        # 3. Robustez de Figure1.png: entrada RGBA e margem branca extra à esquerda.
        img_rgba = ManipuladorImagem.carregar(RAIZ_PROJETO / "Figure1.png", modo="RGBA")
        assert len(seg.segmentar(img_rgba)) == 3
        img_rgb = img_rgba[:, :, :3]
        img_deslocada = np.full((img_rgb.shape[0], img_rgb.shape[1] + 20, 3), 255, dtype=np.uint8)
        img_deslocada[:, 20:, :] = img_rgb
        assert len(seg.segmentar(img_deslocada)) == 3

        # 4. FFT: DC e Nyquist com a escala certa.
        #    cos(pi*n) = +1, -1, +1, ... oscila exatamente na frequência de Nyquist.
        n = np.arange(2500)
        sinal_dc_mais_nyquist = 0.5 + 0.3 * np.cos(np.pi * n)
        _, magnitude = AnalisadorAudio._espectro_fft(sinal_dc_mais_nyquist, 5000)
        assert abs(magnitude[0] - 0.5) < 1e-6   # bin DC
        assert abs(magnitude[-1] - 0.3) < 1e-6  # bin de Nyquist
        #    ZCR: tocar o zero sem trocar de sinal não é cruzamento.
        sinal_que_so_encosta_no_zero = np.array([-1.0, 0.0, -1.0, 0.0, -1.0])
        assert AnalisadorAudio._contar_cruzamentos_zero(sinal_que_so_encosta_no_zero) == 0
        #    Métricas funcionam para um nome fora de JANELA_SISTOLE_S.
        metricas_hf = AnalisadorAudio().calcular_metricas(res_hf)
        assert abs(metricas_hf["freq_pico_ciclo_hz"] - 300.0) <= 2.0

        print("[OK] Teste sintético e regressões validados (120/300 Hz, oclusões, topo plano, RGBA, FFT/ZCR).")
```

- **L233** — Comentário.
- **L234–L235** — `Figure1.png` em **RGBA**: a segmentação tem de achar 3 painéis.
- **L236** — Remove o alfa.
- **L237–L238** — Versão com **20 px de margem branca extra à esquerda** (variável renomeada de `img_shift` para `img_deslocada`).
- **L239** — Continua achando 3 painéis: nada depende de coordenadas fixas.
- **L241–L242** — Comentário: `cos(πn)` alterna `+1, −1, ...`, oscilando exatamente na frequência de Nyquist.
- **L243–L244** — Sinal com DC 0,5 e componente de Nyquist de amplitude 0,3 (com nome descritivo).
- **L245** — Espectro.
- **L246–L247** — 0,5 no bin DC e 0,3 no de Nyquist (valida a correção de ganho das L158–L160 de `analise_espectral.py`).
- **L248** — Comentário.
- **L249–L250** — `[-1, 0, -1, 0, -1]` encosta no zero sem trocar de sinal: 0 cruzamentos.
- **L251** — Comentário.
- **L252–L253** — Métricas para o sinal de 300 Hz com nome `"hf"`, fora de `JANELA_SISTOLE_S` (testa o valor padrão de `_janela_sistole`); pico ≈ 300 Hz.
- **L255** — Mensagem de sucesso.

### 11.8 `executar(self)` — L257–L322

#### Verificação 1 — o Requisito 1 é realmente usado (L257–L272)

```python
    # ------------------------------------------------------------------
    # Parte 2 — pipeline real em Figure1.png
    # ------------------------------------------------------------------
    def executar(self) -> None:
        """Roda os testes sintéticos e depois o pipeline real, validando cada saída."""
        self.validar_sinal_sintetico()

        # 1. Monitora que Correlacao2D (Requisito 1) é realmente invocada durante o pipeline.
        with _contar_chamadas_correlacao() as contador:
            pipeline = PipelineRequisito2(dir_saida=self.dir_saida)
            resultados, metricas = pipeline.executar()
        n_chamadas = contador["n"]

        # Cada gráfico chama: 1x Gaussiano + 2x Sobel (Gx, Gy) + 1x Laplaciano = 4 chamadas -> 12 no total.
        assert n_chamadas >= 12, f"Esperadas >=12 chamadas a Correlacao2D, obteve {n_chamadas}"
        print(f"\n[OK] Uso efetivo da Correlação 2D (Requisito 1): {n_chamadas} chamadas executadas.")
```

- **L257–L259** — Comentário de seção.
- **L260–L261** — Assinatura e docstring.
- **L262** — Roda primeiro todos os testes sintéticos.
- **L264** — Comentário.
- **L265** — Entra no `with`: a partir daqui, as chamadas à correlação são contadas.
- **L266–L267** — Executa o pipeline real do Requisito 2.
- **L268** — Fora do `with` (método já restaurado), lê o total.
- **L270** — Comentário: 3 gráficos × (1 Gaussiano + 2 Sobel + 1 Laplaciano) = **12**.
- **L271** — Exige ≥ 12.
- **L272** — Imprime o total (12 na execução atual).

#### Verificação 2 — segmentação e limpeza (L274–L284)

```python
        # 2. Validação da segmentação de ROIs e remoção de elementos gráficos.
        assert len(resultados) == 3
        por_nome = {m["nome"]: m for m in metricas}
        for res in resultados:
            roi = res.roi
            assert roi.duracao_s == 0.500, f"Duração inesperada para {roi.nome}: {roi.duracao_s}"
            assert roi.n_intervalos_tempo == 10
            assert 650 <= roi.roi_plot.shape[1] <= 680
            assert roi.mascara_textos_removidos.sum() > 200, f"Textos azuis não removidos em {roi.nome}"
            assert res.taxa_aderencia_mascara >= 0.98, f"Aderência baixa em {roi.nome}: {res.taxa_aderencia_mascara}"
        print("[OK] Segmentação das 3 ROIs, calibração de 0,500 s e remoção de grade/eixos/textos validadas.")
```

- **L274** — Comentário.
- **L275** — Exatamente 3 sinais.
- **L276** — *Dict comprehension*: métricas indexadas por nome.
- **L277–L283** — Para cada sinal: duração de exatamente 0,500 s; 10 intervalos; largura entre 650 e 680 px; > 200 px de texto removidos; aderência ≥ 98%.
- **L284** — Mensagem.

#### Verificação 3 — arquivos `.wav` (L286–L289)

```python
        # 3. Validação dos 3 arquivos .wav (PCM 16 bits, mono, 5000 Hz, 2500 amostras).
        for nome in NOMES_SINAIS:
            self._validar_wav(self.dir_saida / "audio" / f"{nome}.wav", nome)
        print("[OK] Arquivos WAV (normal.wav, still.wav, vsd.wav) validados: 5000 Hz, 16 bits PCM, mono, 2500 amostras.")
```

- **L286** — Comentário.
- **L287–L288** — Para cada nome, chama o método novo `_validar_wav` (seção 11.9). Antes, as verificações ficavam todas aqui.
- **L289** — Mensagem.

#### Verificação 4 — coerência com o artigo (L291–L308)

```python
        # 4. Validação acústica/fisiológica frente ao artigo de referência (Tomas et al., 2011).
        # m_* = dicionário de métricas de cada sinal.
        m_norm, m_still, m_vsd = por_nome["normal"], por_nome["still"], por_nome["vsd"]
        # Still: tom musical de banda estreita em 90–170 Hz.
        assert 90.0 <= m_still["freq_pico_sistole_hz"] <= 170.0, (
            f"Pico sistólico de Still fora de 90-170 Hz: {m_still['freq_pico_sistole_hz']}"
        )
        assert m_still["energia_sistole_90_170hz_pct"] >= 75.0, "Still deveria concentrar energia sistólica em 90-170 Hz"
        assert m_still["energia_sistole_170_500hz_pct"] <= 10.0, "Still deveria ter pouca energia acima de 170 Hz"

        # VSD: sopro sistólico intenso e de banda larga (forte energia > 170 Hz).
        assert m_vsd["rms_sistole_pct"] > 3.0 * m_norm["rms_sistole_pct"], "VSD deveria ter RMS sistólico muito maior que Normal"
        assert m_vsd["energia_sistole_170_500hz_pct"] >= 35.0, "VSD deveria ter forte energia banda larga (170-500 Hz)"
        assert m_vsd["centroide_espectral_sistole_hz"] > m_still["centroide_espectral_sistole_hz"]

        # Normal: sístole silenciosa (menor RMS sistólico).
        assert m_norm["rms_sistole_pct"] < m_still["rms_sistole_pct"] < m_vsd["rms_sistole_pct"]
        print("[OK] Assinaturas temporais e espectrais coerentes com o artigo (Normal, Still 90-170 Hz, VSD banda larga).")
```

Confere se os áudios têm as características clínicas descritas por Tomas et al. (2011):

- **L291–L293** — Comentários e desempacotamento das métricas.
- **L294–L299** — **Still** (sopro inocente, "musical"): pico sistólico em 90–170 Hz (obtido: **122,2 Hz**); ≥ 75% da energia sistólica nessa banda (obtido: **86,6%**); ≤ 10% acima de 170 Hz (obtido: **3,4%**).
- **L301–L304** — **VSD** (comunicação interventricular, sopro patológico áspero): RMS sistólico > 3× o do Normal (**23,38%** contra **1,14%**); ≥ 35% de energia em 170–500 Hz (**69,7%**); centroide acima do Still (**211,9 Hz** contra **121,6 Hz**).
- **L306–L307** — **Normal**: sístole silenciosa. Exige `RMS Normal < RMS Still < RMS VSD`.
- **L308** — Mensagem.

#### Verificação 5 — artefatos (L310–L322)

```python
        # 5. Verificação da existência das figuras intermediárias e comparativas.
        figuras = self.dir_saida / "figuras_relatorio"
        esperados = [
            figuras / "01_segmentacao_rois.png",
            figuras / "02_comparativo_formas_onda.png",
            figuras / "03_comparativo_fft.png",
            figuras / "04_comparativo_espectrogramas.png",
            self.dir_saida / "metricas_reconstrucao.json",
        ]
        esperados += [self.dir_saida / "intermediarias" / nome / "09_pipeline_completo.png" for nome in NOMES_SINAIS]
        for arq in esperados:
            assert arq.exists(), f"Artefato esperado ausente: {arq}"
        print("[OK] Todos os artefatos visuais intermediários e comparativos foram gerados com sucesso.")
```

- **L310** — Comentário.
- **L311** — Atalho para a pasta das figuras (novo).
- **L312–L318** — As 4 figuras comparativas e o JSON.
- **L319** — Acrescenta (`+=`) a figura-resumo de cada sinal, com *list comprehension*.
- **L320–L321** — Todos têm de existir.
- **L322** — Mensagem final.

### 11.9 `_validar_wav(wav_path, nome)` — L324–L336 *(novo)*

```python
    @staticmethod
    def _validar_wav(wav_path: Path, nome: str) -> None:
        """Confere formato (mono, 16 bits, 5 kHz, 2500 amostras), volume e ausência de DC."""
        assert wav_path.exists(), f"Arquivo WAV ausente: {wav_path}"
        with wave.open(str(wav_path), "rb") as w:
            assert w.getnchannels() == 1, f"{nome}.wav não é mono"
            assert w.getsampwidth() == 2, f"{nome}.wav não é 16 bits"
            assert w.getframerate() == 5000, f"{nome}.wav não está em 5000 Hz"
            assert w.getnframes() == 2500, f"{nome}.wav deve ter 2500 amostras, tem {w.getnframes()}"
            dados = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2")
        # ganho_pico = 0.95 -> pico ≈ 31130; abaixo de 30000 a normalização falhou.
        assert np.max(np.abs(dados)) >= 30000, f"{nome}.wav com amplitude muito baixa"
        assert abs(float(np.mean(dados))) < 20.0, f"{nome}.wav com offset DC residual alto"
```

**Novo na refatoração** (as verificações saíram de dentro de `executar`).

- **L324–L326** — Método estático; assinatura e docstring.
- **L327** — O arquivo tem de existir.
- **L328** — Abre para leitura binária.
- **L329–L332** — Cabeçalho: 1 canal, 2 bytes por amostra, 5.000 Hz e 2.500 amostras.
- **L333** — Lê as amostras e converte de bytes para `int16` little-endian.
- **L334** — Comentário (novo): de onde vem o limiar de 30.000.
- **L335** — Pico ≥ 30.000 (a normalização a 95% dá ≈ 31.129).
- **L336** — Média < 20 em módulo (sem DC relevante).

### 11.10 Ponto de entrada — L339–L340

```python
if __name__ == "__main__":
    ValidadorRequisito2().executar()
```

- **L339–L340** — Executa toda a bateria ao rodar `python3 testar_requisito2.py`.

---

# Parte III — Como executar cada requisito e ver os resultados

## 12. Preparação do ambiente

### 12.1 Requisitos

- **Python 3.10 ou superior.** Desde a refatoração, as assinaturas usam a sintaxe `str | Path | None`, que só existe a partir do Python 3.10 (em 3.9, o `import src` falha com `TypeError`). O projeto foi validado com Python 3.10.12.
- As bibliotecas de `requirements.txt`:

```text
numpy>=2.0
pillow>=9.0
scipy>=1.11
matplotlib>=3.8
```

### 12.2 Instalação (recomendado: ambiente virtual)

Na pasta raiz do projeto:

```bash
# 1. Criar e ativar um ambiente virtual (opcional, mas recomendado)
python3 -m venv .venv
source .venv/bin/activate          # Linux / macOS
# .venv\Scripts\activate           # Windows (PowerShell ou cmd)

# 2. Instalar as dependências
pip install -r requirements.txt
```

A pasta `.venv/` já está no `.gitignore`, então não vai para o repositório.

### 12.3 Arquivos de entrada necessários

Os scripts esperam encontrar na **raiz do projeto**:

| Arquivo | Usado por |
|---|---|
| `Figure1.png` | Requisito 1 (filtros) e Requisito 2 (pipeline inteiro) |
| `Shapes.png` | Requisito 1 |
| `testpat.1k.color2.tif` | Requisito 1 |

Os três já estão versionados no repositório. Se algum sumir, restaure com `git checkout -- <arquivo>` ou procure no `Imagens.rar` da raiz.

---

## 13. Requisito 1 — Correlação 2D do zero

### 13.1 Comando

```bash
python3 testar_requisito1.py
```

### 13.2 O que acontece

1. **`validar_matematica()`** compara a correlação e a convolução próprias com o `scipy.ndimage` em 7 formatos de kernel, faz o teste do impulso e testa casos de borda (RGBA, `(H, W, 1)`, *underflow*, entradas inválidas).
2. **`validar_exemplos_imagens()`** confere valores calculados à mão em `Shapes.png` e `testpat.1k.color2.tif` e mede o ganho de velocidade da versão rápida.
3. **`aplicar_filtros_imagens()`** aplica 9 filtros nas 3 imagens, grava cada resultado e gera os mosaicos.

Se qualquer verificação falhar, o script para com `AssertionError` e uma mensagem dizendo o que deu errado.

### 13.3 Saída esperada no terminal

```text
[OK] Validação matemática (correlação e convolução em kernels variados, impulso, identidade, RGBA e bordas).
[OK] Exemplos numéricos conferidos | 128x128 Gauss 5x5: didática=0.1435s, rápida=0.00067s (213x mais rápida).
[OK] Filtros aplicados em Shapes.png (400, 800, 3) -> .../resultados/requisito1/Shapes/
[OK] Filtros aplicados em testpat.1k.color2.tif (1024, 1024, 3) -> .../resultados/requisito1/testpat.1k.color2/
[OK] Filtros aplicados em Figure1.png (867, 707, 3) -> .../resultados/requisito1/Figure1/
```

Os tempos variam de máquina para máquina; o ganho costuma ficar entre 150× e 250×. A execução completa leva poucos segundos.

### 13.4 Onde ficam os resultados

```text
resultados/requisito1/
├── figuras_relatorio/
│   ├── comparativo_shapes.png      ← mosaico 2×4 com todos os filtros
│   ├── comparativo_testpat.png
│   └── comparativo_figure1.png
├── Shapes/
│   ├── identidade.png              ← deve ser idêntica à original
│   ├── media_3x3.png               ← borramento leve
│   ├── media_9x9.png               ← borramento forte + bordas escurecidas (zero padding)
│   ├── media_1x5.png               ← borramento só horizontal
│   ├── gaussiano_5x5.png           ← suavização (σ = 1,2)
│   ├── sobel_gx.png                ← bordas verticais
│   ├── sobel_gy.png                ← bordas horizontais
│   ├── sobel_magnitude.png         ← todas as bordas
│   └── laplaciano.png              ← bordas finas (2ª derivada)
├── testpat.1k.color2/   (mesmos 9 arquivos)
└── Figure1/             (mesmos 9 arquivos)
```

### 13.5 Como ver

- **Melhor ponto de partida:** os mosaicos em `resultados/requisito1/figuras_relatorio/`, que mostram original e filtros lado a lado.
- No VS Code, basta clicar no `.png` no explorador de arquivos.
- No terminal (Linux):

```bash
xdg-open resultados/requisito1/figuras_relatorio/comparativo_shapes.png
```

**O que observar:** `identidade.png` igual à original; `media_9x9.png` com moldura escura (efeito do zero padding); `sobel_gx` realçando bordas verticais e `sobel_gy` as horizontais; Laplaciano com contornos finos e duplos.

---

## 14. Requisito 2 — Reconstrução dos áudios

Há dois scripts:

| Comando | Quando usar |
|---|---|
| `python3 reconstruir_audio.py` | Para **gerar** os áudios, as figuras e as métricas. |
| `python3 testar_requisito2.py` | Para gerar **e validar** tudo (testes sintéticos + todas as verificações). Recomendado antes de entregar. |

Os dois gravam na mesma pasta, `resultados/requisito2/`, e **sobrescrevem** os arquivos anteriores. Por isso, depois de rodar, o `git status` mostra os PNGs como modificados (o Matplotlib grava metadados que mudam a cada execução, mesmo quando a imagem é visualmente idêntica).

### 14.1 Gerar os áudios

```bash
python3 reconstruir_audio.py
```

Saída esperada:

```text
[OK] Pipeline Requisito 2 concluído para .../Figure1.png (867, 707, 3)
     Áudios WAV salvos em: .../resultados/requisito2/audio/
     Métricas salvas em:   .../resultados/requisito2/metricas_reconstrucao.json

Sinal        Plot (px)   Dur (s)  Ader(%) Faixa (%)          RMS Sis  Pico Sis  E[90-170]  E[170-500]
------------------------------------------------------------------------------------------------------
(a) Normal   668x225      0.500    100.0 [-72.8,  93.0]       1.14%   143.6Hz      73.0%       10.4%
(b) Still    667x208      0.500    100.0 [-54.0,  43.5]       4.78%   122.2Hz      86.6%        3.4%
(c) VSD      667x209      0.500    100.0 [-85.6,  87.6]      23.38%   162.5Hz      25.8%       69.7%
```

**Como ler a tabela:**

| Coluna | Significado |
|---|---|
| Plot (px) | Largura × altura da área útil detectada. |
| Dur (s) | Duração calibrada pela grade (10 × 50 ms). |
| Ader(%) | Percentual de colunas em que a curva extraída cai sobre o traço azul real. |
| Faixa (%) | Amplitude mínima e máxima na escala do gráfico. |
| RMS Sis | Intensidade do som na sístole (Normal ≪ Still ≪ VSD). |
| Pico Sis | Frequência dominante na sístole. |
| E[90-170] | % da energia sistólica na banda do sopro de Still. |
| E[170-500] | % da energia sistólica na banda alta (sopro do VSD). |

### 14.2 Validar tudo

```bash
python3 testar_requisito2.py
```

Saída esperada (a tabela do passo anterior aparece no meio):

```text
[OK] Teste sintético e regressões validados (120/300 Hz, oclusões, topo plano, RGBA, FFT/ZCR).
[OK] Pipeline Requisito 2 concluído para .../Figure1.png (867, 707, 3)
     ...tabela...

[OK] Uso efetivo da Correlação 2D (Requisito 1): 12 chamadas executadas.
[OK] Segmentação das 3 ROIs, calibração de 0,500 s e remoção de grade/eixos/textos validadas.
[OK] Arquivos WAV (normal.wav, still.wav, vsd.wav) validados: 5000 Hz, 16 bits PCM, mono, 2500 amostras.
[OK] Assinaturas temporais e espectrais coerentes com o artigo (Normal, Still 90-170 Hz, VSD banda larga).
[OK] Todos os artefatos visuais intermediários e comparativos foram gerados com sucesso.
```

Seis linhas `[OK]` significam que todas as verificações passaram.

### 14.3 Onde ficam os resultados

```text
resultados/requisito2/
├── audio/
│   ├── normal.wav        ← 5.000 Hz, 16 bits PCM, mono, 2.500 amostras (0,5 s)
│   ├── still.wav
│   └── vsd.wav
├── figuras_relatorio/
│   ├── 01_segmentacao_rois.png           ← Figure1.png com as 3 ROIs detectadas
│   ├── 02_comparativo_formas_onda.png    ← as 3 formas de onda na mesma escala
│   ├── 03_comparativo_fft.png            ← espectros (ciclo completo × sístole)
│   └── 04_comparativo_espectrogramas.png ← STFT tempo × frequência
├── intermediarias/
│   ├── normal/
│   │   ├── 01_roi_painel.png             ← Etapa 1: painel recortado
│   │   ├── 02_roi_plot.png               ← Etapa 1: área útil
│   │   ├── 03_sem_grid_eixos.png         ← Etapa 2: grade e eixos removidos
│   │   ├── 04_mascara_curva_vs_textos.png← Etapa 2: azul = curva, vermelho = texto removido
│   │   ├── 05_curva_limpa.png            ← Etapa 2: só a curva
│   │   ├── 06_gaussiano_req1.png         ← Etapa 3: Gaussiano (Req. 1)
│   │   ├── 07_sobel_magnitude_req1.png   ← Etapa 3: Sobel (Req. 1)
│   │   ├── 08_laplaciano_req1.png        ← Etapa 3: Laplaciano (Req. 1)
│   │   └── 09_pipeline_completo.png      ← resumo em 6 painéis
│   ├── still/   (mesmos 9 arquivos)
│   └── vsd/     (mesmos 9 arquivos)
└── metricas_reconstrucao.json            ← todas as métricas numéricas
```

### 14.4 Como ouvir os áudios

Os `.wav` abrem em qualquer player (VLC, Audacity, o player do sistema, o próprio VS Code). Pelo terminal no Linux:

```bash
aplay resultados/requisito2/audio/normal.wav
aplay resultados/requisito2/audio/still.wav
aplay resultados/requisito2/audio/vsd.wav
# ou: xdg-open resultados/requisito2/audio/still.wav
```

Cada áudio dura só **0,5 s** (um ciclo cardíaco). Para ouvir melhor, vale abrir no **Audacity** e usar *Efeito → Repetir* algumas vezes, ou tocar em loop no VLC.

**O que esperar:**

- **Normal:** duas batidas secas (S1 e S2) com silêncio entre elas.
- **Still:** as batidas mais um zumbido **tonal e musical**, de altura definida (~122 Hz), entre elas.
- **VSD:** um ruído **áspero e intenso**, de banda larga, preenchendo a sístole.

Para inspecionar os cabeçalhos com Python:

```bash
python3 -c "
import wave
for n in ('normal', 'still', 'vsd'):
    with wave.open(f'resultados/requisito2/audio/{n}.wav') as w:
        print(n, w.getnchannels(), 'canal |', w.getsampwidth()*8, 'bits |', w.getframerate(), 'Hz |', w.getnframes(), 'amostras')
"
```

### 14.5 Como ver as figuras

Sugestão de ordem:

1. **`figuras_relatorio/01_segmentacao_rois.png`**: confirma que os 3 gráficos foram encontrados e a legenda descartada.
2. **`intermediarias/<sinal>/09_pipeline_completo.png`**: mostra todo o caminho de um sinal. No painel 5, a linha vermelha deve seguir o traço azul.
3. **`intermediarias/<sinal>/04_mascara_curva_vs_textos.png`**: confirma que só os rótulos ficaram em vermelho.
4. **`figuras_relatorio/02_comparativo_formas_onda.png`**: diferença de intensidade na sístole.
5. **`figuras_relatorio/03_comparativo_fft.png`** e **`04_comparativo_espectrogramas.png`**: Still concentrado em 90–170 Hz e VSD espalhado acima de 170 Hz.

```bash
xdg-open resultados/requisito2/figuras_relatorio/01_segmentacao_rois.png
xdg-open resultados/requisito2/intermediarias/vsd/09_pipeline_completo.png
```

### 14.6 Como ver as métricas

O JSON pode ser aberto em qualquer editor. Para uma visão formatada no terminal:

```bash
python3 -m json.tool resultados/requisito2/metricas_reconstrucao.json | less
```

Para extrair só alguns campos:

```bash
python3 -c "
import json
for m in json.load(open('resultados/requisito2/metricas_reconstrucao.json')):
    print(f\"{m['rotulo']:<12} RMS sístole={m['rms_sistole_pct']:6.2f}%  pico={m['freq_pico_sistole_hz']:6.1f} Hz  centroide={m['centroide_espectral_sistole_hz']:6.1f} Hz\")
"
```

Saída:

```text
(a) Normal   RMS sístole=  1.14%  pico= 143.6 Hz  centroide= 129.2 Hz
(b) Still    RMS sístole=  4.78%  pico= 122.2 Hz  centroide= 121.6 Hz
(c) VSD      RMS sístole= 23.38%  pico= 162.5 Hz  centroide= 211.9 Hz
```

---

## 15. Uso avançado

### 15.1 Gravar os resultados em outra pasta

Útil para testar sem sobrescrever `resultados/`:

```bash
python3 -c "
from reconstruir_audio import PipelineRequisito2
PipelineRequisito2(dir_saida='/tmp/teste_req2').executar()
"

python3 -c "
from testar_requisito1 import ValidadorRequisito1
ValidadorRequisito1(dir_saida='/tmp/teste_req1').executar()
"

python3 -c "
from testar_requisito2 import ValidadorRequisito2
ValidadorRequisito2(dir_saida='/tmp/teste_req2').executar()
"
```

### 15.2 Usar a correlação do Requisito 1 em código próprio

```python
from src import Correlacao2D, FiltroEspacial, Kernels, ManipuladorImagem

img = ManipuladorImagem.carregar("Shapes.png", modo="RGB")

# Correlação direta com qualquer kernel
saida = Correlacao2D.correlacionar(img, Kernels.media(5))
ManipuladorImagem.salvar(saida, "minha_media.png")

# Versão didática (4 laços); lenta, use em imagens pequenas
saida_did = Correlacao2D.correlacionar(img[:64, :64], Kernels.gaussiano(3, 1.0), didatica=True)

# Fachada de alto nível
filtro = FiltroEspacial()
gx, gy, mag = filtro.sobel(img)
ManipuladorImagem.salvar(mag, "bordas.png", modo="abs_norm")   # abs_norm para derivativos
```

### 15.3 Rodar o pipeline em etapas

```python
from src import SegmentadorGraficos, ExtratorSinalAudio, ManipuladorImagem

img = ManipuladorImagem.carregar("Figure1.png")
rois = SegmentadorGraficos().segmentar(img)              # Etapas 1 e 2
print([(r.nome, r.duracao_s, r.roi_plot.shape) for r in rois])

ext = ExtratorSinalAudio(fs=5000)
res = ext.processar(rois[1], dir_wav="saida_audio")      # Etapas 3, 4 e 5 só para "still"
print(res.pcm_int16[:10], res.taxa_aderencia_mascara)
```

---

## 16. Solução de problemas

| Sintoma | Causa provável | Solução |
|---|---|---|
| `ModuleNotFoundError: No module named 'src'` | Script executado de forma que a raiz do projeto não está no `sys.path` (ex.: `python3 -c` fora da raiz). | Rode a partir da raiz do projeto (`cd` até ela) ou use `python3 caminho/para/script.py`. |
| `TypeError: unsupported operand type(s) for \|` ao importar `src` | Python 3.9 ou anterior (a sintaxe `str \| Path` exige 3.10+). | Use Python 3.10 ou superior (`python3 --version`). |
| `ModuleNotFoundError: No module named 'numpy'` (ou `scipy`, `PIL`, `matplotlib`) | Dependências não instaladas, ou ambiente virtual não ativado. | `pip install -r requirements.txt` com o `.venv` ativo. |
| `FileNotFoundError: ... Figure1.png` | Imagem ausente da raiz. | Restaure com `git checkout -- Figure1.png` (ou a partir do `Imagens.rar`). |
| `RuntimeError: Esperados 3 painéis ...` | A imagem passada não tem o layout de `Figure1.png`. | O segmentador foi feito para esse layout; verifique o arquivo de entrada. |
| `RuntimeError: Esperados 6 intervalos verticais ...` | A grade horizontal do gráfico não foi detectada por inteiro. | Mesma causa: a imagem é diferente da esperada (resolução ou formato da grade). |
| `AssertionError` em algum teste | Uma verificação falhou. | A mensagem diz qual e com que valor; compare com os valores esperados deste documento. |
| Nenhuma janela abre com as figuras | Comportamento esperado: o backend `Agg` só grava arquivos. | Abra os PNGs gerados. |
| Arquivos em `resultados/` aparecem como modificados no `git status` | Cada execução regrava os PNGs (com metadados novos). | Normal. Faça o commit só se quiser atualizar os resultados versionados. |

---

## 17. Resumo final

| Requisito | Comando | Resultado principal | Onde ver |
|---|---|---|---|
| **1** — Correlação 2D do zero | `python3 testar_requisito1.py` | 27 imagens filtradas + 3 mosaicos; validação contra o SciPy | `resultados/requisito1/figuras_relatorio/` |
| **2** — Reconstrução de áudio | `python3 reconstruir_audio.py` | `normal.wav`, `still.wav`, `vsd.wav` + 27 imagens intermediárias + 4 figuras + JSON | `resultados/requisito2/audio/` e `figuras_relatorio/` |
| **2** — Validação completa | `python3 testar_requisito2.py` | Tudo acima + 6 linhas `[OK]` | Terminal |
