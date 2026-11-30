# `_centroide_espectral`: explicação passo a passo

> **Arquivo:** `src/analise_espectral.py`, método `AnalisadorAudio._centroide_espectral`
> **Etapa do pipeline:** análise do Requisito 2 (métricas `centroide_espectral_*_hz`)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. O que faz

$$f_c = \frac{\sum_k f_k \cdot E_k}{\sum_k E_k}, \qquad E_k = |X_k|^2$$

```python
@staticmethod
def _centroide_espectral(freqs, energia, energia_total) -> float:
    if len(freqs) == 0:
        return 0.0
    return float(np.sum(freqs * energia) / energia_total)
```

É a **média das frequências ponderada pela energia**: o "centro de massa" do espectro. Quanto mais energia em altas frequências, maior o centroide; perceptualmente, o som fica mais "brilhante".

`energia_total` é calculada em `calcular_metricas` como `sum(energia) + EPS_ENERGIA` (1e-12): o EPS evita divisão por zero num trecho silencioso.

A energia é o **quadrado** da magnitude (`mag**2`). Isso dá mais peso aos componentes fortes do que usar a magnitude direto.

---

## 2. Passo a passo com imagens

### Nos sinais reais

![Centroide nos sinais](01_centroide_nos_sinais.png)

**Imagem:** [`01_centroide_nos_sinais.png`](01_centroide_nos_sinais.png)

A energia da sístole (área colorida, normalizada) e o centroide (linha preta):

| Sinal | Centroide ciclo | Centroide sístole |
|---|---|---|
| (a) Normal | 124,0 Hz | 129,2 Hz |
| (b) Still | 101,5 Hz | 121,6 Hz |
| (c) VSD | 197,9 Hz | **211,9 Hz** |

- **Still:** energia concentrada num pico estreito, então o centroide (121,6 Hz) fica **quase em cima do pico** (122,2 Hz).
- **VSD:** a energia se espalha por 150–350 Hz e o centroide (211,9 Hz) fica **acima do pico** (162,5 Hz), puxado pela cauda de altas frequências. Essa diferença pico × centroide é uma assinatura de som de **banda larga**.

### Exemplos

![Exemplos](02_exemplos.png)

**Imagem:** [`02_exemplos.png`](02_exemplos.png)

- tom em 130 Hz → centroide em 130 Hz;
- banda larga 170–500 Hz → centroide no meio, 335 Hz;
- **dois tons, 100 e 400 Hz** → centroide em 250 Hz, onde **não há energia nenhuma**.

É uma limitação a lembrar: o centroide resume o espectro num número só e pode cair num "buraco".

---

## 3. Como regenerar as imagens

```bash
python resultados/explicacoes/43_analise__centroide_espectral/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_centroide_nos_sinais.png`](01_centroide_nos_sinais.png) | Energia e centroide da sístole |
| [`02_exemplos.png`](02_exemplos.png) | Tom, dois tons, banda larga |
