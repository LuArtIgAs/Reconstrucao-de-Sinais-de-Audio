# `Kernels.gaussiano`: explicação passo a passo

> **Arquivo:** `src/kernels.py`, método `Kernels.gaussiano`
> **Etapa do pipeline:** Requisito 1 e **Etapa 3 do Requisito 2** (suavização da curva antes da extração)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## Sumário

1. [O que faz](#1-o-que-faz)
2. [Código completo](#2-código-completo)
3. [Passo a passo com imagens](#3-passo-a-passo-com-imagens)
4. [O caso do σ minúsculo](#4-o-caso-do-σ-minúsculo)
5. [O kernel usado no pipeline](#5-o-kernel-usado-no-pipeline)
6. [Como regenerar as imagens](#6-como-regenerar-as-imagens)

---

## 1. O que faz

Cria um kernel quadrado em que o peso de cada célula segue uma **gaussiana 2D** centrada no meio:

$$h(x, y) = \frac{e^{-(x^2 + y^2) / (2\sigma^2)}}{\sum e^{-(x^2 + y^2)/(2\sigma^2)}}$$

- `tamanho`: lado do kernel (ímpar).
- `sigma`: desvio padrão em pixels. Controla **quão rápido** o peso cai com a distância.

---

## 2. Código completo

```python
@classmethod
def gaussiano(cls, tamanho: int = 3, sigma: float = 1.0) -> np.ndarray:
    cls._validar_impar_positivo(tamanho, "do gaussiano")
    sigma_f = float(sigma)
    if not np.isfinite(sigma_f) or sigma_f <= 0.0:
        raise ValueError("sigma deve ser finito e positivo.")

    denom = 2.0 * (sigma_f**2)
    if denom == 0.0:                       # underflow de sigma²
        return cls.identidade(tamanho)

    raio = tamanho // 2
    eixo = np.arange(-raio, raio + 1, dtype=np.float64)   # ex.: [-2, -1, 0, 1, 2]
    xx, yy = np.meshgrid(eixo, eixo)
    h = np.exp(-(xx**2 + yy**2) / denom)
    return h / np.sum(h)
```

---

## 3. Passo a passo com imagens

### Passo 1: as coordenadas e a distância ao centro

```python
eixo = np.arange(-raio, raio + 1)      # [-2, -1, 0, 1, 2] para tamanho 5
xx, yy = np.meshgrid(eixo, eixo)
```

`meshgrid` cria duas matrizes 5 × 5: `xx` tem a coordenada x de cada célula e `yy` a coordenada y. `xx² + yy²` é o **quadrado da distância** de cada célula ao centro.

### Passo 2: exponencial e normalização

![Construção](03_construcao_passo_a_passo.png)

**Imagem:** [`03_construcao_passo_a_passo.png`](03_construcao_passo_a_passo.png)

Para `tamanho=5, sigma=1`:
- **03a:** `xx² + yy²`: 0 no centro, 1 nos vizinhos diretos, 2 nas diagonais, 8 nos cantos.
- **03b:** `exp(−d² / 2σ²)`: 1,000 no centro e 0,018 nos cantos. A soma é **6,2**, e não 1.
- **03c:** `h / soma(h)`: agora a soma é **1,000**. O centro vale 0,162.

A normalização é obrigatória. Sem ela, filtrar uma imagem multiplicaria o brilho por 6,2.

### O kernel final para três parâmetros

![Kernel](01_kernel.png)

**Imagem:** [`01_kernel.png`](01_kernel.png)

- **3 × 3, σ = 0,8** (usado no pipeline): centro 0,273, vizinhos 0,125, cantos 0,057.
- **5 × 5, σ = 1,0**: mais espalhado.
- **5 × 5, σ = 3,0**: σ grande demais para o tamanho, então os pesos ficam quase iguais. Vira praticamente uma **média 5 × 5**, porque a gaussiana é "cortada" pelas bordas do kernel.

**Regra prática:** o lado deve valer cerca de 6σ (±3σ contém 99,7% da gaussiana). Com 3 × 3 e σ = 0,8, ±1 px corresponde a ±1,25σ: kernel curto, de propósito.

### A forma 3D

![Superfície 3D](02_superficie_3d.png)

**Imagem:** [`02_superficie_3d.png`](02_superficie_3d.png)

Kernels 11 × 11 com σ = 0,5, 1,0 e 2,5. σ pequeno dá um pico estreito (quase identidade, borra pouco); σ grande dá um sino largo (borra muito).

### O efeito na imagem

![Efeito](04_efeito_na_imagem.png)

**Imagem:** [`04_efeito_na_imagem.png`](04_efeito_na_imagem.png)

Gaussiano 3 (σ 0,8) → 5 (σ 1,2) → 15 (σ 3) e, no último quadro, uma **média 15 × 15** para comparação. Com o mesmo tamanho de janela, o Gaussiano borra menos e de forma mais suave: os pixels distantes pesam pouco.

---

## 4. O caso do σ minúsculo

`sigma = 1e-200` é **válido** (finito e > 0), mas `sigma**2 = 1e-400` sofre *underflow* para `0.0` em float64. Então `denom = 0` e a exponencial viraria `exp(−0/0) = NaN` no centro. Como, no limite σ → 0, a gaussiana tende a um impulso, a função devolve `identidade(tamanho)`, que é o resultado matematicamente correto.

---

## 5. O kernel usado no pipeline

`ExtratorSinalAudio(tamanho_gauss=3, sigma_gauss=0.8)`:

```
0.0571  0.1248  0.0571
0.1248  0.2725  0.1248
0.0571  0.1248  0.0571
```

É pequeno de propósito. Ele tira o serrilhado do traço rasterizado sem achatar os picos estreitos de S1/S2, que têm poucos pixels de largura (ver pastas 19 e 30).

---

## 6. Como regenerar as imagens

```bash
python resultados/explicacoes/07_kernels__gaussiano/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_kernel.png`](01_kernel.png) | Pesos para três combinações tamanho/σ |
| [`02_superficie_3d.png`](02_superficie_3d.png) | Sino 3D com σ diferentes |
| [`03_construcao_passo_a_passo.png`](03_construcao_passo_a_passo.png) | d² → exp → normalização |
| [`04_efeito_na_imagem.png`](04_efeito_na_imagem.png) | Efeito em Shapes; comparação com média |
