# `salvar_intermediarias` e `_plotar_pipeline_sinal`: explicação passo a passo

> **Arquivo:** `src/analise_espectral.py`, métodos `AnalisadorAudio.salvar_intermediarias` e `AnalisadorAudio._plotar_pipeline_sinal`
> **Etapa do pipeline:** relatório do Requisito 2 (pasta `resultados/requisito2/intermediarias/<sinal>/`)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. O que faz

Grava **uma imagem por etapa** do pipeline para um sinal, documentando visualmente cada transformação:

```python
def salvar_intermediarias(self, resultado, dir_saida) -> Path:
    roi = resultado.roi
    pasta = Path(dir_saida) / "intermediarias" / roi.nome
    pasta.mkdir(parents=True, exist_ok=True)
    ManipuladorImagem.salvar(roi.roi_painel, pasta / "01_roi_painel.png", modo="clip")
    ManipuladorImagem.salvar(roi.roi_plot,   pasta / "02_roi_plot.png",   modo="clip")
    ManipuladorImagem.salvar(roi.mapa_azul,  pasta / "03_sem_grid_eixos.png", modo="abs_norm")
    ManipuladorImagem.salvar(self._imagem_diagnostico_textos(resultado),
                             pasta / "04_mascara_curva_vs_textos.png", modo="clip")
    ManipuladorImagem.salvar(roi.mapa_curva_limpa, pasta / "05_curva_limpa.png", modo="abs_norm")
    ManipuladorImagem.salvar(resultado.mapa_suavizado,  pasta / "06_gaussiano_req1.png", modo="abs_norm")
    ManipuladorImagem.salvar(resultado.sobel_magnitude, pasta / "07_sobel_magnitude_req1.png", modo="abs_norm")
    ManipuladorImagem.salvar(resultado.laplaciano,      pasta / "08_laplaciano_req1.png", modo="abs_norm")
    self._plotar_pipeline_sinal(resultado, pasta / "09_pipeline_completo.png")
    return pasta
```

O `modo` de cada imagem segue a regra da pasta 03: `clip` para imagens RGB uint8 e `abs_norm` para mapas float com faixa arbitrária ou sinal.

---

## 2. Imagens

### Os 9 arquivos

![Nove arquivos](01_nove_arquivos.png)

**Imagem:** [`01_nove_arquivos.png`](01_nove_arquivos.png)

O conteúdo de `intermediarias/normal/`, gravado numa pasta temporária e remontado aqui:

| Arquivo | Etapa | Produzido em |
|---|---|---|
| `01_roi_painel.png` | painel recortado | pasta 25 |
| `02_roi_plot.png` | área útil | pasta 26 |
| `03_sem_grid_eixos.png` | proeminência azul | pasta 27 |
| `04_mascara_curva_vs_textos.png` | diagnóstico azul/vermelho | pastas 28 e 47 |
| `05_curva_limpa.png` | curva isolada | pasta 28 |
| `06_gaussiano_req1.png` | suavização | pasta 30 |
| `07_sobel_magnitude_req1.png` | bordas | pasta 30 |
| `08_laplaciano_req1.png` | 2ª derivada (em módulo) | pasta 30 |
| `09_pipeline_completo.png` | resumo | abaixo |

### O resumo: `_plotar_pipeline_sinal`

![Pipeline completo](02_pipeline_completo.png)

**Imagem:** [`02_pipeline_completo.png`](02_pipeline_completo.png)

Uma figura matplotlib com 6 painéis empilhados:
1. ROI com a linha y = 0 calibrada (verde tracejado);
2. proeminência azul (`magma`): a grade sumiu, os textos ainda estão lá;
3. diagnóstico de remoção de textos;
4. magnitude de Sobel (`inferno`);
5. **validação visual:** a curva extraída (vermelho) sobre a ROI original, com a aderência no título;
6. o sinal reamostrado no **tempo absoluto** (`t_inicio + t_audio`), em %, com a cor do sinal.

É a figura para conferir em segundos se cada etapa funcionou para aquele sinal.

---

## 3. Como regenerar as imagens

```bash
python resultados/explicacoes/48_analise__salvar_intermediarias/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_nove_arquivos.png`](01_nove_arquivos.png) | Mosaico dos 9 arquivos gravados |
| [`02_pipeline_completo.png`](02_pipeline_completo.png) | A figura-resumo de 6 painéis |
