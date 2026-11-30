# `_correlacionar_canal_rapida`: explicação passo a passo

> **Arquivo:** `src/correlacao.py`, método `Correlacao2D._correlacionar_canal_rapida`
> **Etapa do pipeline:** Requisito 1 (implementação padrão, `didatica=False`), usada também em todo o Requisito 2
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. A ideia: inverter os laços

A versão didática (pasta 12) pergunta, **para cada pixel**: "qual a soma dos pesos × vizinhos?". A versão rápida pergunta, **para cada peso**: "qual a contribuição deste peso para **todos** os pixels de uma vez?".

$$g = \sum_{u}\sum_{v} h(u, v) \cdot f_{pad}[u : u+H,\; v : v+W]$$

`f_pad[u : u+H, v : v+W]` é a imagem **inteira** deslocada de `(u, v)`. Cada termo é uma imagem do tamanho da saída, e a saída é a soma de `kh · kw` imagens.

---

## 2. Código completo

```python
@classmethod
def _correlacionar_canal_rapida(cls, canal, kernel, pad_top=None, pad_left=None):
    altura, largura = canal.shape
    kh, kw = kernel.shape
    padded = cls.zero_padding(canal, kh, kw, pad_top=pad_top, pad_left=pad_left)
    saida = np.zeros((altura, largura), dtype=np.float64)

    for u in range(kh):
        for v in range(kw):
            saida += kernel[u, v] * padded[u : u + altura, v : v + largura]
    return saida
```

Só **kh · kw** iterações em Python (9 para um kernel 3 × 3). A multiplicação e a soma de matrizes inteiras rodam em C dentro do NumPy. O resultado é **idêntico** à versão didática: as mesmas parcelas, acumuladas na mesma ordem (u, v) para cada pixel. Só muda quem faz o laço sobre os pixels (o NumPy, em vez do Python).

---

## 3. Passo a passo com imagens

### Os 9 termos

![Os nove termos](01_os_nove_termos.png)

**Imagem:** [`01_os_nove_termos.png`](01_os_nove_termos.png)

Kernel `sobel_x` aplicado ao quadrado preto com o losango branco de `Shapes.png`. Cada quadro é **um termo** `h[u, v] × padded[u:u+H, v:v+W]`:
- **Coluna do meio (v = 1):** `h = 0`, então os três termos são **imagens inteiras de zeros**. Não contribuem (mas são calculados).
- **Coluna da esquerda (v = 0):** pesos −1, −2, −1, a imagem **negativa** deslocada 1 px para a direita (azul).
- **Coluna da direita (v = 2):** pesos +1, +2, +1, a imagem **positiva** deslocada 1 px para a esquerda (vermelho).
- A linha do meio (u = 1) tem peso 2, por isso a cor é mais intensa.

As imagens de cada coluna parecem iguais, mas estão deslocadas 1 px entre si (na vertical, entre linhas; na horizontal, entre colunas).

### A soma

![Soma final](02_soma_final.png)

**Imagem:** [`02_soma_final.png`](02_soma_final.png)

- **02b:** só a linha u = 0: `−1 · (imagem deslocada à direita) + 1 · (imagem deslocada à esquerda)`. Onde as duas cópias coincidem, se cancelam. Sobra só onde há **diferença horizontal**: as bordas verticais.
- **02c:** a soma dos 9 termos, a saída do Sobel x. É a mesma imagem que a versão didática produziria.

### Equivalência e velocidade

![Equivalência e velocidade](03_equivalencia_e_velocidade.png)

**Imagem:** [`03_equivalencia_e_velocidade.png`](03_equivalencia_e_velocidade.png)

- **03a:** didática − rápida numa imagem aleatória 48 × 48 com Gaussiano 5 × 5. A diferença máxima é **0**. Nos dois casos cada pixel acumula os produtos na mesma ordem (u, v), então nem o arredondamento muda. Com outra ordem de soma a diferença ficaria em ~1e-16.
- **03b:** tempo em escala log. Em 64 × 64 a rápida foi **cerca de 100 vezes** mais rápida (o número exato varia entre execuções). O tempo da didática cresce com o número de pixels; o da rápida quase não muda nessa faixa, porque fica dominado pelo custo fixo das 9 operações do NumPy.

---

## 4. Como regenerar as imagens

```bash
python resultados/explicacoes/13_correlacao__canal_rapida/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_os_nove_termos.png`](01_os_nove_termos.png) | Cada peso × imagem deslocada |
| [`02_soma_final.png`](02_soma_final.png) | Soma parcial e total |
| [`03_equivalencia_e_velocidade.png`](03_equivalencia_e_velocidade.png) | Diferença numérica e tempo |
