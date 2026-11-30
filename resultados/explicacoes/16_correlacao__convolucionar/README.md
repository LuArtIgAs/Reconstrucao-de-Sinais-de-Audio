# `Correlacao2D.convolucionar`: explicação passo a passo

> **Arquivo:** `src/correlacao.py`, método `Correlacao2D.convolucionar`
> **Etapa do pipeline:** Requisito 1 (exigido pela especificação; o Requisito 2 usa a correlação)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. O que faz

**Convolução = correlação com o kernel girado 180°.**

$$(f * h)(i, j) = \sum_u \sum_v h(u, v)\, f(i - u,\, j - v)$$

O sinal de menos (`i − u`) equivale a percorrer o kernel de trás para frente, ou seja, girá-lo.

```python
@classmethod
def convolucionar(cls, imagem, kernel, didatica=False) -> np.ndarray:
    img, h = cls._preparar(imagem, kernel)
    kh, kw = h.shape
    kernel_rotacionado_180 = h[::-1, ::-1]
    return cls._executar(
        img, kernel_rotacionado_180, didatica=didatica,
        pad_top=(kh - 1) // 2, pad_left=(kw - 1) // 2,
    )
```

---

## 2. Passo a passo com imagens

### A rotação

![Rotação 180°](01_rotacao_180.png)

**Imagem:** [`01_rotacao_180.png`](01_rotacao_180.png)

`h[::-1, ::-1]` inverte a ordem das linhas **e** das colunas: o 1 do canto superior-esquerdo vai para o inferior-direito, e assim por diante. É a mesma coisa que girar 180° (não é transpor).

### Resposta ao impulso: a diferença em uma imagem

![Resposta ao impulso](02_resposta_ao_impulso.png)

**Imagem:** [`02_resposta_ao_impulso.png`](02_resposta_ao_impulso.png)

Imagem com **um único 1** no centro (um impulso):
- **02b correlação:** o kernel aparece **girado** (9 8 7 / 6 5 4 / 3 2 1).
- **02c convolução:** o kernel aparece **igual** (1 2 3 / 4 5 6 / 7 8 9).

Por isso a convolução é a operação "natural" em sistemas lineares: a saída para um impulso é o próprio kernel (a "resposta ao impulso").

### Quando faz diferença

![Quando faz diferença](03_quando_faz_diferenca.png)

**Imagem:** [`03_quando_faz_diferenca.png`](03_quando_faz_diferenca.png)

Linha de cima: `correlação − convolução`.
- **Sobel x (antissimétrico):** girado 180°, vira **−Sobel x**. A diferença é `2 × resposta`: as bordas trocam de sinal.
- **Gaussiano (simétrico):** girado fica igual, então a diferença é **0**. Para média, Gaussiano e Laplaciano, correlação e convolução são a mesma coisa.
- **Média 1 × 4 (par):** os valores são todos iguais, mas a **âncora** muda, então a saída se desloca 1 px. A diferença aparece nas bordas.

Linha de baixo: `convolução − scipy.ndimage.convolve` = **0** nos três casos.

### Por que o padding muda para `(k − 1) // 2`

Num kernel par (ex.: 4), a correlação usa a âncora no índice `k // 2 = 2`, o centro **inferior-direito**. Ao girar o kernel, essa posição vira o índice `k − 1 − 2 = 1`, o centro **superior-esquerdo**. Para a âncora continuar no mesmo pixel físico, o padding de cima/esquerda passa a ser `(k − 1) // 2 = 1`. Para kernels ímpares, `k // 2 == (k − 1) // 2` e nada muda. Essa é exatamente a convenção do `scipy.ndimage.convolve`, como confirma a linha de baixo da imagem 03.

---

## 3. Como regenerar as imagens

```bash
python resultados/explicacoes/16_correlacao__convolucionar/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_rotacao_180.png`](01_rotacao_180.png) | Kernel e kernel girado |
| [`02_resposta_ao_impulso.png`](02_resposta_ao_impulso.png) | Impulso correlacionado × convoluído |
| [`03_quando_faz_diferenca.png`](03_quando_faz_diferenca.png) | Kernels simétrico, antissimétrico e par |
