# `PipelineRequisito2.executar`: explicação passo a passo

> **Arquivo:** `reconstruir_audio.py`, métodos `PipelineRequisito2.__init__`, `executar` e `_imprimir_tabela_resumo`
> **Etapa do pipeline:** **orquestrador** do Requisito 2 (`python reconstruir_audio.py`)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. O construtor

```python
def __init__(self, caminho_figura=None, dir_saida=None):
    self.caminho_figura = RAIZ_PROJETO / "Figure1.png" if caminho_figura is None else Path(caminho_figura)
    self.dir_saida = RAIZ_PROJETO / "resultados" / "requisito2" if dir_saida is None else Path(dir_saida)
    self.segmentador = SegmentadorGraficos()
    self.extrator = ExtratorSinalAudio(fs=5000, tamanho_gauss=3, sigma_gauss=0.8, ganho_pico=0.95)
    self.analisador = AnalisadorAudio()
```

Cria os três "operários" do pipeline com os parâmetros da especificação. Os caminhos podem ser trocados (útil em testes); o padrão é relativo à pasta do script, não ao diretório de onde ele é chamado.

---

## 2. `executar`

```python
def executar(self):
    imagem_rgb = ManipuladorImagem.carregar(self.caminho_figura, modo="RGB")
    rois = self.segmentador.segmentar(imagem_rgb)                               # Etapas 1–2
    dir_wav = self.dir_saida / "audio"
    resultados = [self.extrator.processar(roi, dir_wav=dir_wav) for roi in rois]  # Etapas 3–5
    metricas, caminho_json = self.analisador.gerar_relatorio_artefatos(
        imagem_rgb, resultados, self.dir_saida)                                 # relatório
    print(...)
    self._imprimir_tabela_resumo(metricas)
    return resultados, metricas
```

![Fluxo](01_fluxo.png)

**Imagem:** [`01_fluxo.png`](01_fluxo.png)

O pipeline completo em quatro chamadas, cada uma documentada numa pasta:

| Chamada | Saída | Pasta |
|---|---|---|
| `ManipuladorImagem.carregar` | `rgb (867, 707, 3)` | 01 |
| `SegmentadorGraficos.segmentar` | 3 × `RoiGrafico` | 29 (e 22–28) |
| `ExtratorSinalAudio.processar` × 3 | 3 × `SinalReconstruido` + `audio/*.wav` | 38 (e 30–37) |
| `AnalisadorAudio.gerar_relatorio_artefatos` | figuras + `metricas_reconstrucao.json` | 51 (e 39–50) |

---

## 3. `_imprimir_tabela_resumo`

![Tabela no terminal](02_tabela_terminal.png)

**Imagem:** [`02_tabela_terminal.png`](02_tabela_terminal.png)

A tabela impressa no fim da execução (capturada aqui como imagem). As larguras usam a mini-linguagem de formatação do Python: `:<12` alinha à esquerda em 12 caracteres, `:>8.1f` alinha à direita com 1 casa decimal. Cabeçalho e linhas usam as mesmas larguras para as colunas ficarem alinhadas.

| Coluna | Significado |
|---|---|
| Plot (px) | tamanho do `roi_plot` |
| Dur (s) | duração calibrada pela grade |
| Ader(%) | aderência da curva extraída à máscara |
| Faixa (%) | amplitude mínima/máxima em escala física |
| RMS Sis, Pico Sis | intensidade e frequência de pico da sístole |
| E[90-170], E[170-500] | fração da energia da sístole nas bandas de Still e VSD |

---

## 4. Da imagem ao som

![Ponta a ponta](03_ponta_a_ponta.png)

**Imagem:** [`03_ponta_a_ponta.png`](03_ponta_a_ponta.png)

Uma linha por caso: a imagem de entrada (`roi_plot`), o áudio reconstruído (PCM, no tempo absoluto do exame original) e o espectro. Resume o trabalho inteiro: um gráfico em pixels virou um sinal de áudio de 5 kHz cujas características espectrais (tom de ~122 Hz no Still, energia acima de 170 Hz no VSD) batem com o que o artigo de referência descreve.

---

## 5. Como regenerar as imagens

```bash
python resultados/explicacoes/52_pipeline__executar/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_fluxo.png`](01_fluxo.png) | Diagrama das quatro chamadas |
| [`02_tabela_terminal.png`](02_tabela_terminal.png) | Saída de `_imprimir_tabela_resumo` |
| [`03_ponta_a_ponta.png`](03_ponta_a_ponta.png) | Imagem → áudio → espectro, para os 3 casos |
