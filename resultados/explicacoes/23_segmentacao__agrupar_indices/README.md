# `SegmentadorGraficos._agrupar_indices`: explicação passo a passo

> **Arquivo:** `src/segmentacao.py`, método `SegmentadorGraficos._agrupar_indices`
> **Etapa do pipeline:** Requisito 2, Etapa 1 (usado na detecção de painéis e de linhas de grade)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. O problema

Várias etapas da segmentação fazem um teste linha a linha ou coluna a coluna ("esta linha não é branca?", "esta coluna tem muitos pixels de grade?") e guardam os índices que passaram, com `np.where(...)[0]`. O resultado é uma lista plana:

```
[31, 32, 33, 98, 99, 165, 166, 232, ...]
```

Essa lista não diz quantos objetos existem. Mas se você olhar os números, eles formam **blocos**: 31–33 é uma linha de grade de 3 px de espessura, 98–99 é outra, e assim por diante. Entre um bloco e o próximo há um **salto** grande.

`_agrupar_indices` encontra esses blocos. Recebe a lista plana e devolve uma lista de grupos, um por objeto:

```
[[31, 32, 33], [98, 99], [165, 166], [232], ...]
```

Depois disso, quem chamou pode medir cada objeto: onde começa (`g[0]`), onde termina (`g[-1]`), qual a altura (`len(g)`) e qual o centro (`np.mean(g)`, ver pasta 24).

---

## 2. A ideia central: distância e folga

Para decidir se dois índices vizinhos pertencem ao mesmo objeto, a função olha a **distância** entre eles, `b − a`:

| Distância | Significado | Pixels faltando no meio |
|---|---|---|
| 1 | colados (`4, 5`) | 0 |
| 2 | um buraco de 1 px (`2, 4`: falta o 3) | 1 |
| 3 | um buraco de 2 px (`5, 8`: faltam 6 e 7) | 2 |
| *d* | | *d* − 1 |

A **folga** é a maior distância que ainda conta como "mesmo objeto":

- `distância <= folga`: continua no grupo atual.
- `distância > folga`: o salto é grande demais, começa um grupo novo.

Atenção ao detalhe: a folga mede **distância**, não o tamanho do buraco. Com `folga = 2`, o maior buraco tolerado é de **1 px**. Com `folga = 5`, é de **4 px**. Em geral, o buraco tolerado é `folga − 1`.

Com `folga = 1` só índices colados ficam juntos; qualquer pixel faltando já divide o objeto. A folga maior que 1 existe porque imagens reais têm imperfeições: anti-aliasing, compressão JPEG e linhas finas que somem por 1 px em algumas posições. Sem tolerância, uma linha de grade "quebrada" viraria dois objetos.

---

## 3. Código completo, linha a linha

```python
@staticmethod
def _agrupar_indices(indices: np.ndarray, folga: int = 2) -> list[np.ndarray]:
    if len(indices) == 0:                       # (1) nada passou no teste: zero grupos
        return []
    grupos = []                                 # (2) grupos já fechados
    grupo_atual = [indices[0]]                  # (3) o primeiro índice abre o primeiro grupo
    for indice in indices[1:]:                  # (4) percorre os demais, em ordem
        distancia = indice - grupo_atual[-1]    # (5) compara com o ÚLTIMO do grupo atual
        if distancia <= folga:                  # (6) perto o bastante: mesmo objeto
            grupo_atual.append(indice)
        else:                                   # (7) salto grande: fecha o grupo e abre outro
            grupos.append(np.array(grupo_atual))
            grupo_atual = [indice]
    grupos.append(np.array(grupo_atual))        # (8) fecha o último grupo
    return grupos
```

- **(1)** Sem esse teste, `indices[0]` em (3) lançaria `IndexError` numa lista vazia. Isso acontece de verdade quando nenhuma coluna passa no limiar.
- **(3)** O grupo atual nunca está vazio, então `grupo_atual[-1]` em (5) é sempre válido.
- **(5)** A comparação é com o **último** elemento do grupo, ou seja, com o vizinho imediato na lista. Não é com o primeiro elemento do grupo. A seção 5 mostra a consequência disso.
- **(7)** O grupo só vai para `grupos` quando aparece um salto que o encerra.
- **(8)** O último grupo nunca encontra um salto depois dele, porque a lista acaba antes. Sem essa linha, ele seria perdido. Esquecer esse `append` final é um erro clássico neste tipo de laço.

Cada grupo é convertido em `np.ndarray` para que quem chama possa usar `np.mean(g)`, `g[0]`, `g[-1]` e `len(g)` diretamente.

---

## 4. Execução à mão

Lista do exemplo **01c** abaixo: `[1, 2, 4, 5, 6, 12, 13, 17, 18, 19, 20]`, com `folga = 2`.

| `indice` | último do grupo | distância | `<= 2`? | ação | `grupo_atual` depois | `grupos` fechados |
|---|---|---|---|---|---|---|
| (início) | | | | abre com 1 | `[1]` | `[]` |
| 2 | 1 | 1 | sim | junta | `[1, 2]` | `[]` |
| 4 | 2 | 2 | sim | junta (buraco de 1 px tolerado) | `[1, 2, 4]` | `[]` |
| 5 | 4 | 1 | sim | junta | `[1, 2, 4, 5]` | `[]` |
| 6 | 5 | 1 | sim | junta | `[1, 2, 4, 5, 6]` | `[]` |
| 12 | 6 | 6 | **não** | fecha, abre | `[12]` | `[[1,2,4,5,6]]` |
| 13 | 12 | 1 | sim | junta | `[12, 13]` | `[[1,2,4,5,6]]` |
| 17 | 13 | 4 | **não** | fecha, abre | `[17]` | `[[1,2,4,5,6], [12,13]]` |
| 18, 19, 20 | … | 1 | sim | junta | `[17, 18, 19, 20]` | `[[1,2,4,5,6], [12,13]]` |
| (fim) | | | | linha (8): fecha | | `[[1,2,4,5,6], [12,13], [17,18,19,20]]` |

Resultado: **3 grupos**. A lista é percorrida uma única vez, então o custo é O(n).

---

## 5. Exemplos com imagem

![Exemplos](01_exemplos.png)

**Imagem:** [`01_exemplos.png`](01_exemplos.png)

Cada quadrado é um índice, e a cor indica o grupo. O número acima de cada par é a distância entre eles. Em **vermelho** estão as distâncias maiores que a folga, que são os pontos onde a lista é cortada.

- **01a** `[3, 4, 5, 9, 10]`, folga 2: o salto 5 → 9 tem distância 4 (faltam 6, 7, 8), maior que 2, então corta. Resultado: `[[3, 4, 5], [9, 10]]`.
- **01b** a mesma lista com folga 4: agora 4 ≤ 4 e **tudo vira um grupo só**. A lista é a mesma; só a folga mudou o que conta como "buraco". Por isso a folga tem que ser escolhida olhando a imagem (seção 7).
- **01c** uma linha de grade "quebrada": entre 2 e 4 falta 1 px (distância 2), e isso é tolerado. É o caso de uso típico da folga. É a lista da execução à mão da seção 4.
- **01d** **encadeamento**: `[0, 2, 4, 6, 8, 10]` com folga 2 vira **um grupo** que vai de 0 a 10. Nenhum par vizinho passa da folga, então o grupo nunca é cortado, embora 0 e 10 estejam a 10 px de distância. A função não limita a largura de um grupo, só o tamanho dos buracos dentro dele.

O encadeamento é o comportamento desejado aqui: um painel de 200 px de altura é um grupo só, por maior que seja. Mas ele explica por que a folga não pode ser grande demais. Se uma imagem tivesse ruído espalhado a cada 2 px entre duas linhas de grade, as duas linhas seriam emendadas num único grupo.

---

## 6. Uso real: linhas de grade

![Uso real](02_uso_real_grade.png)

**Imagem:** [`02_uso_real_grade.png`](02_uso_real_grade.png)

O gráfico de baixo mostra, para cada coluna do painel (a), a fração de pixels que parecem grade (cinza e escuros). 21 colunas ficam acima do limiar de 45% (linha laranja). Elas aparecem em blocos de 1 a 3 colunas, porque cada linha de grade tem de 1 a 3 px de espessura.

Com `folga = 2`, cada bloco vira **um grupo** (uma cor): **21 colunas → 11 grupos** = 2 eixos + 9 linhas internas. Em seguida, `_centros_dos_grupos` (pasta 24) reduz cada grupo a uma posição, como 32,0 ou 98,5, que é usada na calibração do eixo do tempo.

---

## 7. Folgas usadas no projeto

A folga certa fica entre dois limites: ela precisa ser **maior** que os buracos que aparecem dentro de um objeto e **menor** que a distância entre dois objetos diferentes.

| Onde | Constante | Folga | Buraco máximo tolerado | Distância entre objetos | Por quê |
|---|---|---|---|---|---|
| `detectar_faixas_paineis` | `FOLGA_LINHAS_PAINEL` | 5 | 4 px | ~30 px entre painéis | tolera linhas claras dentro de um painel sem emendar painéis vizinhos |
| `_detectar_area_util` (grade, colunas e linhas) | `FOLGA_GRADE` | 2 | 1 px | ~28–66 px entre linhas de grade | uma linha de 1–3 px com falha de 1 px vira 1 grupo |

Nos dois casos sobra uma margem grande dos dois lados, então pequenas variações na imagem não mudam o resultado.

---

## 8. Pré-condições e casos de borda

- **A entrada precisa estar em ordem crescente.** A função não ordena nada. Com uma lista fora de ordem, a distância pode dar negativa, e qualquer valor negativo é `<= folga`, então índices distantes acabariam no mesmo grupo. No projeto isso nunca acontece, porque a entrada sempre vem de `np.where(...)[0]`, que devolve os índices em ordem crescente.
- **Índices repetidos** dão distância 0 e ficam no mesmo grupo. Isso também não acontece com `np.where`.
- **Lista vazia** → `[]`. Quem chama precisa tratar "nenhum grupo" (por exemplo, `detectar_faixas_paineis` lança `RuntimeError` se não encontrar 3 painéis).
- **Um único índice** → `[array([i])]`, um grupo de tamanho 1. Uma linha de grade de 1 px é um grupo válido.
- **Método estático:** não usa `self`, então pode ser chamado como `SegmentadorGraficos._agrupar_indices(...)` e testado isoladamente.

---

## 9. Como regenerar as imagens

```bash
python resultados/explicacoes/23_segmentacao__agrupar_indices/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_exemplos.png`](01_exemplos.png) | Quatro listas: corte, efeito da folga, buraco tolerado e encadeamento |
| [`02_uso_real_grade.png`](02_uso_real_grade.png) | 21 colunas de grade → 11 grupos no painel (a) |
