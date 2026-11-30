# `para_cinza`: explicação passo a passo

> **Arquivo:** `src/imagem.py`, método `ManipuladorImagem.para_cinza`
> **Etapa do pipeline:** conversão de cor (Requisito 1 e Etapa 1 do Requisito 2)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## Sumário

1. [Onde a função entra no pipeline](#1-onde-a-função-entra-no-pipeline)
2. [O que ela faz](#2-o-que-ela-faz)
3. [Código completo](#3-código-completo)
4. [Passo a passo com imagens](#4-passo-a-passo-com-imagens)
5. [Por que esses pesos](#5-por-que-esses-pesos)
6. [Como regenerar as imagens](#6-como-regenerar-as-imagens)

---

## 1. Onde a função entra no pipeline

É chamada sempre que o código precisa de **uma intensidade por pixel**:

| Quem chama | Para quê |
|---|---|
| `FiltroEspacial.sobel` / `laplaciano` | bordas dependem da luminância, não da cor (pastas 20 e 21) |
| `detectar_faixas_paineis` | achar a margem cinza dos painéis (pasta 25) |
| `_detectar_area_util` | achar fundo branco e linhas de grade (pasta 26) |

---

## 2. O que ela faz

| | |
|---|---|
| **Entrada** | `(H, W)`, `(H, W, 1)`, `(H, W, 3)` ou `(H, W, 4)` |
| **Saída** | matriz 2D `float64` `(H, W)` com valores de 0 a 255 |

$$Y = 0.299\,R + 0.587\,G + 0.114\,B$$

---

## 3. Código completo

```python
PESO_R, PESO_G, PESO_B = 0.299, 0.587, 0.114

@staticmethod
def para_cinza(imagem: np.ndarray) -> np.ndarray:
    img = np.asarray(imagem, dtype=np.float64)
    if img.ndim == 2:
        return img                                  # já é cinza
    if img.ndim == 3 and img.shape[2] == 1:
        return img[:, :, 0]                         # (H, W, 1) → (H, W)
    if img.ndim == 3 and img.shape[2] >= 3:
        return PESO_R * img[:, :, 0] + PESO_G * img[:, :, 1] + PESO_B * img[:, :, 2]
    raise ValueError("imagem deve ser 2D ou 3D com 1 ou ao menos 3 canais.")
```

Detalhes importantes:
- `np.asarray(..., dtype=np.float64)` é feito **antes** da conta. Em `uint8`, `0.587 * G` já seria float, mas a soma ficaria sujeita a erros de tipo; em float64 tudo é exato o bastante.
- Com 4 canais (RGBA), o alfa (índice 3) simplesmente **não entra** na soma.

---

## 4. Passo a passo com imagens

### Passo 1: cada canal multiplicado pelo seu peso

![Contribuição de cada canal](01_contribuicao_de_cada_canal.png)

**Imagem:** [`01_contribuicao_de_cada_canal.png`](01_contribuicao_de_cada_canal.png)

Usando o padrão de teste colorido (`testpat.1k.color2.tif`):
- **01b:** `0.299 · R`: os quadrados vermelho, magenta e amarelo aparecem, mas meio escuros.
- **01c:** `0.587 · G`: **a parcela mais clara**. O verde contribui com quase 60% do brilho final.
- **01d:** `0.114 · B`: quase preto. Mesmo o azul puro (B = 255) contribui com só 29 níveis.

A soma das três imagens é a saída da função.

### Passo 2: comparação com a média simples

![Luminância vs média](02_luminancia_vs_media.png)

**Imagem:** [`02_luminancia_vs_media.png`](02_luminancia_vs_media.png)

- **02a:** a saída real (pesos BT.601).
- **02b:** o que daria a média ingênua `(R + G + B) / 3`.
- **02c:** a diferença. Regiões **verdes** ficam mais claras (vermelho no mapa) e regiões **azuis** ficam mais escuras (azul no mapa). A média simples trataria um azul puro e um verde puro como igualmente claros, o que não corresponde ao que o olho vê.

### Passo 3: o que acontece com cores puras

![Cores puras](03_cores_puras.png)

**Imagem:** [`03_cores_puras.png`](03_cores_puras.png)

| Cor | Y |
|---|---|
| vermelho (255, 0, 0) | 76,2 |
| verde (0, 255, 0) | 149,7 |
| azul (0, 0, 255) | 29,1 |
| amarelo (255, 255, 0) | 225,9 |
| branco | 255,0 |
| cinza 128 | 128,0 |

Os pesos somam 1 (0,299 + 0,587 + 0,114 = 1,000). Por isso **um pixel cinza (R = G = B) sai com o mesmo valor** e o branco continua 255. A conversão preserva a escala de 0 a 255.

### Passo 4: formas aceitas

![Formas aceitas](04_formas_aceitas.png)

**Imagem:** [`04_formas_aceitas.png`](04_formas_aceitas.png)

`(H, W)` é devolvida como está, `(H, W, 1)` perde o eixo extra, `(H, W, 3)` e `(H, W, 4)` usam a fórmula, e `(H, W, 2)` lança `ValueError`.

---

## 5. Por que esses pesos

São os pesos da recomendação **ITU-R BT.601** (TV analógica/JPEG). Eles aproximam a sensibilidade do olho humano, que tem muito mais cones sensíveis ao verde. No projeto, a escolha importa em um ponto concreto: a margem dos painéis da `Figure1.png` é cinza (R = G = B = 240) e continua valendo exatamente 240 depois da conversão. Isso é o que permite usar o limiar 248 em `detectar_faixas_paineis`.

---

## 6. Como regenerar as imagens

```bash
python resultados/explicacoes/02_imagem__para_cinza/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_contribuicao_de_cada_canal.png`](01_contribuicao_de_cada_canal.png) | 0,299 R / 0,587 G / 0,114 B separados |
| [`02_luminancia_vs_media.png`](02_luminancia_vs_media.png) | BT.601 × média simples |
| [`03_cores_puras.png`](03_cores_puras.png) | Cinza resultante de cores puras |
| [`04_formas_aceitas.png`](04_formas_aceitas.png) | Formas de entrada aceitas e recusadas |
