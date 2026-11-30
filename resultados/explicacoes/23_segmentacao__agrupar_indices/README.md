# `SegmentadorGraficos._agrupar_indices`: explicação passo a passo

> **Arquivo:** `src/segmentacao.py`, método `SegmentadorGraficos._agrupar_indices`
> **Etapa do pipeline:** Requisito 2, Etapa 1 (usado na detecção de painéis e de linhas de grade)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. O problema

Várias etapas produzem uma lista de **índices** que passaram num teste ("linhas não brancas", "colunas com muitos pixels de grade"). Mas o que interessa são **objetos**: um painel, uma linha de grade. Um objeto ocupa vários índices **seguidos**, e objetos diferentes ficam separados por um **buraco**. Esta função transforma a lista de índices em grupos.

---

## 2. Código completo

```python
@staticmethod
def _agrupar_indices(indices: np.ndarray, folga: int = 2) -> list[np.ndarray]:
    if len(indices) == 0:
        return []
    grupos = []
    grupo_atual = [indices[0]]
    for indice in indices[1:]:
        distancia = indice - grupo_atual[-1]
        if distancia <= folga:
            grupo_atual.append(indice)
        else:
            grupos.append(np.array(grupo_atual))
            grupo_atual = [indice]
    grupos.append(np.array(grupo_atual))
    return grupos
```

Percorre a lista **ordenada** e compara cada índice com o último do grupo atual. Se a distância for `<= folga`, continua no mesmo grupo; senão, fecha o grupo e começa outro. O último `append` fecha o grupo final, que ficaria esquecido sem ele.

---

## 3. Passo a passo com imagens

### Exemplos

![Exemplos](01_exemplos.png)

**Imagem:** [`01_exemplos.png`](01_exemplos.png)

Os números acima de cada par são as distâncias; em **vermelho**, as que excedem a folga e causam o corte.
- **01a** `[3, 4, 5, 9, 10]`, folga 2: o salto 5 → 9 (4) corta. Resultado: `[[3, 4, 5], [9, 10]]`.
- **01b** mesma lista, folga 4: agora 4 ≤ 4 e **tudo vira um grupo**. A folga decide o que é "buraco".
- **01c** uma linha de grade "quebrada" `[1, 2, 4, 5, 6, …]`: o buraco de 1 px entre 2 e 4 (distância 2) é tolerado. A folga existe para isto: anti-aliasing e falhas de 1 px não devem partir um objeto em dois.

### Uso real: linhas de grade

![Uso real](02_uso_real_grade.png)

**Imagem:** [`02_uso_real_grade.png`](02_uso_real_grade.png)

No painel (a), as colunas com mais de 45% de pixels de grade (gráfico de baixo) aparecem em blocos de 1 a 3 colunas (cada linha de grade tem 1–3 px de espessura). Com `folga = 2`, cada bloco vira **um grupo** (cores diferentes): 11 grupos = 2 eixos + 9 linhas internas.

### Folgas usadas no projeto

| Onde | Folga | Por quê |
|---|---|---|
| `detectar_faixas_paineis` | 5 | tolera falhas de até 5 px dentro de um painel; os espaços entre painéis têm ~30 px |
| `_detectar_area_util` (grade) | 2 | uma linha de grade de 1–3 px vira 1 grupo; linhas vizinhas estão a ~28–66 px |

---

## 4. Como regenerar as imagens

```bash
python resultados/explicacoes/23_segmentacao__agrupar_indices/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_exemplos.png`](01_exemplos.png) | Três listas e o efeito da folga |
| [`02_uso_real_grade.png`](02_uso_real_grade.png) | Grupos de colunas de grade no painel (a) |
