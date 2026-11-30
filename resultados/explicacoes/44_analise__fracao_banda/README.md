# `_fracao_banda`: explicação passo a passo

> **Arquivo:** `src/analise_espectral.py`, método `AnalisadorAudio._fracao_banda`
> **Etapa do pipeline:** análise do Requisito 2 (métricas `energia_*_hz_pct`)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. O que faz

Percentual da energia total que cai num intervalo de frequências `[f_min, f_max)`:

```python
@staticmethod
def _fracao_banda(freqs, energia, banda, energia_total) -> float:
    if len(freqs) == 0:
        return 0.0
    f_min, f_max = banda
    mascara = (freqs >= f_min) & (freqs < f_max)
    return float(np.sum(energia[mascara]) / energia_total * 100.0)
```

Intervalo **fechado à esquerda e aberto à direita**: uma frequência exatamente em 170 Hz conta para 170–500, nunca para as duas bandas.

### As bandas

Definidas a partir do artigo de referência (Tomas et al., 2011):

| Constante | Faixa | Significado |
|---|---|---|
| `BANDA_BAIXA` | 10–80 Hz | baixas frequências |
| `BANDA_STILL` | 90–170 Hz | tom musical do sopro de Still |
| `BANDA_VSD` | 170–500 Hz | sopro de banda larga do VSD |

As bandas **não cobrem tudo** (faltam 0–10, 80–90 e > 500 Hz), então as três frações não somam 100%.

---

## 2. Passo a passo com imagem

![Bandas nos sinais](01_bandas_nos_sinais.png)

**Imagem:** [`01_bandas_nos_sinais.png`](01_bandas_nos_sinais.png)

Esquerda: energia da sístole com as bandas coloridas (cinza, verde, vermelho). Direita: o percentual de cada uma.

| Sinal | 10–80 Hz | 90–170 Hz | 170–500 Hz |
|---|---|---|---|
| (a) Normal | 12,9% | 73,0% | 10,4% |
| (b) Still | 3,2% | **86,6%** | 3,4% |
| (c) VSD | 2,6% | 25,8% | **69,7%** |

- **Still:** 86,6% da energia na banda de Still. É o tom musical, como descrito no artigo.
- **VSD:** 69,7% acima de 170 Hz. É o sopro de banda larga.
- **Normal:** 73% na banda 90–170 Hz parece "Still", mas é uma **fração de quase nada**: a energia absoluta da sístole Normal é minúscula (repare no eixo y: ~6×10⁻⁵, contra ~9×10⁻⁴ no Still e ~2×10⁻² no VSD; RMS 1,14%). **Frações de energia sempre devem ser lidas junto com o RMS** (pasta 41).

---

## 3. Como regenerar as imagens

```bash
python resultados/explicacoes/44_analise__fracao_banda/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_bandas_nos_sinais.png`](01_bandas_nos_sinais.png) | Energia por banda na sístole dos 3 sinais |
