# `_imagem_diagnostico_textos`: explicação passo a passo

> **Arquivo:** `src/analise_espectral.py`, método `AnalisadorAudio._imagem_diagnostico_textos`
> **Etapa do pipeline:** relatório do Requisito 2 (imagem `04_mascara_curva_vs_textos.png`)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. O que faz

```python
COR_DIAG_CURVA = [25, 65, 210]     # azul
COR_DIAG_TEXTO = [220, 38, 38]     # vermelho

@staticmethod
def _imagem_diagnostico_textos(resultado):
    roi = resultado.roi
    diag_rgb = np.full_like(roi.roi_plot, 255, dtype=np.uint8)   # fundo branco
    diag_rgb[roi.mascara_curva] = COR_DIAG_CURVA
    diag_rgb[roi.mascara_textos_removidos] = COR_DIAG_TEXTO
    return diag_rgb
```

Monta uma imagem RGB do tamanho do `roi_plot`:
1. tudo branco (`np.full_like(..., 255)`);
2. pixels da **curva mantida** pintados de azul;
3. pixels **removidos como texto** pintados de vermelho.

A indexação booleana `diag_rgb[mascara] = [r, g, b]` pinta todos os pixels `True` de uma vez; o NumPy espalha os 3 valores pelos 3 canais.

---

## 2. Imagem

![Diagnóstico](01_diagnostico.png)

**Imagem:** [`01_diagnostico.png`](01_diagnostico.png)

Esquerda: `roi_plot` original. Direita: o diagnóstico. Dá para conferir num relance que:
- **(a) Normal:** "S1", "S2" e "systole" estão em vermelho e a curva inteira em azul;
- **(b) Still:** "S1", "SM" e "S2" em vermelho;
- **(c) VSD:** "S1", "VSD" e "S2" em vermelho, e nenhum pedaço da curva densa foi removido por engano.

É uma imagem **só para validação humana**: nenhum cálculo depende dela. Aparece em `intermediarias/<sinal>/04_mascara_curva_vs_textos.png` e no painel 3 de `09_pipeline_completo.png` (pasta 48).

---

## 3. Como regenerar as imagens

```bash
python resultados/explicacoes/47_analise__imagem_diagnostico_textos/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_diagnostico.png`](01_diagnostico.png) | Original × diagnóstico nos 3 painéis |
