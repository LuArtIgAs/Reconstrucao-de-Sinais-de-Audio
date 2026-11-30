# `sobel_x` e `sobel_y`: explicação passo a passo

> **Arquivo:** `src/kernels.py`, métodos `Kernels.sobel_x` e `Kernels.sobel_y`
> **Etapa do pipeline:** Requisito 1 e Etapa 3 do Requisito 2 (magnitude de borda para análise visual)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. O que fazem

Devolvem os dois kernels 3 × 3 fixos do operador de Sobel, que aproximam as **derivadas parciais** da imagem:

```python
@staticmethod
def sobel_x() -> np.ndarray:
    return np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], dtype=np.float64)

@staticmethod
def sobel_y() -> np.ndarray:
    return np.array([[-1, -2, -1], [0, 0, 0], [1, 2, 1]], dtype=np.float64)
```

---

## 2. Passo a passo com imagens

### Os kernels

![Kernels](01_kernels.png)

**Imagem:** [`01_kernels.png`](01_kernels.png)

- **`sobel_x`:** coluna da esquerda negativa, da direita positiva. Na correlação calcula **(direita − esquerda)**, ou seja, ∂I/∂x.
- **`sobel_y`:** linha de cima negativa, de baixo positiva. Calcula **(baixo − cima)**, ou seja, ∂I/∂y.
- **Soma dos pesos = 0:** numa região constante a resposta é 0. O filtro só "acende" onde há variação.

### Por que esses números: decomposição

![Decomposição](02_decomposicao.png)

**Imagem:** [`02_decomposicao.png`](02_decomposicao.png)

`sobel_x` é o **produto externo** de dois vetores 1D:
- `[1 2 1]ᵀ` (vertical): uma **suavização** com peso maior no centro;
- `[−1 0 1]` (horizontal): uma **diferença central**, a derivada discreta.

Ou seja: **suaviza na vertical e deriva na horizontal**. A suavização torna o Sobel menos sensível a ruído que uma diferença pura `[−1 0 1]`. O `sobel_y` é o mesmo kernel transposto.

### O efeito na imagem

![Efeito](03_efeito_na_imagem.png)

**Imagem:** [`03_efeito_na_imagem.png`](03_efeito_na_imagem.png)

Em `Shapes.png` (cinza), com mapa de cores divergente (vermelho = positivo, azul = negativo, cinza = 0):
- **03b `sobel_x`:** só as bordas **verticais** e inclinadas aparecem. O lado direito do triângulo é vermelho (preto → branco da esquerda para a direita, derivada positiva) e o lado esquerdo é azul. As bordas **horizontais** (base do triângulo, topo e base do quadrado) **somem**.
- **03c `sobel_y`:** o oposto. A base do triângulo aparece e as laterais verticais do quadrado somem.
- A faixa de valores vai até **±1020** (= 4 × 255: os pesos positivos somam 4 e a borda vai de 0 a 255). Por isso é preciso `abs_norm` para exibir (pasta 03).

Os dois são combinados em `FiltroEspacial.sobel` como `magnitude = √(gx² + gy²)` (pasta 20).

---

## 3. Como regenerar as imagens

```bash
python resultados/explicacoes/08_kernels__sobel_x_e_sobel_y/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_kernels.png`](01_kernels.png) | Os dois kernels com valores |
| [`02_decomposicao.png`](02_decomposicao.png) | Suavização × diferença = Sobel |
| [`03_efeito_na_imagem.png`](03_efeito_na_imagem.png) | Respostas com sinal em Shapes |
