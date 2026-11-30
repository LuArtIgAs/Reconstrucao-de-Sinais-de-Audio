# `Correlacao2D.zero_padding`: explicação passo a passo

> **Arquivo:** `src/correlacao.py`, método `Correlacao2D.zero_padding`
> **Etapa do pipeline:** Requisito 1 (preparação de cada canal antes da varredura)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. O problema

Para calcular o pixel de saída na **borda** da imagem, o kernel precisaria de vizinhos que **não existem** (fora da imagem). A solução do trabalho é cercar a imagem com uma **moldura de zeros**. A especificação proíbe `np.pad`, então a moldura é montada à mão.

---

## 2. Código completo

```python
@staticmethod
def zero_padding(imagem_2d, kh, kw, pad_top=None, pad_left=None) -> np.ndarray:
    altura, largura = imagem_2d.shape
    pad_top = kh // 2 if pad_top is None else pad_top
    pad_left = kw // 2 if pad_left is None else pad_left

    padded = np.zeros((altura + kh - 1, largura + kw - 1), dtype=np.float64)
    padded[pad_top : pad_top + altura, pad_left : pad_left + largura] = imagem_2d
    return padded
```

1. Cria uma matriz de zeros **maior**: `(H + kh − 1, W + kw − 1)`.
2. "Cola" a imagem original dentro dela, deslocada de `(pad_top, pad_left)`.

**Por que `+ kh − 1`?** Para o kernel visitar `H` posições verticais sem sair da matriz, ela precisa de `H + kh − 1` linhas. É exatamente o necessário para a saída ter o **mesmo tamanho** da entrada.

---

## 3. Passo a passo com imagens

### A moldura em números

![Moldura numérica](01_moldura_numerica.png)

**Imagem:** [`01_moldura_numerica.png`](01_moldura_numerica.png)

Imagem 4 × 5 com valores 1 a 20 (o retângulo vermelho marca onde a imagem foi colada):

| Kernel | Shape final | Topo | Esq. | Baixo | Dir. |
|---|---|---|---|---|---|
| 3 × 3 | (6, 7) | 1 | 1 | 1 | 1 |
| 4 × 4 (par) | (7, 8) | 2 | 2 | 1 | 1 |
| 4 × 4, `pad_top=pad_left=1` | (7, 8) | 1 | 1 | 2 | 2 |

- **Kernel ímpar:** moldura simétrica.
- **Kernel par:** não há centro, então a moldura fica **assimétrica**. O padrão `k // 2` põe mais zeros em cima e à esquerda, ou seja, a âncora fica no centro **inferior-direito** do kernel.
- **`pad_top`/`pad_left` explícitos:** `convolucionar` passa `(k − 1) // 2` para inverter essa convenção depois de girar o kernel (pasta 16).

### O efeito visível na imagem

![Efeito](02_efeito_na_imagem.png)

**Imagem:** [`02_efeito_na_imagem.png`](02_efeito_na_imagem.png)

- **02a:** recorte de Shapes (120 × 120).
- **02b:** `zero_padding` para um kernel 31 × 31: moldura **preta** de 15 px em volta.
- **02c:** a consequência. Uma média 31 × 31 **escurece as bordas** da imagem filtrada, porque perto da borda parte da janela cobre zeros, que entram na média como se fossem pixels pretos.

### A queda nas bordas, medida

![Queda nas bordas](03_queda_nas_bordas.png)

**Imagem:** [`03_queda_nas_bordas.png`](03_queda_nas_bordas.png)

Uma imagem **constante** (200) filtrada com média 1 × k. O centro continua 200, mas as pontas caem: para k = 31, o primeiro pixel tem só 16 dos 31 vizinhos "reais" e vale ≈ 200 · 16/31 ≈ 103. A largura da queda é ≈ k/2.

É o custo conhecido do *zero padding*. No pipeline do Requisito 2 ele é irrelevante: o fundo do `mapa_curva_limpa` já é 0 e o kernel é 3 × 3.

---

## 4. Como regenerar as imagens

```bash
python resultados/explicacoes/11_correlacao__zero_padding/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_moldura_numerica.png`](01_moldura_numerica.png) | Moldura para kernel ímpar, par e com âncora deslocada |
| [`02_efeito_na_imagem.png`](02_efeito_na_imagem.png) | Moldura e escurecimento da borda |
| [`03_queda_nas_bordas.png`](03_queda_nas_bordas.png) | Perfil de uma imagem constante após média |
