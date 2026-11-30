# `_correlacionar_canal_didatica`: explicação passo a passo

> **Arquivo:** `src/correlacao.py`, método `Correlacao2D._correlacionar_canal_didatica`
> **Etapa do pipeline:** Requisito 1 (versão "ao pé da letra" da correlação, `didatica=True`)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. A fórmula que ela traduz

$$g(i, j) = \sum_{u=0}^{k_h-1} \sum_{v=0}^{k_w-1} h(u, v)\; f_{pad}(i + u,\; j + v)$$

Para cada pixel de saída `(i, j)`, **coloca o kernel em cima da imagem com padding**, multiplica cada peso pelo pixel embaixo dele e soma tudo.

---

## 2. Código completo

```python
@classmethod
def _correlacionar_canal_didatica(cls, canal, kernel, pad_top=None, pad_left=None):
    altura, largura = canal.shape
    kh, kw = kernel.shape
    padded = cls.zero_padding(canal, kh, kw, pad_top=pad_top, pad_left=pad_left)
    saida = np.zeros((altura, largura), dtype=np.float64)

    for i in range(altura):              # cada linha de saída
        for j in range(largura):         # cada coluna de saída
            soma = 0.0
            for u in range(kh):          # cada linha do kernel
                for v in range(kw):      # cada coluna do kernel
                    soma += kernel[u, v] * padded[i + u, j + v]
            saida[i, j] = soma
    return saida
```

Quatro laços: os dois externos escolhem **onde** o kernel está e os dois internos fazem a **soma de produtos**.

---

## 3. Passo a passo com imagens

### Um pixel de saída

![Um pixel de saída](01_um_pixel_de_saida.png)

**Imagem:** [`01_um_pixel_de_saida.png`](01_um_pixel_de_saida.png)

Imagem 3 × 4, kernel Laplaciano 3 × 3, calculando `saida[1, 1]`:
- **01a:** a matriz com padding (5 × 6). O quadrado vermelho é a janela que começa em `padded[1, 1]` (porque `i + u` e `j + v` começam em `i = 1`, `j = 1`).
- **01b:** o kernel.
- **01c:** produto célula a célula (`h · janela`). Somando tudo: **0**.
- **01d:** `saida[1, 1] = 0`. Faz sentido: a janela tem valores 2, 4, 5, 6, 8 em cruz, e 2 + 4 + 6 + 8 − 4 · 5 = 0. O pixel é igual à média dos vizinhos, então o Laplaciano é zero.

**Detalhe dos índices:** como a imagem foi deslocada `kh // 2` para baixo dentro do `padded`, a janela que começa em `padded[i, j]` fica **centrada** em `canal[i, j]`. É por isso que não aparece nenhum `− kh // 2` na fórmula.

### A varredura

![Varredura](02_varredura.png)

**Imagem:** [`02_varredura.png`](02_varredura.png)

Os 12 pixels de saída (3 × 4), um por quadro: a janela vermelha desliza da esquerda para a direita e de cima para baixo. Os valores de saída estão nos títulos. Nas posições da borda, a janela inclui zeros da moldura.

### O custo

![Custo](03_custo.png)

**Imagem:** [`03_custo.png`](03_custo.png)

O tempo cresce **linearmente** com o número de pixels (para kernel fixo). A complexidade é **O(H · W · kh · kw)** operações em **Python puro**, e cada `soma += ...` passa pelo interpretador. Uma imagem 1024 × 1024 com kernel 9 × 9 dá 85 milhões de iterações, o que leva vários minutos.

É por isso que existe a versão rápida (pasta 13). A didática fica no código para mostrar que a implementação segue a definição, e os testes confirmam que as duas dão o mesmo resultado.

---

## 4. Como regenerar as imagens

```bash
python resultados/explicacoes/12_correlacao__canal_didatica/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_um_pixel_de_saida.png`](01_um_pixel_de_saida.png) | Janela, kernel, produtos e soma para um pixel |
| [`02_varredura.png`](02_varredura.png) | Os 12 posicionamentos da janela |
| [`03_custo.png`](03_custo.png) | Tempo × tamanho da imagem |
