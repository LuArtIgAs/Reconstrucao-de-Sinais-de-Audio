# `_rms_pct`: explicação passo a passo

> **Arquivo:** `src/analise_espectral.py`, método `AnalisadorAudio._rms_pct`
> **Etapa do pipeline:** análise do Requisito 2 (métricas `rms_ciclo_pct` e `rms_sistole_pct`)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. O que faz

$$RMS = \sqrt{\frac{1}{N}\sum x_n^2} \times 100\%$$

```python
@staticmethod
def _rms_pct(sinal) -> float:
    if len(sinal) == 0:
        return 0.0
    return float(np.sqrt(np.mean(sinal**2)) * 100.0)
```

Eleva cada amostra ao quadrado (todos os valores ficam positivos), tira a média (energia média por amostra) e a raiz (volta à unidade original). O `× 100` converte a fração de 100% em **porcentagem do fundo de escala do gráfico**, porque o sinal de entrada é o `sinal_5khz_fisico`.

---

## 2. Passo a passo com imagens

### Nos sinais reais

![RMS dos sinais](01_rms_dos_sinais.png)

**Imagem:** [`01_rms_dos_sinais.png`](01_rms_dos_sinais.png)

O sinal (cor), `x² / 100` (área cinza) e o nível RMS (tracejado ±):

| Sinal | RMS ciclo | RMS sístole |
|---|---|---|
| (a) Normal | 11,16% | **1,14%** |
| (b) Still | 8,54% | 4,78% |
| (c) VSD | 17,92% | **23,38%** |

A sístole é onde os três diferem:
- **Normal:** sístole quase silenciosa, RMS 10 vezes menor que o do ciclo (dominado por S1/S2).
- **Still:** sopro leve, ~4× o Normal.
- **VSD:** o sopro é **mais intenso que o resto do ciclo**: RMS da sístole > RMS do ciclo.

### RMS × pico

![RMS vs pico](02_rms_vs_pico.png)

**Imagem:** [`02_rms_vs_pico.png`](02_rms_vs_pico.png)

Três sinais com o **mesmo pico** (0,5):
- senoide: RMS = 0,5/√2 = **35,4%**;
- onda quadrada: RMS = **50%** (fica o tempo todo no pico);
- pulso curto: RMS = **11,2%** (energia concentrada num instante).

O RMS mede **energia média**, não o valor máximo. É por isso que distingue um sopro **contínuo** (VSD) de batidas **isoladas** (S1/S2), mesmo quando os picos são parecidos.

---

## 3. Como regenerar as imagens

```bash
python resultados/explicacoes/41_analise__rms_pct/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_rms_dos_sinais.png`](01_rms_dos_sinais.png) | Sinal, x² e RMS dos 3 casos |
| [`02_rms_vs_pico.png`](02_rms_vs_pico.png) | Mesma amplitude, RMS diferentes |
