# `_janela_sistole`, `_recortar_sistole` e `_limitar`: explicação passo a passo

> **Arquivo:** `src/analise_espectral.py`, métodos `AnalisadorAudio._janela_sistole`, `AnalisadorAudio._recortar_sistole` e a função `_limitar`
> **Etapa do pipeline:** análise do Requisito 2 (isola o trecho entre S1 e S2)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. Por que isolar a sístole

A **sístole** é o intervalo entre S1 e S2. É **nela** que os três casos diferem: silêncio (Normal), tom musical (Still) e sopro de banda larga (VSD). No ciclo completo, S1 e S2, que são parecidos nos três, dominam a energia e escondem essa diferença.

---

## 2. Código completo

```python
JANELA_SISTOLE_S = {
    "normal": (0.160, 0.355),
    "still":  (0.165, 0.345),
    "vsd":    (0.115, 0.355),
}

def _janela_sistole(self, resultado):
    return self.JANELA_SISTOLE_S.get(resultado.roi.nome, (0.0, resultado.roi.duracao_s))

def _recortar_sistole(self, resultado):
    sinal = resultado.sinal_5khz_fisico
    fs = resultado.fs
    t_inicio, t_fim = self._janela_sistole(resultado)
    amostra_inicio = int(round(t_inicio * fs))
    amostra_fim = int(round(t_fim * fs))
    inicio = _limitar(amostra_inicio, 0, len(sinal))
    fim = _limitar(amostra_fim, inicio, len(sinal))
    return sinal[inicio:fim]

def _limitar(valor, minimo, maximo):
    return max(minimo, min(valor, maximo))
```

- **As janelas são fixas**, definidas olhando a figura (em segundos relativos ao início de cada trecho), não detectadas automaticamente.
- **`.get(..., (0, duração))`:** um sinal com outro nome (por exemplo, nos testes sintéticos) usa o trecho inteiro.
- **Segundos → amostra:** a amostra n acontece em n / fs, logo n = t · fs.

---

## 3. Passo a passo com imagens

### O recorte

![Recorte](01_recorte.png)

**Imagem:** [`01_recorte.png`](01_recorte.png)

Em cinza, o sinal completo; em cor, o recorte; a faixa sombreada é a janela.

| Sinal | Janela (s) | Amostras | Tamanho |
|---|---|---|---|
| (a) Normal | 0,160 – 0,355 | [800, 1775) | 975 |
| (b) Still | 0,165 – 0,345 | [825, 1725) | 900 |
| (c) VSD | 0,115 – 0,355 | [575, 1775) | 1200 |

A janela do VSD começa mais cedo porque o sopro começa logo depois do S1.

### A proteção dos índices

![_limitar](02_limitar.png)

**Imagem:** [`02_limitar.png`](02_limitar.png)

`_limitar` "prende" um valor num intervalo. No recorte:
- `inicio = _limitar(inicio, 0, len)`: nunca negativo nem além do fim;
- `fim = _limitar(fim, inicio, len)`: nunca **antes do início**.

Uma janela totalmente fora do sinal vira `sinal[len:len]`, um **array vazio**, em vez de lançar erro ou (pior) produzir um recorte com índices negativos, que em Python contariam a partir do fim. As funções seguintes (`_espectro_fft`, `_rms_pct`…) tratam o array vazio devolvendo 0.

---

## 4. Onde é usado

- `calcular_metricas` → todas as métricas `*_sistole_*` (pasta 46);
- `_salvar_comparativo_fft` → painel "Apenas Sístole" (pasta 49);
- `salvar_comparativo_formas_onda` → faixa sombreada da janela (pasta 49).

---

## 5. Como regenerar as imagens

```bash
python resultados/explicacoes/45_analise__janela_e_recorte_sistole/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_recorte.png`](01_recorte.png) | Janela sistólica nos 3 sinais |
| [`02_limitar.png`](02_limitar.png) | Exemplos de `_limitar` |
