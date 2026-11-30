# `_proeminencia_azul`: explicação passo a passo

> **Arquivo:** `src/segmentacao.py`, método `SegmentadorGraficos._proeminencia_azul`
> **Etapa do pipeline:** Requisito 2, Etapa 2a (remove grade, eixos e fundo **pela cor**)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py), painel (a)

---

## 1. Onde entra

```
roi_plot ──► _proeminencia_azul ──► mapa_azul ──► _remover_textos_e_ruidos ──► mapa_curva_limpa
               (você está aqui)       (grade some;                (textos somem
                                       textos azuis ficam)          pela forma)
```

---

## 2. A fórmula

$$P_B = \max\big(0,\; B - \max(R, G)\big)$$

"Quanto o azul **excede** o maior dos outros dois canais."

```python
@staticmethod
def _proeminencia_azul(rgb: np.ndarray) -> np.ndarray:
    r = rgb[:, :, 0].astype(np.float64)
    g = rgb[:, :, 1].astype(np.float64)
    b = rgb[:, :, 2].astype(np.float64)
    return np.maximum(0.0, b - np.maximum(r, g))
```

**A propriedade-chave:** branco (255, 255, 255), cinza (200, 200, 200) e preto (0, 0, 0) têm **R = G = B**, então `B − max(R, G) = 0`. Fundo, grade, eixos e texto preto **somem todos de uma vez**, com uma conta só e **sem limiar**.

---

## 3. Passo a passo com imagens

![Passo a passo](01_passo_a_passo.png)

**Imagem:** [`01_passo_a_passo.png`](01_passo_a_passo.png)

- **01a:** a entrada `roi_plot`.
- **01b:** só o canal **B**. Não serve: o fundo branco tem B = 255, mais "azul" que a própria curva (B ≈ 200).
- **01c:** `max(R, G)`: alto no fundo e na grade, baixo (≈ 120) na curva.
- **01d:** `B − max(R, G)` antes do `max(0, ·)`. Fundo/grade/texto preto ≈ 0 (cinza no mapa); curva e rótulos azuis bem positivos (vermelho). Pixels levemente amarelados ou com artefato JPEG dariam negativo (azul); o `max(0, ·)` os zera.
- **01e:** o resultado `P_B`, até **239** no painel (a). Só **curva** e **textos azuis** (S1, S2, systole) sobram.
- **01f:** `P_B > 20` (o `limiar_azul` usado no passo seguinte). Uma máscara limpa, mas ainda com os rótulos.

### Cores típicas

![Cores típicas](02_cores_tipicas.png)

**Imagem:** [`02_cores_tipicas.png`](02_cores_tipicas.png)

| Cor | RGB | P_B |
|---|---|---|
| branco | (255, 255, 255) | 0 |
| cinza da grade | (200, 200, 200) | 0 |
| preto do texto | (0, 0, 0) | 0 |
| azul da curva | (60, 60, 200) | 140 |
| azul claro (borda anti-aliasing) | (180, 180, 235) | 55 |
| vermelho | (220, 40, 40) | 0 |

As bordas suavizadas do traço (azul claro, misturado com branco) ainda têm `P_B` positivo, só menor. `P_B` funciona como uma **intensidade** da curva, e não apenas um sim/não. É isso que permite o centroide ponderado da extração (pasta 35).

### Ao longo de uma coluna

![Perfil coluna](03_perfil_coluna.png)

**Imagem:** [`03_perfil_coluna.png`](03_perfil_coluna.png)

Na coluna x = 300: no **cinza** (azul no gráfico), as linhas de grade e a curva aparecem como vales parecidos e seriam difíceis de separar por limiar. Em **P_B** (laranja), as linhas de grade **somem** e só a curva vira um pico.

---

## 4. Por que não basta

Os rótulos "S1", "S2", "systole", "SM" e "VSD" são do **mesmo azul** da curva, então nenhuma fórmula de cor os separa. Isso é resolvido pela **forma**, em `_remover_textos_e_ruidos` (pasta 28).

---

## 5. Como regenerar as imagens

```bash
python resultados/explicacoes/27_segmentacao__proeminencia_azul/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_passo_a_passo.png`](01_passo_a_passo.png) | B, max(R,G), diferença, P_B, P_B > 20 |
| [`02_cores_tipicas.png`](02_cores_tipicas.png) | P_B de cores da figura |
| [`03_perfil_coluna.png`](03_perfil_coluna.png) | Cinza × P_B numa coluna |
