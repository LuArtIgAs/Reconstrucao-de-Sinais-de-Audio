# Explicações visuais de todas as funções do projeto

Cada pasta explica **uma função** (ou um pequeno grupo de funções que só fazem sentido juntas) de `src/` e de `reconstruir_audio.py`. Todas seguem o mesmo modelo: o que a função faz, o código completo, um passo a passo **com imagens geradas a partir dos dados reais**, limitações e um índice das imagens.

As pastas estão **numeradas na ordem em que os dados passam pelo pipeline**. Ler de 01 a 52 é seguir a `Figure1.png` até o áudio e as métricas.

```
Requisito 1 (correlação 2D do zero)            Requisito 2 (imagem → áudio)
──────────────────────────────────            ─────────────────────────────────────────────
01–03  imagem.py      E/S e conversões         22–29  segmentacao.py      Etapas 1–2
04–09  kernels.py     fábrica de máscaras      30–38  extracao_audio.py   Etapas 3–5
10–16  correlacao.py  correlação/convolução    39–51  analise_espectral.py métricas e figuras
17–21  filtros.py     fachada usada no Req. 2  52     reconstruir_audio.py orquestrador
```

---

## Ordem de execução do pipeline (para estudar)

A numeração das pastas agrupa as funções **por módulo**. Já a árvore abaixo mostra a **ordem real das chamadas** quando você roda `python reconstruir_audio.py`. Cada linha traz o número da pasta entre colchetes. Para estudar, leia de cima para baixo: cada função aparece logo depois de quem a chama, e as funções auxiliares aparecem no ponto em que são usadas pela primeira vez.

```
python reconstruir_audio.py
└─ PipelineRequisito2.__init__                                   [52]
   ├─ SegmentadorGraficos.__init__                               [29]
   ├─ ExtratorSinalAudio.__init__                                [38]
   │  └─ FiltroEspacial.__init__                                 [17]
   └─ AnalisadorAudio()                                          [51]

└─ PipelineRequisito2.executar                                   [52]
   │
   ├─ 0) ENTRADA
   │  └─ ManipuladorImagem.carregar(Figure1.png)                 [01]
   │
   ├─ 1–2) SEGMENTAÇÃO: SegmentadorGraficos.segmentar            [29]
   │  ├─ _garantir_rgb                                           [22]
   │  ├─ detectar_faixas_paineis                                 [25]
   │  │  ├─ _garantir_rgb                                        [22]
   │  │  ├─ ManipuladorImagem.para_cinza                         [02]
   │  │  └─ _agrupar_indices                                     [23]
   │  └─ para cada painel (Normal, Still, VSD):
   │     ├─ _detectar_area_util                    (Etapa 1)     [26]
   │     │  ├─ _garantir_rgb                                     [22]
   │     │  ├─ ManipuladorImagem.para_cinza                      [02]
   │     │  ├─ _agrupar_indices  (colunas da grade)              [23]
   │     │  ├─ _centros_dos_grupos                               [24]
   │     │  ├─ _agrupar_indices  (linhas da grade)               [23]
   │     │  └─ _centros_dos_grupos                               [24]
   │     ├─ _proeminencia_azul                     (Etapa 2)     [27]
   │     └─ _remover_textos_e_ruidos               (Etapa 2)     [28]
   │     → RoiGrafico
   │
   ├─ 3–5) EXTRAÇÃO: ExtratorSinalAudio.processar  (×3, um por ROI)   [38]
   │  ├─ filtrar_estrutura                         (Etapa 3)     [30]
   │  │  ├─ FiltroEspacial.gaussiano                             [19]
   │  │  │  ├─ Kernels.gaussiano                                 [07]
   │  │  │  │  └─ _validar_impar_positivo → _eh_inteiro          [04]
   │  │  │  └─ FiltroEspacial.aplicar                            [17]
   │  │  │     └─ Correlacao2D.correlacionar                     [15]
   │  │  │        ├─ _preparar                                   [10]
   │  │  │        └─ _executar                                   [14]
   │  │  │           └─ _correlacionar_canal_rapida (por canal)  [13]
   │  │  │              └─ zero_padding                          [11]
   │  │  ├─ FiltroEspacial.sobel                                 [20]
   │  │  │  ├─ ManipuladorImagem.para_cinza                      [02]
   │  │  │  ├─ Kernels.sobel_x, Kernels.sobel_y                  [08]
   │  │  │  └─ aplicar → correlacionar (×2)        (mesma cadeia acima)
   │  │  └─ FiltroEspacial.laplaciano                            [21]
   │  │     ├─ ManipuladorImagem.para_cinza                      [02]
   │  │     ├─ Kernels.laplaciano                                [09]
   │  │     └─ aplicar → correlacionar             (mesma cadeia acima)
   │  ├─ extrair_curva_1d                          (Etapa 4)     [35]
   │  │  ├─ _interpolar_lacunas  (centroide, topo, base)         [31]
   │  │  ├─ _estimar_meia_espessura                              [32]
   │  │  ├─ _extremos_plato      (centroide, topo, base)         [33]
   │  │  └─ _taxa_aderencia                                      [34]
   │  ├─ reamostrar_e_quantizar                    (Etapa 5)     [36]
   │  └─ salvar_wav                                (Etapa 5)     [37]
   │  → SinalReconstruido
   │
   ├─ RELATÓRIO: AnalisadorAudio.gerar_relatorio_artefatos       [51]
   │  ├─ para cada sinal:
   │  │  ├─ salvar_intermediarias                                [48]
   │  │  │  ├─ ManipuladorImagem.salvar → para_uint8 (×8)        [03]
   │  │  │  ├─ _imagem_diagnostico_textos                        [47]
   │  │  │  └─ _plotar_pipeline_sinal                            [48]
   │  │  │     ├─ _imagem_diagnostico_textos                     [47]
   │  │  │     ├─ _cor                                           [51]
   │  │  │     └─ _salvar_figura                                 [51]
   │  │  └─ calcular_metricas                                    [46]
   │  │     ├─ _espectro_fft  (ciclo inteiro)                    [39]
   │  │     ├─ _janela_sistole                                   [45]
   │  │     ├─ _recortar_sistole → _janela_sistole, _limitar     [45]
   │  │     ├─ _espectro_fft  (sístole)                          [39]
   │  │     ├─ _fracao_banda  (3 bandas × ciclo/sístole)         [44]
   │  │     ├─ _freq_pico                                        [42]
   │  │     ├─ _centroide_espectral                              [43]
   │  │     ├─ _rms_pct                                          [41]
   │  │     └─ _zcr_hz → _contar_cruzamentos_zero                [40]
   │  ├─ salvar_visao_geral_segmentacao                          [49]
   │  ├─ salvar_comparativo_formas_onda                          [49]
   │  │  └─ _janela_sistole                                      [45]
   │  ├─ salvar_analise_espectral                                [49]
   │  │  ├─ _salvar_comparativo_fft                              [49]
   │  │  │  ├─ _espectro_fft                                     [39]
   │  │  │  └─ _recortar_sistole                                 [45]
   │  │  └─ _salvar_espectrogramas                               [50]
   │  └─ grava metricas_reconstrucao.json
   │
   └─ _imprimir_tabela_resumo                                    [52]
```

**Fora do caminho principal.** Estas funções existem e têm pasta própria, mas `reconstruir_audio.py` não as chama. Elas são usadas em `testar_requisito1.py` ou servem só para ensinar:

- `_correlacionar_canal_didatica` [12]: só roda com `didatica=True` (o pipeline usa a versão rápida [13]).
- `convolucionar` [16], `Kernels.identidade` [05], `Kernels.media` [06], `FiltroEspacial.media` [18].

### Roteiro de estudo sugerido

1. **Base do Req. 1, de baixo para cima:** 01 → 02 → 03 → 04 → 07 → 08 → 09 → 10 → 11 → 13 → 14 → 15 → 17 → 19 → 20 → 21. Depois, se quiser, os extras: 05, 06, 12, 16, 18.
2. **Segmentação:** 22 → 23 → 24 → 25 → 26 → 27 → 28 → 29 (este fecha a etapa).
3. **Extração:** 30 → 31 → 32 → 33 → 34 → 35 → 36 → 37 → 38 (este fecha a etapa).
4. **Métricas:** 39 → 40 → 41 → 42 → 43 → 44 → 45 → 46.
5. **Figuras e relatório:** 47 → 48 → 49 → 50 → 51.
6. **Orquestrador:** 52, que amarra tudo.

---

## Requisito 1: correlação 2D do zero

### `src/imagem.py`: `ManipuladorImagem`

| # | Pasta | Função | Em uma frase |
|---|---|---|---|
| 01 | [`01_imagem__carregar`](01_imagem__carregar/) | `carregar` | arquivo → matriz NumPy uint8 `(H, W, C)` |
| 02 | [`02_imagem__para_cinza`](02_imagem__para_cinza/) | `para_cinza` | RGB → luminância 0,299R + 0,587G + 0,114B |
| 03 | [`03_imagem__para_uint8_e_salvar`](03_imagem__para_uint8_e_salvar/) | `para_uint8`, `salvar` | float → uint8 com `clip` ou `abs_norm` |

### `src/kernels.py`: `Kernels`

| # | Pasta | Função | Em uma frase |
|---|---|---|---|
| 04 | [`04_kernels__validacao`](04_kernels__validacao/) | `_eh_inteiro`, `_validar_impar_positivo` | rejeita tamanhos inválidos (inclusive `True` e `3.0`) |
| 05 | [`05_kernels__identidade`](05_kernels__identidade/) | `identidade` | 1 no centro: devolve a própria imagem |
| 06 | [`06_kernels__media`](06_kernels__media/) | `media` | pesos iguais, soma 1 |
| 07 | [`07_kernels__gaussiano`](07_kernels__gaussiano/) | `gaussiano` | sino 2D normalizado; caso σ → 0 |
| 08 | [`08_kernels__sobel_x_e_sobel_y`](08_kernels__sobel_x_e_sobel_y/) | `sobel_x`, `sobel_y` | suaviza × deriva |
| 09 | [`09_kernels__laplaciano`](09_kernels__laplaciano/) | `laplaciano` | 2ª derivada, 4 vizinhos |

### `src/correlacao.py`: `Correlacao2D`

| # | Pasta | Função | Em uma frase |
|---|---|---|---|
| 10 | [`10_correlacao__preparar`](10_correlacao__preparar/) | `_preparar` | float64, sem alfa, formas validadas |
| 11 | [`11_correlacao__zero_padding`](11_correlacao__zero_padding/) | `zero_padding` | moldura de zeros sem `np.pad` |
| 12 | [`12_correlacao__canal_didatica`](12_correlacao__canal_didatica/) | `_correlacionar_canal_didatica` | 4 laços: a fórmula ao pé da letra |
| 13 | [`13_correlacao__canal_rapida`](13_correlacao__canal_rapida/) | `_correlacionar_canal_rapida` | soma de imagens deslocadas × pesos |
| 14 | [`14_correlacao__executar`](14_correlacao__executar/) | `_executar` | despacha e filtra canal a canal |
| 15 | [`15_correlacao__correlacionar`](15_correlacao__correlacionar/) | `correlacionar` | API pública; validada contra o SciPy |
| 16 | [`16_correlacao__convolucionar`](16_correlacao__convolucionar/) | `convolucionar` | kernel girado 180° + âncora |

### `src/filtros.py`: `FiltroEspacial`

| # | Pasta | Função | Em uma frase |
|---|---|---|---|
| 17 | [`17_filtros__aplicar`](17_filtros__aplicar/) | `aplicar` (+ `__init__`) | fachada: kernel qualquer → correlação |
| 18 | [`18_filtros__media`](18_filtros__media/) | `media` | borrão; achata picos da curva |
| 19 | [`19_filtros__gaussiano`](19_filtros__gaussiano/) | `gaussiano` | o filtro que alimenta a extração (3 × 3, σ 0,8) |
| 20 | [`20_filtros__sobel`](20_filtros__sobel/) | `sobel` | gx, gy, magnitude, no cinza |
| 21 | [`21_filtros__laplaciano`](21_filtros__laplaciano/) | `laplaciano` | bordas duplas; sensível a ruído |

---

## Requisito 2: pipeline de reconstrução de áudio

### `src/segmentacao.py`: `SegmentadorGraficos` (Etapas 1 e 2)

| # | Pasta | Função | Em uma frase |
|---|---|---|---|
| 22 | [`22_segmentacao__garantir_rgb`](22_segmentacao__garantir_rgb/) | `_garantir_rgb` | exige cor; descarta alfa |
| 23 | [`23_segmentacao__agrupar_indices`](23_segmentacao__agrupar_indices/) | `_agrupar_indices` | índices seguidos → objetos |
| 24 | [`24_segmentacao__centros_dos_grupos`](24_segmentacao__centros_dos_grupos/) | `_centros_dos_grupos` | grupo → posição subpixel, com filtro de margens |
| 25 | [`25_segmentacao__detectar_faixas_paineis`](25_segmentacao__detectar_faixas_paineis/) | `detectar_faixas_paineis` | acha os 3 painéis pela margem cinza |
| 26 | [`26_segmentacao__detectar_area_util`](26_segmentacao__detectar_area_util/) | `_detectar_area_util` | área útil + régua de tempo e amplitude |
| 27 | [`27_segmentacao__proeminencia_azul`](27_segmentacao__proeminencia_azul/) | `_proeminencia_azul` | `max(0, B − max(R, G))`: grade some |
| 28 | [`28_segmentacao__remover_textos_e_ruidos`](28_segmentacao__remover_textos_e_ruidos/) | `_remover_textos_e_ruidos` | rótulos somem pela forma |
| 29 | [`29_segmentacao__segmentar`](29_segmentacao__segmentar/) | `segmentar` | orquestra 22–28 → 3 `RoiGrafico` |

### `src/extracao_audio.py`: `ExtratorSinalAudio` (Etapas 3, 4 e 5)

| # | Pasta | Função | Em uma frase |
|---|---|---|---|
| 30 | [`30_extracao__filtrar_estrutura`](30_extracao__filtrar_estrutura/) | `filtrar_estrutura` | Gaussiano, Sobel e Laplaciano do Req. 1 |
| 31 | [`31_extracao__interpolar_lacunas`](31_extracao__interpolar_lacunas/) | `_interpolar_lacunas` | NaN → reta entre vizinhos |
| 32 | [`32_extracao__estimar_meia_espessura`](32_extracao__estimar_meia_espessura/) | `_estimar_meia_espessura` | espessura do traço pela transformada de distância |
| 33 | [`33_extracao__extremos_plato`](33_extracao__extremos_plato/) | `_extremos_plato` | picos e vales, inclusive em topos planos |
| 34 | [`34_extracao__taxa_aderencia`](34_extracao__taxa_aderencia/) | `_taxa_aderencia` | o ponto extraído está sobre o traço? |
| 35 | [`35_extracao__extrair_curva_1d`](35_extracao__extrair_curva_1d/) | `extrair_curva_1d` | imagem → y(x), com refinamento de picos |
| 36 | [`36_extracao__reamostrar_e_quantizar`](36_extracao__reamostrar_e_quantizar/) | `reamostrar_e_quantizar` | pixels → % → 5 kHz (PCHIP) → int16 |
| 37 | [`37_extracao__salvar_wav`](37_extracao__salvar_wav/) | `salvar_wav` | PCM → `.wav` mono 16 bits |
| 38 | [`38_extracao__processar`](38_extracao__processar/) | `processar` (+ `__init__`) | orquestra 30–37 → `SinalReconstruido` |

### `src/analise_espectral.py`: `AnalisadorAudio`

| # | Pasta | Função | Em uma frase |
|---|---|---|---|
| 39 | [`39_analise__espectro_fft`](39_analise__espectro_fft/) | `_espectro_fft` | FFT com Hann, pico = amplitude real |
| 40 | [`40_analise__cruzamentos_zero_e_zcr`](40_analise__cruzamentos_zero_e_zcr/) | `_contar_cruzamentos_zero`, `_zcr_hz` | frequência pelo número de cruzamentos |
| 41 | [`41_analise__rms_pct`](41_analise__rms_pct/) | `_rms_pct` | energia média em % |
| 42 | [`42_analise__freq_pico`](42_analise__freq_pico/) | `_freq_pico` | frequência dominante acima de f_min |
| 43 | [`43_analise__centroide_espectral`](43_analise__centroide_espectral/) | `_centroide_espectral` | centro de massa do espectro |
| 44 | [`44_analise__fracao_banda`](44_analise__fracao_banda/) | `_fracao_banda` | % da energia em 10–80, 90–170 e 170–500 Hz |
| 45 | [`45_analise__janela_e_recorte_sistole`](45_analise__janela_e_recorte_sistole/) | `_janela_sistole`, `_recortar_sistole`, `_limitar` | isola o trecho entre S1 e S2 |
| 46 | [`46_analise__calcular_metricas`](46_analise__calcular_metricas/) | `calcular_metricas` | as 36 métricas do JSON |
| 47 | [`47_analise__imagem_diagnostico_textos`](47_analise__imagem_diagnostico_textos/) | `_imagem_diagnostico_textos` | curva azul × textos vermelhos |
| 48 | [`48_analise__salvar_intermediarias`](48_analise__salvar_intermediarias/) | `salvar_intermediarias`, `_plotar_pipeline_sinal` | 9 imagens por sinal |
| 49 | [`49_analise__figuras_comparativas`](49_analise__figuras_comparativas/) | `salvar_visao_geral_segmentacao`, `salvar_comparativo_formas_onda`, `salvar_analise_espectral`, `_salvar_comparativo_fft` | os 3 sinais lado a lado |
| 50 | [`50_analise__espectrogramas`](50_analise__espectrogramas/) | `_salvar_espectrogramas` | STFT: frequência ao longo do tempo |
| 51 | [`51_analise__gerar_relatorio_artefatos`](51_analise__gerar_relatorio_artefatos/) | `gerar_relatorio_artefatos`, `_salvar_figura`, `_cor` | gera todo o relatório |

### `reconstruir_audio.py`: `PipelineRequisito2`

| # | Pasta | Função | Em uma frase |
|---|---|---|---|
| 52 | [`52_pipeline__executar`](52_pipeline__executar/) | `__init__`, `executar`, `_imprimir_tabela_resumo` | da `Figure1.png` ao áudio e às métricas |

---

## O que ficou de fora

- **`testar_requisito1.py` e `testar_requisito2.py`:** são scripts de validação, não etapas que transformam dados. As verificações que eles fazem aparecem nas pastas correspondentes (identidade = entrada na 05, comparação com o SciPy na 15 e 16, didática = rápida na 13).
- **`RoiGrafico`, `GeometriaPlot`, `SinalReconstruido`, `MetricasSinal`:** são estruturas de dados, sem lógica. Os campos de cada uma estão explicados nas pastas 29, 26, 38 e 46.

---

## Como regenerar as imagens

Requer `matplotlib`, além das dependências do projeto (`pip install -r requirements.txt`). A partir da raiz do projeto:

```bash
python resultados/explicacoes/gerar_todas.py                                  # todas as pastas
python resultados/explicacoes/35_extracao__extrair_curva_1d/gerar_imagens.py  # uma só
```

Os scripts importam o código real de `src/` (via [`_comum.py`](_comum.py)). Se uma constante ou função mudar, as imagens regeneradas refletem o novo comportamento. Os números citados nos READMEs, porém, foram escritos à mão e precisariam ser revistos.
