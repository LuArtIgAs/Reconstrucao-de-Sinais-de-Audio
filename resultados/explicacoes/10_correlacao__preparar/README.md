# `Correlacao2D._preparar`: explicação passo a passo

> **Arquivo:** `src/correlacao.py`, método `Correlacao2D._preparar`
> **Etapa do pipeline:** Requisito 1 (primeira etapa de `correlacionar` e `convolucionar`)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. Onde entra

```
correlacionar(imagem, kernel) ──► _preparar ──► _executar ──► _correlacionar_canal_*
convolucionar(imagem, kernel) ──► _preparar ──► (gira kernel) ──► _executar ──► ...
```

É a "alfândega" da correlação: tudo o que entra passa por aqui, e só sai em formato confiável.

---

## 2. Código completo

```python
@staticmethod
def _preparar(imagem, kernel) -> tuple[np.ndarray, np.ndarray]:
    img = np.asarray(imagem, dtype=np.float64)
    h = np.asarray(kernel, dtype=np.float64)

    if h.ndim != 2 or h.size == 0:
        raise ValueError("kernel deve ser uma matriz 2D não vazia.")
    if img.ndim == 3 and img.shape[2] == 4:
        img = img[:, :, :3]                       # RGBA → RGB
    if img.ndim not in (2, 3):
        raise ValueError("imagem deve ser 2D (cinza) ou 3D (H, W, C).")
    if img.ndim == 3 and img.shape[2] == 0:
        raise ValueError("imagem 3D deve possuir ao menos 1 canal.")
    return img, h
```

São três tarefas: **converter para float64**, **descartar o alfa** e **validar formas**.

---

## 3. Passo a passo com imagens

### Cada tipo de entrada

![Casos de entrada](01_casos_de_entrada.png)

**Imagem:** [`01_casos_de_entrada.png`](01_casos_de_entrada.png)

- `uint8 (H, W)` e `RGB (H, W, 3)` viram `float64` com o mesmo formato.
- `RGBA (H, W, 4)` vira `(H, W, 3)`.
- Um kernel como **lista Python** `[[1, 2], [3, 4]]` vira array 2D (`np.asarray` aceita listas).
- Kernel 1D, kernel vazio, imagem 1D e imagem com 0 canais lançam `ValueError` com mensagem clara, em vez de um erro obscuro de indexação lá no meio dos laços.

### O descarte do alfa

![Descarte do alfa](02_descarte_do_alfa.png)

**Imagem:** [`02_descarte_do_alfa.png`](02_descarte_do_alfa.png)

- **02a:** uma imagem RGBA cujo alfa vai de 0 (transparente) a 255 (opaco).
- **02b:** o canal alfa sozinho.
- **02c:** depois de `_preparar`, sobram só os 3 canais de cor.

**Por quê:** o alfa é **transparência, não intensidade**. Filtrá-lo (borrá-lo, derivá-lo) não tem significado visual e mudaria a opacidade das bordas.

### Por que float64

![Por que float64](03_por_que_float64.png)

**Imagem:** [`03_por_que_float64.png`](03_por_que_float64.png)

Em `uint8` as contas "dão a volta": `200 + 100 = 44` e `10 − 20 = 246`. A correlação soma muitos produtos (estoura acima de 255) e os kernels derivativos têm pesos negativos (produzem resultados negativos). Em float64, tudo isso é representado corretamente.

---

## 4. Como regenerar as imagens

```bash
python resultados/explicacoes/10_correlacao__preparar/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_casos_de_entrada.png`](01_casos_de_entrada.png) | Saída/erro para 8 combinações de entrada |
| [`02_descarte_do_alfa.png`](02_descarte_do_alfa.png) | RGBA → RGB |
| [`03_por_que_float64.png`](03_por_que_float64.png) | Estouro em uint8 |
