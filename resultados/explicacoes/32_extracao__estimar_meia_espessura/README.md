# `_estimar_meia_espessura`: explicação passo a passo

> **Arquivo:** `src/extracao_audio.py`, método `ExtratorSinalAudio._estimar_meia_espessura`
> **Etapa do pipeline:** Requisito 2, Etapa 3b (usada no refinamento de picos de `extrair_curva_1d`)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. Para que serve

No refinamento de picos (pasta 35), o ponto extraído é empurrado até `topo + meia_espessura`, o centro do traço na ponta do pico. Também decide **quais colunas** refinar: só aquelas cuja extensão vertical passa de `2 · meia_espessura + 2`. Esta função mede essa meia espessura a partir da própria máscara.

---

## 2. Código completo

```python
@staticmethod
def _estimar_meia_espessura(mascara_curva) -> float:
    distancia_ate_borda = distance_transform_edt(mascara_curva)
    raio_maximo_por_coluna = distancia_ate_borda.max(axis=0)
    raios_das_colunas_com_curva = raio_maximo_por_coluna[raio_maximo_por_coluna > 0]
    if len(raios_das_colunas_com_curva) == 0:
        return 1.0
    raio_tipico = float(np.percentile(raios_das_colunas_com_curva, 25))
    return max(raio_tipico - 1.0, 1.0)
```

1. **`distance_transform_edt`:** para cada pixel da curva, a distância euclidiana até o pixel de fundo mais próximo. No **eixo central** do traço esse valor é a meia espessura (+ ~1 do pixel central).
2. **`max(axis=0)`:** o maior valor de cada coluna, o "raio" do traço ali.
3. **Percentil 25:** um valor típico que ignora as colunas onde o raio **infla** (cruzamentos, trechos onde a curva dobra sobre si mesma).
4. **`− 1`** compensa o pixel central; **`max(…, 1.0)`** garante pelo menos 1 px.

**Por que não medir a extensão vertical por coluna?** Num trecho inclinado, um traço fino ocupa muitos pixels na vertical. Mediria "espesso" onde a curva é só **íngreme**, um erro grave no VSD, cheio de oscilações rápidas. A transformada de distância mede **perpendicular** ao traço, independente da inclinação.

---

## 3. Passo a passo com imagens

### A transformada de distância

![Transformada — Normal](01_transformada_de_distancia_normal.png)

**Imagens:** [`01_transformada_de_distancia_normal.png`](01_transformada_de_distancia_normal.png), [`_still`](01_transformada_de_distancia_still.png), [`_vsd`](01_transformada_de_distancia_vsd.png)

- **01a (zoom):** cada pixel da curva colorido pela distância à borda. O **miolo** do traço é o valor mais alto (amarelo) e as bordas valem 1 (roxo).
- **01b:** raio máximo por coluna. A maior parte fica num patamar baixo; os **picos** são colunas onde o traço se dobra ou se sobrepõe (raio inflado). A linha vermelha é o percentil 25.
- **01c:** histograma dos raios. O resultado `max(p25 − 1, 1)` dá **1,00 px nos três painéis**: os traços da `Figure1.png` são finos (~2–3 px), e o piso de 1 px é o que vale.

### Validação com traços sintéticos

![Traços sintéticos](02_tracos_sinteticos.png)

**Imagem:** [`02_tracos_sinteticos.png`](02_tracos_sinteticos.png)

Ondas suaves com espessura vertical conhecida:

| Espessura | Estimativa | Ideal (esp − 1)/2 |
|---|---|---|
| 3 px | 1,00 | 1 |
| 5 px | 1,24 | 2 |
| 7 px | 2,16 | 3 |
| 9 px | 3,12 | 4 |

A estimativa **cresce com a espessura**, mas fica **abaixo** do ideal. O percentil 25 escolhe de propósito as colunas mais "finas" (os trechos inclinados, onde a espessura perpendicular é menor que a vertical). Para o refinamento isso é conservador: empurrar o ponto um pouco menos para fora é mais seguro que passar da borda do traço.

---

## 4. Como regenerar as imagens

```bash
python resultados/explicacoes/32_extracao__estimar_meia_espessura/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_transformada_de_distancia_normal.png`](01_transformada_de_distancia_normal.png) | EDT, raio por coluna, histograma — (a) |
| [`01_transformada_de_distancia_still.png`](01_transformada_de_distancia_still.png) | Idem — (b) |
| [`01_transformada_de_distancia_vsd.png`](01_transformada_de_distancia_vsd.png) | Idem — (c) |
| [`02_tracos_sinteticos.png`](02_tracos_sinteticos.png) | Estimativa para espessuras conhecidas |
