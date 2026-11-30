# `Kernels.laplaciano`: explicação passo a passo

> **Arquivo:** `src/kernels.py`, método `Kernels.laplaciano`
> **Etapa do pipeline:** Requisito 1 e Etapa 3 do Requisito 2 (análise visual)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. O que faz

Devolve o Laplaciano de **4 vizinhos**, aproximação discreta de ∇²I = ∂²I/∂x² + ∂²I/∂y²:

```python
@staticmethod
def laplaciano() -> np.ndarray:
    return np.array([[0, 1, 0], [1, -4, 1], [0, 1, 0]], dtype=np.float64)
```

---

## 2. Passo a passo com imagens

### O kernel

![Kernel](01_kernel.png)

**Imagem:** [`01_kernel.png`](01_kernel.png)

- −4 no centro, +1 nos quatro vizinhos diretos, 0 nas diagonais.
- **Soma = 0**: região constante dá resposta 0.
- A saída é `(cima + baixo + esquerda + direita) − 4 · centro`, ou seja, **quanto o pixel difere da média dos vizinhos** (× 4).

De onde vem: a segunda derivada 1D discreta é `f(x−1) − 2f(x) + f(x+1)`, o kernel `[1 −2 1]`. Somando a versão horizontal e a vertical, os dois −2 do centro viram −4.

### Segunda derivada em 1D

![Segunda derivada](02_segunda_derivada_1d.png)

**Imagem:** [`02_segunda_derivada_1d.png`](02_segunda_derivada_1d.png)

Um perfil de borda (escuro → claro), visto em três níveis:
- **02a:** a borda, uma rampa suave.
- **02b:** 1ª derivada (o que o Sobel mede): **um pico** no meio da borda.
- **02c:** 2ª derivada (o que o Laplaciano mede): **um par positivo/negativo** com **cruzamento por zero exatamente no centro da borda**.

Essa é a diferença essencial: o Sobel dá **a força** da borda; o Laplaciano dá **a posição exata** (pelo zero) e produz **bordas duplas**.

### O efeito na imagem

![Efeito](03_efeito_na_imagem.png)

**Imagem:** [`03_efeito_na_imagem.png`](03_efeito_na_imagem.png)

- **03b (com sinal):** cada contorno aparece como **duas linhas paralelas**, uma vermelha e uma azul: o lado escuro da borda fica positivo e o lado claro fica negativo.
- **03c (|resposta|):** contornos finos e **isotrópicos**. Diferente do Sobel, que precisa de dois kernels (x e y), o Laplaciano responde igualmente a bordas em qualquer direção com um kernel só.

**Desvantagem:** por ser segunda derivada, amplifica muito o ruído (ver pasta 21). Por isso o pipeline aplica o Laplaciano **depois** do Gaussiano.

---

## 3. Como regenerar as imagens

```bash
python resultados/explicacoes/09_kernels__laplaciano/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_kernel.png`](01_kernel.png) | O kernel 3 × 3 |
| [`02_segunda_derivada_1d.png`](02_segunda_derivada_1d.png) | Borda, 1ª e 2ª derivada |
| [`03_efeito_na_imagem.png`](03_efeito_na_imagem.png) | Resposta com sinal e em módulo |
