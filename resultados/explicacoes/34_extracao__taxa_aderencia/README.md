# `_taxa_aderencia`: explicação passo a passo

> **Arquivo:** `src/extracao_audio.py`, método `ExtratorSinalAudio._taxa_aderencia`
> **Etapa do pipeline:** Requisito 2, Etapa 3b (métrica de qualidade da extração)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. O que faz

Mede que fração das colunas tem o ponto extraído **caindo em cima de um pixel real da curva**:

```python
@staticmethod
def _taxa_aderencia(mascara_curva, y_refinado) -> float:
    altura = mascara_curva.shape[0]
    colunas_com_curva = np.where(mascara_curva.any(axis=0))[0]
    acertos = 0
    for x in colunas_com_curva:
        linha = int(np.clip(round(y_refinado[x]), 0, altura - 1))
        if mascara_curva[linha, x]:
            acertos += 1
    return acertos / max(len(colunas_com_curva), 1)
```

1. Considera só as colunas que **têm** curva (`any(axis=0)`); as interpoladas não contam.
2. Arredonda `y_refinado[x]` para a linha de pixel mais próxima. O `np.clip` evita um índice fora da imagem.
3. Conta como acerto se aquele pixel for `True` na máscara.
4. `max(..., 1)` evita dividir por zero numa máscara vazia.

É uma métrica **de sanidade**: se a extração ou o refinamento puxarem o ponto para fora do traço (por exemplo, no meio de um pico vertical, onde o centroide cai no "vazio" entre a subida e a descida), a taxa cai.

---

## 2. Passo a passo com imagens

### Nos três painéis

![Aderência — Normal](01_aderencia_normal.png)

**Imagens:** [`01_aderencia_normal.png`](01_aderencia_normal.png), [`01_aderencia_still.png`](01_aderencia_still.png), [`01_aderencia_vsd.png`](01_aderencia_vsd.png)

A máscara da curva em cinza; cada coluna é um ponto verde (acerto) ou vermelho (erro). Nos três painéis: **100% de aderência**. Todo ponto extraído está sobre o traço, inclusive nos picos de S1/S2 e nas oscilações densas do VSD.

### Sensibilidade

![Sensibilidade](02_sensibilidade.png)

**Imagem:** [`02_sensibilidade.png`](02_sensibilidade.png)

Para mostrar que a métrica realmente discrimina, a curva extraída do painel (a) foi **deslocada artificialmente** de −6 a +6 px. A aderência cai rápido:

| Deslocamento | −4 | −2 | −1 | 0 | +1 | +2 | +4 |
|---|---|---|---|---|---|---|---|
| Aderência | 11,3% | 30,2% | 93,1% | **100%** | 88,4% | 30,3% | 12,2% |

O traço tem ~3 px de altura na mediana das colunas, então um erro de 2 px já tira o ponto do traço em 70% das colunas. Os ~10% que sobram com deslocamentos grandes vêm dos trechos quase verticais (picos), onde o traço ocupa dezenas de pixels na mesma coluna. Um resultado de 100% indica que o erro vertical fica **dentro do traço** em todas as colunas.

---

## 3. Como regenerar as imagens

```bash
python resultados/explicacoes/34_extracao__taxa_aderencia/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_aderencia_normal.png`](01_aderencia_normal.png) | Acertos/erros por coluna — (a) |
| [`01_aderencia_still.png`](01_aderencia_still.png) | Idem — (b) |
| [`01_aderencia_vsd.png`](01_aderencia_vsd.png) | Idem — (c) |
| [`02_sensibilidade.png`](02_sensibilidade.png) | Aderência × deslocamento artificial |
