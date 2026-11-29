# Reconstrução de Sinais de Áudio a partir de Imagens (PDI)

Last updated: 2026-11-29 02:45 PM CST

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

## Organização do código

Cada etapa do pipeline do Requisito 2 está em um módulo de `src/`. Os scripts da raiz só orquestram e validam.

```mermaid
flowchart LR
    F[Figure1.png] --> S["segmentacao.py<br/>Etapas 1–2: ROIs + curva isolada"]
    S --> E["extracao_audio.py<br/>Etapas 3–5: filtros, y(x), 5 kHz, .wav"]
    E --> A["analise_espectral.py<br/>figuras + métricas JSON"]
    R1["Requisito 1<br/>correlacao.py · kernels.py · filtros.py"] -. usado na Etapa 3 .-> E
```

| Etapa | Arquivo | Método de entrada | O que faz |
|---|---|---|---|
| 1 — Segmentação | `src/segmentacao.py` | `SegmentadorGraficos.segmentar` | Acha os 3 painéis e a área útil; calibra tempo/amplitude pela grade |
| 2 — Limpeza | `src/segmentacao.py` | `_proeminencia_azul`, `_remover_textos_e_ruidos` | Remove grade/eixos (pela cor) e rótulos azuis (pela forma) |
| 3 — Filtragem | `src/extracao_audio.py` | `ExtratorSinalAudio.filtrar_estrutura` | Gaussiano, Sobel e Laplaciano do Requisito 1 |
| 3b — Extração 1D | `src/extracao_audio.py` | `extrair_curva_1d` | Centroide por coluna, interpolação de oclusões, refinamento de picos |
| 4 — Reamostragem | `src/extracao_audio.py` | `reamostrar_e_quantizar` | Pixels → amplitude, remoção de DC, PCHIP para 5 kHz, PCM 16 bits |
| 5 — Gravação | `src/extracao_audio.py` | `salvar_wav` | `.wav` mono, 16 bits |
| Relatório | `src/analise_espectral.py` | `AnalisadorAudio.gerar_relatorio_artefatos` | Imagens intermediárias, FFT, espectrogramas e métricas |

Os limiares de segmentação estão como constantes nomeadas no topo de `src/segmentacao.py`, cada uma com a justificativa do valor.
