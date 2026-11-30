# `_freq_pico`: explicação passo a passo

> **Arquivo:** `src/analise_espectral.py`, método `AnalisadorAudio._freq_pico`
> **Etapa do pipeline:** análise do Requisito 2 (métricas `freq_pico_ciclo_hz` e `freq_pico_sistole_hz`)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. O que faz

Devolve a frequência de **maior magnitude** no espectro, ignorando as frequências abaixo de `f_min`:

```python
@staticmethod
def _freq_pico(freqs, mag, f_min) -> float:
    if len(freqs) == 0:
        return 0.0
    acima_do_minimo = freqs >= f_min
    if not np.any(acima_do_minimo):
        return 0.0
    freqs_candidatas = freqs[acima_do_minimo]
    mag_candidatas = mag[acima_do_minimo]
    if float(np.max(mag_candidatas)) <= 1e-12:
        return 0.0
    return float(freqs_candidatas[int(np.argmax(mag_candidatas))])
```

| Constante | Valor | Onde |
|---|---|---|
| `FREQ_MIN_PICO_CICLO_HZ` | 30 Hz | ciclo completo |
| `FREQ_MIN_PICO_SISTOLE_HZ` | 40 Hz | sístole |

**Por que ignorar as baixas frequências:** o envelope lento da forma de onda (S1 → silêncio → S2, que se repete em ~0,5 s) concentra energia em poucos Hz e "ganharia" o argmax sem dizer nada sobre o **tom** do som. A sístole é mais curta (Δf ≈ 4–5 Hz), daí o limite um pouco maior.

**Proteções:** espectro vazio, nenhuma frequência acima de `f_min` ou magnitude toda ≈ 0 devolvem 0,0 em vez de um pico arbitrário.

---

## 2. Passo a passo com imagem

![Pico nos sinais](01_pico_nos_sinais.png)

**Imagem:** [`01_pico_nos_sinais.png`](01_pico_nos_sinais.png)

Esquerda: ciclo completo; direita: só a sístole. A faixa cinza é a região ignorada e a linha tracejada é o pico.

| Sinal | Pico ciclo | Pico sístole |
|---|---|---|
| (a) Normal | 110,0 Hz | 143,6 Hz |
| (b) Still | 124,0 Hz | **122,2 Hz** |
| (c) VSD | 162,0 Hz | 162,5 Hz |

- **Still:** um pico **estreito e dominante** em 122 Hz, dentro da faixa de 90–170 Hz descrita no artigo de referência para o sopro musical de Still.
- **VSD:** pico em 162,5 Hz, mas o espectro é **largo** (muita energia de 170 a 350 Hz). O pico sozinho não descreve bem um sinal de banda larga, e é por isso que existem o centroide (pasta 43) e a energia por banda (pasta 44).
- **Normal:** o "pico" da sístole vem de um espectro de amplitude **minúscula** (RMS 1,14%), ou seja, das ondulações do traço.

---

## 3. Como regenerar as imagens

```bash
python resultados/explicacoes/42_analise__freq_pico/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_pico_nos_sinais.png`](01_pico_nos_sinais.png) | Espectro, região ignorada e pico — ciclo e sístole |
