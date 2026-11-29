# Reconstrução de Sinais de Áudio a partir de Imagens (PDI)

Trabalho prático da disciplina **Introdução ao Processamento Digital de Imagens (PDI)**:

1. **Requisito 1 — Correlação 2D do zero:** implementação própria no domínio do espaço com *zero padding* manual (`src/correlacao.py`, `src/kernels.py`, `src/imagem.py`, `src/filtros.py`), sem uso de `scipy.signal.correlate2d`, `cv2.filter2D` ou `np.pad`.
2. **Requisito 2 — Pipeline Automatizado de Reconstrução de Áudio:** segmentação automática dos 3 gráficos de `Figure1.png` (`(a) Normal`, `(b) Still`, `(c) VSD`), remoção de grade/eixos/rótulos azuis, filtragem espacial com o Requisito 1, extração 1D, reamostragem para `5.000 Hz` (PCM 16 bits, mono) e análise espectral (`src/segmentacao.py`, `src/extracao_audio.py`, `src/analise_espectral.py`).

## Instalação

```bash
pip install -r requirements.txt
```

## Execução

### Requisito 1 (validação matemática, filtros e figuras comparativas)

```bash
python testar_requisito1.py
```

Saídas geradas em `resultados/requisito1/` (imagens filtradas por arquivo e mosaicos em `resultados/requisito1/figuras_relatorio/`).

### Requisito 2 (reconstrução dos áudios e análise espectral)

```bash
python reconstruir_audio.py
```

Para rodar a bateria completa de validação (teste sintético + validação dos `.wav` e métricas espectrais de `Figure1.png`):

```bash
python testar_requisito2.py
```

Saídas geradas em `resultados/requisito2/`:
- `audio/`: `normal.wav`, `still.wav` e `vsd.wav` (`5.000 Hz`, 16 bits PCM, mono, `2.500` amostras cada).
- `intermediarias/<sinal>/`: imagens de cada etapa do pipeline.
- `figuras_relatorio/`: segmentação das ROIs, comparativo de formas de onda, FFT e espectrogramas STFT.
- `metricas_reconstrucao.json`: métricas geométricas, temporais e espectrais.
