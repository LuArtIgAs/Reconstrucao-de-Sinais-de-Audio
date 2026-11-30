# `filtrar_estrutura`: explicação passo a passo

> **Arquivo:** `src/extracao_audio.py`, método `ExtratorSinalAudio.filtrar_estrutura`
> **Etapa do pipeline:** Requisito 2, **Etapa 3** (filtragem espacial com o Requisito 1)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. O que faz

```python
def filtrar_estrutura(self, mapa_curva_limpa):
    mapa_suavizado = self.filtro.gaussiano(
        mapa_curva_limpa, tamanho=self.tamanho_gauss, sigma=self.sigma_gauss)   # 3, 0.8
    _, _, magnitude_sobel = self.filtro.sobel(mapa_suavizado)
    laplaciano = self.filtro.laplaciano(mapa_suavizado)
    return mapa_suavizado, magnitude_sobel, laplaciano
```

Aplica os três filtros do Requisito 1 ao mapa da curva isolada. `self.filtro` é um `FiltroEspacial`, então **todas as correlações usam o código feito à mão** (pastas 10 a 21).

| Saída | Para quê |
|---|---|
| `mapa_suavizado` (Gaussiano 3 × 3, σ = 0,8) | **alimenta a extração de y(x)** (pasta 35) |
| `magnitude_sobel` | diagnóstico visual (`07_sobel_magnitude_req1.png`) |
| `laplaciano` | diagnóstico visual (`08_laplaciano_req1.png`) |

Sobel e Laplaciano são calculados **sobre o suavizado**, não sobre o mapa cru: assim respondem menos ao serrilhado dos pixels (pasta 21).

---

## 2. Passo a passo com imagens

### As três saídas

![Três saídas — Normal](01_tres_saidas_normal.png)

**Imagens:** [`01_tres_saidas_normal.png`](01_tres_saidas_normal.png), [`01_tres_saidas_still.png`](01_tres_saidas_still.png), [`01_tres_saidas_vsd.png`](01_tres_saidas_vsd.png)

- **01a:** a entrada `mapa_curva_limpa`: proeminência azul só nos pixels da curva, fundo 0.
- **01b:** o Gaussiano. O traço fica levemente mais largo e com intensidade contínua.
- **01c:** a magnitude de Sobel. O traço vira um **par de linhas** (as duas bordas: de cima e de baixo, ou da esquerda e da direita nos trechos verticais) com um vale no meio.
- **01d:** o Laplaciano. O **miolo** do traço fica **negativo** (azul: é um máximo local de intensidade) e as **bordas positivas** (vermelho).

### Um corte vertical

![Corte vertical](02_corte_vertical.png)

**Imagem:** [`02_corte_vertical.png`](02_corte_vertical.png)

Na coluna x = 400 do painel (a), num trecho calmo da curva:
- **preto (entrada):** um traço com ~4 px de altura, pico ~93 em y = 110.
- **azul (Gaussiano):** um sino suave com o **mesmo centro** (y = 110), um pouco mais largo e mais baixo (~74). A área se conserva, porque os pesos somam 1.
- **laranja (Sobel):** **dois picos**, um em cada borda do traço, e um mínimo exatamente no centro.
- **verde (Laplaciano):** **negativo no centro** e positivo nos dois lados, a assinatura de um "cume".

O Gaussiano mantém a posição e torna a intensidade contínua: é o que o centroide precisa para medir o centro do traço com precisão subpixel.

---

## 3. Como regenerar as imagens

```bash
python resultados/explicacoes/30_extracao__filtrar_estrutura/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_tres_saidas_normal.png`](01_tres_saidas_normal.png) | Entrada e 3 filtros — (a) |
| [`01_tres_saidas_still.png`](01_tres_saidas_still.png) | Idem — (b) |
| [`01_tres_saidas_vsd.png`](01_tres_saidas_vsd.png) | Idem — (c) |
| [`02_corte_vertical.png`](02_corte_vertical.png) | Uma coluna vista pelos três filtros |
