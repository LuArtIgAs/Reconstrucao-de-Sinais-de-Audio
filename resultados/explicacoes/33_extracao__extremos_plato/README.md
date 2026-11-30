# `_extremos_plato`: explicação passo a passo

> **Arquivo:** `src/extracao_audio.py`, método `ExtratorSinalAudio._extremos_plato`
> **Etapa do pipeline:** Requisito 2, Etapa 3b (detecta picos e vales para o refinamento em `extrair_curva_1d`)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. O problema

Um teste ingênuo de mínimo local é `v[i−1] > v[i] < v[i+1]`. Ele falha em **platôs**: em `[5, 3, 3, 3, 5]` nenhum `3` isolado é menor que os **dois** vizinhos. Na curva extraída de uma imagem, platôs são comuns: o topo de um pico desenhado com pixels costuma ter 2–3 colunas na mesma altura.

---

## 2. Código completo

```python
@staticmethod
def _extremos_plato(valores, tol=1e-6):
    n = len(valores)
    eh_min = np.zeros(n, dtype=bool)
    eh_max = np.zeros(n, dtype=bool)
    i = 0
    while i < n:
        j = i
        while j + 1 < n and abs(valores[j + 1] - valores[i]) <= tol:
            j += 1                                        # j = fim do platô
        tem_vizinhos = i > 0 and j < n - 1
        if tem_vizinhos:
            desce_e_sobe = valores[i] < valores[i - 1] - tol and valores[j] < valores[j + 1] - tol
            sobe_e_desce = valores[i] > valores[i - 1] + tol and valores[j] > valores[j + 1] + tol
            if desce_e_sobe:
                eh_min[i : j + 1] = True
            elif sobe_e_desce:
                eh_max[i : j + 1] = True
        i = j + 1
    return eh_min, eh_max
```

A série é percorrida **em blocos** de valores iguais (dentro de `tol`):
1. `i` é o início do bloco; o laço interno avança `j` até o último valor igual.
2. O bloco `[i, j]` é comparado com o vizinho **antes** dele (`i − 1`) e o vizinho **depois** (`j + 1`).
3. Se os dois vizinhos forem maiores, o bloco inteiro é mínimo; se os dois forem menores, é máximo.
4. Pula para `j + 1`, o próximo bloco.

Um ponto isolado é só um bloco de tamanho 1, e o teste vira o ingênuo. Blocos nas **pontas** da série nunca são marcados (`tem_vizinhos`), porque falta um lado para comparar.

---

## 3. Passo a passo com imagens

### Exemplos

![Exemplos](01_exemplos.png)

**Imagem:** [`01_exemplos.png`](01_exemplos.png)

- **01a** `[5, 3, 1, 3, 5]`: mínimo simples em 1.
- **01b** `[5, 3, 3, 3, 5]`: **os três `3` são mínimos**. O teste ingênuo não acharia nada.
- **01c** `[1, 3, 3, 3, 5]`: um **degrau** (sobe, platô, sobe). Antes do platô o vizinho é menor e depois é maior, então não é extremo.
- **01d** série mista: platôs de mínimo e de máximo, e as pontas sem marcação.

### No sinal real

![Uso no sinal](02_uso_no_sinal.png)

**Imagem:** [`02_uso_no_sinal.png`](02_uso_no_sinal.png)

O trecho do S1 no painel (a), arredondado para pixels. **Atenção ao eixo:** em coordenadas de imagem, **y cresce para baixo**. Por isso:
- um **pico do sinal** (ponto mais alto da curva) é um **mínimo de y** (triângulo azul);
- um **vale do sinal** é um **máximo de y** (triângulo vermelho).

O eixo y do gráfico está invertido para parecer com a imagem. Os topos planos de 2 colunas são marcados por inteiro.

### Como `extrair_curva_1d` usa

```python
minimo_centroide, maximo_centroide = self._extremos_plato(y_centroide)
minimo_topo, _ = self._extremos_plato(y_topo)
_, maximo_base = self._extremos_plato(y_base)
```

Três séries, três perguntas: o **centroide** tem um extremo aqui? O **topo** do traço tem um pico aqui? A **base** tem um vale aqui? (pasta 35)

---

## 4. Como regenerar as imagens

```bash
python resultados/explicacoes/33_extracao__extremos_plato/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_exemplos.png`](01_exemplos.png) | Quatro séries de teste |
| [`02_uso_no_sinal.png`](02_uso_no_sinal.png) | Picos e vales do S1 em coordenadas de imagem |
