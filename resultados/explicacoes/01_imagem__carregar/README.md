# `carregar`: explicação passo a passo

> **Arquivo:** `src/imagem.py`, método `ManipuladorImagem.carregar`
> **Etapa do pipeline:** entrada de dados (usada pelos Requisitos 1 e 2)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## Sumário

1. [Onde a função entra no pipeline](#1-onde-a-função-entra-no-pipeline)
2. [O que ela faz](#2-o-que-ela-faz)
3. [Código completo](#3-código-completo)
4. [Passo a passo com imagens](#4-passo-a-passo-com-imagens)
5. [Limitações](#5-limitações)
6. [Como regenerar as imagens](#6-como-regenerar-as-imagens)

---

## 1. Onde a função entra no pipeline

É a **porta de entrada** de qualquer imagem no projeto:

```
arquivo .png/.tif ──► carregar ──► matriz NumPy uint8 ──► para_cinza / segmentar / correlacionar ...
```

- `reconstruir_audio.py` → `ManipuladorImagem.carregar(self.caminho_figura, modo="RGB")`
- `testar_requisito1.py` → carrega `Shapes.png`, `testpat.1k.color2.tif` e `Figure1.png`

---

## 2. O que ela faz

| | |
|---|---|
| **Entrada** | caminho do arquivo + `modo` do Pillow (`'RGB'`, `'RGBA'` ou `'L'`) |
| **Saída** | matriz `uint8` `(H, W)` se `modo='L'`, senão `(H, W, C)`; sempre uma **cópia gravável** |

Para a `Figure1.png`: `(867, 707, 3)`, `dtype=uint8`.

**Ideia central:** o Pillow guarda a imagem num formato próprio. A função pede ao Pillow os bytes crus (`tobytes()`), embrulha esses bytes num vetor NumPy e dá a ele o formato `(altura, largura, canais)`.

---

## 3. Código completo

```python
@staticmethod
def carregar(caminho: str | Path, modo: str = "RGB") -> np.ndarray:
    with Image.open(caminho) as im:
        im_conv = im.convert(modo)
        arr = np.frombuffer(im_conv.tobytes(), dtype=np.uint8)
        largura, altura = im_conv.size  # Pillow devolve (largura, altura)
        if modo == "L":
            return arr.reshape((altura, largura)).copy()
        return arr.reshape((altura, largura, len(im_conv.getbands()))).copy()
```

---

## 4. Passo a passo com imagens

### Passo 1: abrir e converter (`Image.open` + `convert(modo)`)

O `with` garante que o arquivo é fechado no final. `convert(modo)` padroniza a imagem: um PNG com paleta, em cinza ou com transparência vira exatamente o modo pedido. Assim o resto do código não precisa tratar cada formato de arquivo.

### Passo 2: bytes → vetor → matriz

```python
arr = np.frombuffer(im_conv.tobytes(), dtype=np.uint8)
largura, altura = im_conv.size
arr.reshape((altura, largura, 3))
```

![Bytes para matriz](01_bytes_para_matriz.png)

**Imagem:** [`01_bytes_para_matriz.png`](01_bytes_para_matriz.png)

- **01a:** `tobytes()` devolve **1.838.907 bytes** em sequência (867 × 707 × 3), intercalados como `R, G, B, R, G, B, …`, linha por linha, da esquerda para a direita. As barras mostram os 24 primeiros bytes: os 5 primeiros pixels são branco puro (255, 255, 255) e depois começa um pedaço de texto escuro no canto superior.
- **01b:** depois do `reshape`, cada pixel vira um trio. O bloco 6 × 6 mostrado fica **sobre a curva azul** (y = 386, x = 207): os pixels do traço têm `B` bem maior que `R` e `G` (ex.: `122, 122, 201`).
- **Painel de texto:** a armadilha das convenções. O **Pillow** diz `size = (largura, altura) = (707, 867)` e o **NumPy** usa `shape = (altura, largura, C)`. Por isso o código desempacota `largura, altura = im_conv.size` e inverte a ordem no `reshape`.

### Passo 3: o modo escolhido muda a forma da saída

![Modos de conversão](02_modos_de_conversao.png)

**Imagem:** [`02_modos_de_conversao.png`](02_modos_de_conversao.png)

- **02a:** `modo='RGB'` dá `(867, 707, 3)`.
- **02b:** `modo='L'` dá `(867, 707)`: o próprio Pillow converte para cinza.
- **02c:** só o canal B da versão RGB. A curva azul quase some, porque tem B alto como o fundo branco. Isso mostra por que a segmentação usa `B − max(R, G)` e não apenas B (ver pasta 27).
- **02d:** diferença entre o cinza do Pillow (`'L'`) e o `para_cinza` do projeto. O máximo é de cerca de 0,5, só arredondamento: o Pillow arredonda para inteiro e o projeto mantém float64.

### Passo 4: `.copy()`

![Cópia gravável](03_copia_gravavel.png)

**Imagem:** [`03_copia_gravavel.png`](03_copia_gravavel.png)

`np.frombuffer` **não copia** os dados: cria uma visão somente leitura sobre a memória do objeto `bytes`. Sem o `.copy()`, qualquer escrita posterior (`arr[...] = valor`) lançaria `ValueError: assignment destination is read-only`. A cópia também desvincula a matriz do Pillow, que é fechado ao sair do `with`.

---

## 5. Limitações

- Só entende os modos que o Pillow conhece. Um modo como `'I;16'` (16 bits) daria valores errados com `dtype=np.uint8`, mas o projeto só usa `'RGB'` e `'L'`.
- Carrega a imagem inteira na memória. Para as imagens do trabalho (até 1024 × 1024 × 3 = 3 MB) isso é irrelevante.

---

## 6. Como regenerar as imagens

A partir da raiz do projeto:

```bash
python resultados/explicacoes/01_imagem__carregar/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_bytes_para_matriz.png`](01_bytes_para_matriz.png) | Buffer 1D → matriz `(H, W, 3)`; convenção largura/altura |
| [`02_modos_de_conversao.png`](02_modos_de_conversao.png) | `'RGB'` × `'L'`; canal B; Pillow × `para_cinza` |
| [`03_copia_gravavel.png`](03_copia_gravavel.png) | Por que o `.copy()` |
