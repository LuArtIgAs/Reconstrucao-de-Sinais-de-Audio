# `Kernels.media`: explicação passo a passo

> **Arquivo:** `src/kernels.py`, método `Kernels.media`
> **Etapa do pipeline:** Requisito 1 (filtro passa-baixa de teste)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. O que faz

Cria um kernel *box filter* `altura × largura` em que **todos os pesos valem `1 / (altura · largura)`**. Correlacionar com ele substitui cada pixel pela **média aritmética** da vizinhança.

```python
@classmethod
def media(cls, altura: int = 3, largura: int | None = None) -> np.ndarray:
    largura = altura if largura is None else largura
    if not cls._eh_inteiro(altura) or not cls._eh_inteiro(largura) or altura < 1 or largura < 1:
        raise ValueError("dimensões do kernel devem ser inteiros positivos.")
    return np.full((altura, largura), 1.0 / (altura * largura), dtype=np.float64)
```

- `largura=None` → kernel quadrado.
- Diferente da identidade e do Gaussiano, **aceita lados pares e retangulares** (1 × 5, 1 × 4, 15 × 1). Só exige inteiro ≥ 1.

---

## 2. Passo a passo com imagens

### O kernel

![Kernel](01_kernel.png)

**Imagem:** [`01_kernel.png`](01_kernel.png)

| Chamada | Peso de cada célula | Soma |
|---|---|---|
| `media(3, 3)` | 1/9 = 0,111 | 1 |
| `media(1, 5)` | 1/5 = 0,200 | 1 |
| `media(5, 5)` | 1/25 = 0,040 | 1 |
| `media(9, 9)` | 1/81 = 0,0123 | 1 |

**Soma = 1** é a propriedade-chave: numa região de intensidade constante `c`, a saída é `c · Σh = c`. O filtro **não muda o brilho médio**, só suaviza.

### O efeito na imagem

![Efeito](02_efeito_na_imagem.png)

**Imagem:** [`02_efeito_na_imagem.png`](02_efeito_na_imagem.png)

- **3 × 3:** borrão leve nas bordas.
- **9 × 9:** borrão forte. As quinas do triângulo e do losango ficam arredondadas e aparece uma faixa mais escura na borda da imagem (efeito do *zero padding*, pasta 11).
- **1 × 15 (horizontal):** borra **só na direção x**. Bordas verticais viram rampas largas; bordas horizontais continuam nítidas.
- **15 × 1 (vertical):** o contrário.

### O perfil de uma borda

![Perfil](03_perfil_da_borda.png)

**Imagem:** [`03_perfil_da_borda.png`](03_perfil_da_borda.png)

Uma linha da imagem vista como gráfico. A borda original é um **degrau** (0 → 255). Depois da média k × k, ela vira uma **rampa linear com largura ≈ k pixels**: enquanto a janela passa pela borda, a fração de pixels brancos dentro dela cresce de forma linear.

---

## 3. Média × Gaussiano

A média dá **o mesmo peso** ao vizinho mais distante e ao pixel central. Isso cria artefatos (a resposta em frequência tem lóbulos laterais). O Gaussiano (pasta 07) diminui o peso com a distância e borra de forma mais "natural". Por isso o pipeline do Requisito 2 usa o Gaussiano.

---

## 4. Como regenerar as imagens

```bash
python resultados/explicacoes/06_kernels__media/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_kernel.png`](01_kernel.png) | Pesos de 4 kernels de média |
| [`02_efeito_na_imagem.png`](02_efeito_na_imagem.png) | Média quadrada, horizontal e vertical |
| [`03_perfil_da_borda.png`](03_perfil_da_borda.png) | Degrau → rampa |
