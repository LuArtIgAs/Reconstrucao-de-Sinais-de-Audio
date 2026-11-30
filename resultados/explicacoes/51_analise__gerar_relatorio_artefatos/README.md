# `gerar_relatorio_artefatos`: explicação passo a passo

> **Arquivo:** `src/analise_espectral.py`, método `AnalisadorAudio.gerar_relatorio_artefatos` (e os utilitários `_salvar_figura` e `_cor`)
> **Etapa do pipeline:** **ponto de entrada do relatório** do Requisito 2
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. O que faz

Gera **todos** os artefatos de análise de uma vez e devolve as métricas:

```python
def gerar_relatorio_artefatos(self, imagem_rgb, resultados, dir_saida):
    base = Path(dir_saida)
    base.mkdir(parents=True, exist_ok=True)

    metricas = []
    for res in resultados:
        self.salvar_intermediarias(res, base)               # pasta 48
        metricas.append(self.calcular_metricas(res))         # pasta 46

    figuras = base / "figuras_relatorio"
    self.salvar_visao_geral_segmentacao(imagem_rgb, resultados, figuras / "01_segmentacao_rois.png")
    self.salvar_comparativo_formas_onda(resultados, figuras / "02_comparativo_formas_onda.png")
    self.salvar_analise_espectral(resultados,
                                  figuras / "03_comparativo_fft.png",
                                  figuras / "04_comparativo_espectrogramas.png")   # pastas 49 e 50

    caminho_json = base / "metricas_reconstrucao.json"
    caminho_json.write_text(json.dumps(metricas, indent=2, ensure_ascii=False), encoding="utf-8")
    return metricas, caminho_json
```

- **`ensure_ascii=False`:** grava "(a) Normal" e acentos como texto legível, não como `á`.
- **`indent=2`:** JSON formatado.
- A ordem das chaves no JSON é a ordem do dicionário de `calcular_metricas`.

### Utilitários

```python
def _cor(self, nome):
    return self.CORES_SINAIS.get(nome, COR_PADRAO)

@staticmethod
def _salvar_figura(fig, caminho):
    Path(caminho).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(caminho, dpi=DPI_FIGURAS)     # 160
    plt.close(fig)
```

- `_cor` dá **uma cor fixa por sinal**, para que o Normal seja sempre azul, o Still verde-azulado e o VSD vermelho em todas as figuras.
- `_salvar_figura` cria a pasta, grava e **fecha a figura** (`plt.close`). Sem isso, cada figura ficaria na memória do matplotlib.
- No topo do módulo, `matplotlib.use("Agg")` escolhe um backend **sem janela**, para gerar arquivos mesmo sem tela (servidor, terminal).

---

## 2. Imagens

### A árvore gerada

![Árvore gerada](01_arvore_gerada.png)

**Imagem:** [`01_arvore_gerada.png`](01_arvore_gerada.png)

A função foi executada numa pasta temporária, e esta é a estrutura resultante: 4 figuras comparativas, 9 imagens intermediárias × 3 sinais e o JSON de métricas. Em `reconstruir_audio.py`, a pasta é `resultados/requisito2/` (onde também ficam os `.wav`, gravados por `processar`).

### As cores

![Cores](02_cores.png)

**Imagem:** [`02_cores.png`](02_cores.png)

`_cor("normal") = #1d4ed8`, `_cor("still") = #0f766e`, `_cor("vsd") = #b91c1c` e, para qualquer outro nome, `COR_PADRAO = #1d4ed8`.

---

## 3. Como regenerar as imagens

```bash
python resultados/explicacoes/51_analise__gerar_relatorio_artefatos/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_arvore_gerada.png`](01_arvore_gerada.png) | Arquivos criados pela função |
| [`02_cores.png`](02_cores.png) | Cor de cada sinal |
