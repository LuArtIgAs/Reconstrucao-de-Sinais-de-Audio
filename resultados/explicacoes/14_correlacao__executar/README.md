# `Correlacao2D._executar`: explicação passo a passo

> **Arquivo:** `src/correlacao.py`, método `Correlacao2D._executar`
> **Etapa do pipeline:** Requisito 1 (despacho entre imagem cinza e colorida)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. O que faz

As funções `_correlacionar_canal_*` só sabem filtrar **um canal 2D**. `_executar` faz duas coisas:
1. Escolhe **qual** implementação usar (didática ou rápida).
2. Se a imagem for colorida, aplica a escolhida **em cada canal** e empilha os resultados.

```python
@classmethod
def _executar(cls, img, h, didatica=False, pad_top=None, pad_left=None):
    correlacionar_canal = (
        cls._correlacionar_canal_didatica if didatica else cls._correlacionar_canal_rapida
    )

    if img.ndim == 2:
        return correlacionar_canal(img, h, pad_top=pad_top, pad_left=pad_left)

    num_canais = img.shape[2]
    canais_filtrados = [
        correlacionar_canal(img[:, :, c], h, pad_top=pad_top, pad_left=pad_left)
        for c in range(num_canais)
    ]
    return np.stack(canais_filtrados, axis=2)
```

- A função escolhida é guardada numa **variável** (`correlacionar_canal`). Em Python, funções são objetos, então o resto do código não precisa de `if didatica` repetido.
- `pad_top`/`pad_left` são só repassados: `correlacionar` deixa `None` e `convolucionar` passa `(k − 1) // 2`.

---

## 2. Passo a passo com imagem

![Canal a canal](01_canal_a_canal.png)

**Imagem:** [`01_canal_a_canal.png`](01_canal_a_canal.png)

Recorte colorido do `testpat` com média 9 × 9:
- **Linha de cima:** a entrada RGB e seus três canais separados (`img[:, :, 0]`, `[1]`, `[2]`).
- **Linha de baixo:** cada canal filtrado **de forma independente**, e à esquerda o `np.stack(..., axis=2)` que os junta de volta em `(H, W, 3)`.

**Canais independentes:** o R filtrado depende só do R original. Para filtros lineares como a média isso equivale a "borrar a imagem colorida". Já as bordas (Sobel, Laplaciano) **não** são calculadas canal a canal no projeto: `FiltroEspacial` converte para cinza antes (pastas 20 e 21), porque uma borda é variação de intensidade.

---

## 3. Como regenerar as imagens

```bash
python resultados/explicacoes/14_correlacao__executar/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_canal_a_canal.png`](01_canal_a_canal.png) | Separação, filtragem por canal e empilhamento |
