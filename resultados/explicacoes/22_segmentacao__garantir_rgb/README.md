# `SegmentadorGraficos._garantir_rgb`: explicação passo a passo

> **Arquivo:** `src/segmentacao.py`, método `SegmentadorGraficos._garantir_rgb`
> **Etapa do pipeline:** Requisito 2, entrada das Etapas 1 e 2
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. O que faz

```python
@staticmethod
def _garantir_rgb(imagem: np.ndarray) -> np.ndarray:
    if imagem.ndim != 3 or imagem.shape[2] < 3:
        raise ValueError("imagem deve ser 3D com ao menos 3 canais (RGB ou RGBA).")
    return imagem[:, :, :3]
```

Garante uma matriz `(H, W, 3)`: descarta o alfa de uma RGBA e recusa imagens em cinza.

É chamada em três lugares: `segmentar`, `detectar_faixas_paineis` e `_detectar_area_util`. As três precisam de **cor**: a proeminência azul e a máscara acromática não fazem sentido em cinza.

---

## 2. Passo a passo com imagens

### RGBA → RGB

![RGBA para RGB](01_rgba_para_rgb.png)

**Imagem:** [`01_rgba_para_rgb.png`](01_rgba_para_rgb.png)

- **01a:** o painel (a) com alfa = 128. O matplotlib o mostra meio transparente.
- **01b:** o canal alfa, descartado.
- **01c:** a saída `(…, 3)`.

`imagem[:, :, :3]` é uma **visão** (*view*): não copia memória, só olha os 3 primeiros canais. Por isso a função é praticamente gratuita.

### Casos aceitos e recusados

![Casos](02_casos.png)

**Imagem:** [`02_casos.png`](02_casos.png)

`(H, W, 3)` e `(H, W, 4)` passam. `(H, W)` e `(H, W, 1)` lançam `ValueError`.

**Diferença para `Correlacao2D._preparar`:** a correlação **aceita** cinza (filtra 1 canal); a segmentação **exige** cor. Cada uma valida o que precisa.

---

## 3. Como regenerar as imagens

```bash
python resultados/explicacoes/22_segmentacao__garantir_rgb/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_rgba_para_rgb.png`](01_rgba_para_rgb.png) | Descarte do alfa |
| [`02_casos.png`](02_casos.png) | Formas aceitas e recusadas |
