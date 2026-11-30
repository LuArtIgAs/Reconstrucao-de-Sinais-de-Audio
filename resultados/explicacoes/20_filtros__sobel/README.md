# `FiltroEspacial.sobel`: explicação passo a passo

> **Arquivo:** `src/filtros.py`, método `FiltroEspacial.sobel`
> **Etapa do pipeline:** Requisito 1 e Etapa 3 do Requisito 2 (magnitude de borda, gravada como imagem intermediária)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. O que faz

```python
def sobel(self, imagem) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    cinza = ManipuladorImagem.para_cinza(imagem)
    gx = self.aplicar(cinza, Kernels.sobel_x())
    gy = self.aplicar(cinza, Kernels.sobel_y())
    magnitude = np.hypot(gx, gy)
    return gx, gy, magnitude
```

1. Converte para cinza (pasta 02).
2. Correlaciona com `sobel_x` → **gx** (variação horizontal).
3. Correlaciona com `sobel_y` → **gy** (variação vertical).
4. `np.hypot(gx, gy) = √(gx² + gy²)` → **magnitude** do gradiente: a força da borda, sem importar a direção.

`np.hypot` em vez de `np.sqrt(gx**2 + gy**2)`: mesmo resultado, mas evita estouro intermediário com valores enormes.

---

## 2. Passo a passo com imagens

### gx, gy e magnitude

![gx, gy, magnitude](01_gx_gy_magnitude.png)

**Imagem:** [`01_gx_gy_magnitude.png`](01_gx_gy_magnitude.png)

Recorte do `testpat`, todos exibidos com `abs_norm`:
- **|gx|:** acende as listras **verticais** e as laterais dos blocos.
- **|gy|:** acende as listras **horizontais** e os topos/bases dos blocos.
- **magnitude:** junta as duas. Todos os contornos aparecem, em qualquer direção.

### Magnitude e direção

![Magnitude e direção](02_magnitude_e_direcao.png)

**Imagem:** [`02_magnitude_e_direcao.png`](02_magnitude_e_direcao.png)

No triângulo de Shapes:
- **02b magnitude:** os três lados têm **a mesma intensidade**, embora sejam um horizontal e dois inclinados. É o que torna a magnitude útil: um único mapa de bordas.
- **02c direção** `atan2(gy, gx)`: cada lado tem uma cor (ângulo) diferente. O projeto **não** usa a direção; ela aparece aqui só para mostrar a informação que a magnitude descarta.

### Por que converter para cinza antes

![Conversão para cinza](03_conversao_para_cinza.png)

**Imagem:** [`03_conversao_para_cinza.png`](03_conversao_para_cinza.png)

Uma imagem metade vermelha (255, 0, 0), metade verde (0, 160, 0):
- **03b:** em cinza viram **76,2 e 93,9**. As luminâncias são diferentes, então há uma borda.
- **03c:** a magnitude no interior acende só na divisa, com valor ≈ 4 × (93,9 − 76,2) ≈ 71. O fator 4 é a soma dos pesos positivos do Sobel. (A moldura externa foi cortada da exibição: a passagem imagem → zeros do padding gera bordas muito mais fortes, que dominariam a escala.)

Se o Sobel fosse aplicado por canal, seriam 3 gradientes para combinar de algum jeito. Bordas são uma propriedade da **intensidade**, então o cinza resolve com um só.

### No pipeline

Em `filtrar_estrutura` (pasta 30), o Sobel é aplicado ao **mapa suavizado** da curva. O resultado (`sobel_magnitude`) mostra as duas bordas do traço e é gravado em `07_sobel_magnitude_req1.png`. É **só diagnóstico visual**: a extração de y(x) não usa o Sobel.

---

## 3. Como regenerar as imagens

```bash
python resultados/explicacoes/20_filtros__sobel/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_gx_gy_magnitude.png`](01_gx_gy_magnitude.png) | As três saídas no testpat |
| [`02_magnitude_e_direcao.png`](02_magnitude_e_direcao.png) | Magnitude isotrópica × direção |
| [`03_conversao_para_cinza.png`](03_conversao_para_cinza.png) | Borda entre duas cores |
