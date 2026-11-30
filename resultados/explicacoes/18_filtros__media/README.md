# `FiltroEspacial.media`: explicação passo a passo

> **Arquivo:** `src/filtros.py`, método `FiltroEspacial.media`
> **Etapa do pipeline:** Requisito 1 (filtro de teste)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. O que faz

```python
def media(self, imagem, altura: int = 3, largura: int | None = None) -> np.ndarray:
    return self.aplicar(imagem, Kernels.media(altura, largura))
```

Suavização por média. O kernel está explicado na pasta 06. Aqui o foco é o **efeito em imagens reais**, inclusive coloridas: a média **não** converte para cinza, então cada canal é filtrado separadamente (pasta 14).

---

## 2. Passo a passo com imagens

### Em uma imagem colorida

![Efeito em cores](01_efeito_em_cores.png)

**Imagem:** [`01_efeito_em_cores.png`](01_efeito_em_cores.png)

Recorte do `testpat`:
- **3 × 3:** quase igual; as listras finas ficam um pouco menos nítidas.
- **9 × 9:** as listras de alta frequência viram cinza uniforme (a média de preto e branco alternados é cinza) e o rosto perde os detalhes. As cores continuam corretas: cada canal foi borrado por igual.
- **1 × 15:** borrão **só na horizontal**. As listras verticais somem e as horizontais continuam.

A saída é float64 e foi exibida com `para_uint8(..., "clip")`, que basta porque a soma dos pesos é 1.

### Na curva da Figure1

![Efeito na curva](02_efeito_na_curva.png)

**Imagem:** [`02_efeito_na_curva.png`](02_efeito_na_curva.png)

Zoom no S1 do painel (a):
- **3 × 3:** a curva engrossa e clareia (o azul é misturado com o branco em volta).
- **9 × 9:** os picos estreitos ficam **mais baixos e largos**; a amplitude visual diminui.

Por isso o pipeline **não** usa a média: um kernel grande achataria os picos de S1/S2, e o áudio reconstruído perderia amplitude. Usa-se um **Gaussiano 3 × 3** (pasta 19).

---

## 3. Como regenerar as imagens

```bash
python resultados/explicacoes/18_filtros__media/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_efeito_em_cores.png`](01_efeito_em_cores.png) | Média 3, 9 e 1 × 15 em RGB |
| [`02_efeito_na_curva.png`](02_efeito_na_curva.png) | Achatamento dos picos do S1 |
