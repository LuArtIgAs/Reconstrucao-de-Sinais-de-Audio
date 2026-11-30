# `_contar_cruzamentos_zero` e `_zcr_hz`: explicação passo a passo

> **Arquivo:** `src/analise_espectral.py`, métodos `AnalisadorAudio._contar_cruzamentos_zero` e `AnalisadorAudio._zcr_hz`
> **Etapa do pipeline:** análise do Requisito 2 (métricas `zcr_ciclo_hz` e `zcr_sistole_hz`)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. O que fazem

**ZCR** (*zero-crossing rate*, taxa de cruzamentos por zero) é uma estimativa barata da frequência dominante, calculada no domínio do tempo, sem FFT.

```python
@staticmethod
def _contar_cruzamentos_zero(sinal) -> int:
    nao_zero = np.asarray(sinal, dtype=np.float64)
    nao_zero = nao_zero[nao_zero != 0.0]
    if len(nao_zero) < 2:
        return 0
    return int(np.sum(np.diff(np.signbit(nao_zero))))

@classmethod
def _zcr_hz(cls, sinal, duracao_s) -> float:
    if duracao_s <= 0.0:
        return 0.0
    return float(cls._contar_cruzamentos_zero(sinal) / (2.0 * duracao_s))
```

1. **Descarta os zeros exatos.** Uma amostra que só **encosta** no zero não é troca de sinal.
2. `np.signbit` → `True` para negativos. `np.diff` de booleanos → `True` onde o sinal muda. A soma conta as trocas.
3. **ZCR (Hz) = cruzamentos / (2 · duração).** Uma senoide de f Hz cruza o zero **2f vezes por segundo** (uma subindo e uma descendo por ciclo).

---

## 2. Passo a passo com imagens

### Exemplos

![Exemplos](01_exemplos.png)

**Imagem:** [`01_exemplos.png`](01_exemplos.png)

- `[1, −1, 2, −2, 3]`: **4 cruzamentos** (cada par troca de sinal).
- `[−1, 0, −1, −2]`: **0**. O zero é removido, sobra `[−1, −1, −2]`, sem troca. Sem esse cuidado, `signbit(0) = False` contaria duas trocas falsas.
- `[−1, 0, 0, 2, 0, −3]`: sem zeros fica `[−1, 2, −3]`, ou seja, **2** cruzamentos reais.

### Em uma senoide

![ZCR senoide](02_zcr_senoide.png)

**Imagem:** [`02_zcr_senoide.png`](02_zcr_senoide.png)

Senoide de 50 Hz em 0,5 s: 50 cruzamentos (pontos vermelhos, zoom em 0–0,1 s) → ZCR = 50 / (2 · 0,5) = **50 Hz**. A fórmula recupera a frequência.

### Nos sinais reais

![Sinais reais](03_sinais_reais.png)

**Imagem:** [`03_sinais_reais.png`](03_sinais_reais.png)

| Sinal | Cruz. (ciclo) | ZCR ciclo | Cruz. (sístole) | ZCR sístole |
|---|---|---|---|---|
| (a) Normal | 105 | 105,0 Hz | 45 | 115,4 Hz |
| (b) Still | 93 | 93,0 Hz | 36 | 100,0 Hz |
| (c) VSD | 154 | **154,0 Hz** | 93 | **193,8 Hz** |

A sístole tem 0,195 s no Normal, 0,180 s no Still e 0,240 s no VSD (`duracao_sistole_s = len(sístole) / fs`).

O VSD tem a ZCR mais alta, o que é coerente com o sopro de alta frequência. **Cuidado com o Normal:** a sístole dele é quase silêncio (RMS 1,14%), e o que cruza o zero são **pequenas ondulações** de 1–2 px do traço. A ZCR mede a frequência dessas ondulações, não um som audível. Por isso a análise combina a ZCR com RMS e energia por banda (pastas 41 e 44).

---

## 3. Como regenerar as imagens

```bash
python resultados/explicacoes/40_analise__cruzamentos_zero_e_zcr/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_exemplos.png`](01_exemplos.png) | Contagem com zeros exatos |
| [`02_zcr_senoide.png`](02_zcr_senoide.png) | Senoide de 50 Hz → ZCR 50 Hz |
| [`03_sinais_reais.png`](03_sinais_reais.png) | Cruzamentos nos 3 sinais |
