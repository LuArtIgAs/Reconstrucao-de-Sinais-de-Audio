# `calcular_metricas`: explicação passo a passo

> **Arquivo:** `src/analise_espectral.py`, método `AnalisadorAudio.calcular_metricas` (e o `TypedDict` `MetricasSinal`)
> **Etapa do pipeline:** análise do Requisito 2 (gera cada entrada de `metricas_reconstrucao.json`)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. O que faz

Junta as funções das pastas 39 a 45 e devolve **um dicionário com 36 métricas** de um `SinalReconstruido`, em quatro grupos:

| Grupo | Exemplos | Fonte |
|---|---|---|
| Geometria / segmentação | `largura_plot_px`, `y_zero_px`, `px_por_100pct`, `pixels_curva`, `taxa_aderencia_mascara_pct` | `RoiGrafico`, `extrair_curva_1d` |
| Áudio | `fs_hz`, `n_amostras_wav`, `amplitude_min_pct`, `pcm_min`, `dc_offset_pcm` | `reamostrar_e_quantizar` |
| Ciclo completo | `rms_ciclo_pct`, `zcr_ciclo_hz`, `freq_pico_ciclo_hz`, `centroide_…`, `energia_ciclo_…` | `sinal_5khz_fisico` inteiro |
| Sístole | os mesmos, com `_sistole_` | `_recortar_sistole` |

O formato está declarado em `MetricasSinal(TypedDict)`, que documenta cada chave e seu tipo.

---

## 2. Estrutura do código

```python
def calcular_metricas(self, resultado):
    roi, fs, sinal = resultado.roi, resultado.fs, resultado.sinal_5khz_fisico

    # Ciclo completo
    freqs_ciclo, mag_ciclo = self._espectro_fft(sinal, fs)
    energia_ciclo = mag_ciclo**2
    energia_total_ciclo = float(np.sum(energia_ciclo)) + EPS_ENERGIA
    duracao_ciclo_s = max(float(roi.duracao_s), 1e-12)

    # Sístole
    janela_sistole = self._janela_sistole(resultado)
    sistole = self._recortar_sistole(resultado)
    duracao_sistole_s = len(sistole) / float(fs)
    freqs_sistole, mag_sistole = self._espectro_fft(sistole, fs)
    energia_sistole = mag_sistole**2
    energia_total_sistole = float(np.sum(energia_sistole)) + EPS_ENERGIA

    def pct_banda_ciclo(banda): ...      # atalho para _fracao_banda + round
    def pct_banda_sistole(banda): ...

    freq_pico_ciclo = self._freq_pico(freqs_ciclo, mag_ciclo, 30.0)
    freq_pico_sistole = self._freq_pico(freqs_sistole, mag_sistole, 40.0)
    centroide_ciclo = self._centroide_espectral(freqs_ciclo, energia_ciclo, energia_total_ciclo)
    centroide_sistole = self._centroide_espectral(freqs_sistole, energia_sistole, energia_total_sistole)

    return { "nome": ..., "rotulo": ..., ... }   # 36 chaves, ordem = ordem do JSON
```

Pontos de atenção:
- **O espectro é calculado uma vez** por trecho e reaproveitado em pico, centroide e bandas.
- **Energia = magnitude²** e **`+ EPS_ENERGIA`** (1e-12) no total, para nunca dividir por zero.
- **As duas funções internas** (`pct_banda_*`) existem só para não repetir a mesma chamada seis vezes.
- **Arredondamentos** (`round(..., 2)`, `round(..., 1)`) só na saída, para o JSON ficar legível; as contas usam precisão total.
- **`dc_offset_pcm`** = média do PCM: confirma que a remoção de DC funcionou (−0,0076 no Normal, ou seja, praticamente zero).

---

## 3. Passo a passo com imagens

### As métricas que distinguem os casos

![Métricas comparadas](01_metricas_comparadas.png)

**Imagem:** [`01_metricas_comparadas.png`](01_metricas_comparadas.png)

| Métrica | Normal | Still | VSD | Leitura |
|---|---|---|---|---|
| RMS sístole | 1,14% | 4,78% | **23,38%** | intensidade do sopro |
| ZCR sístole | 115,4 Hz | 100,0 Hz | **193,8 Hz** | VSD oscila mais rápido |
| Pico sístole | 143,6 Hz | **122,2 Hz** | 162,5 Hz | tom do Still |
| Centroide sístole | 129,2 Hz | 121,6 Hz | **211,9 Hz** | VSD mais "brilhante" |
| Energia 90–170 Hz | 73,0% | **86,6%** | 25,8% | assinatura do Still |
| Energia 170–500 Hz | 10,4% | 3,4% | **69,7%** | assinatura do VSD |

Nenhuma métrica isolada separa os três casos; **o conjunto** separa:
- **Normal:** RMS da sístole muito baixo (as frações dele são de uma energia desprezível);
- **Still:** RMS moderado, quase toda a energia em 90–170 Hz, pico ≈ centroide (tom puro);
- **VSD:** RMS alto, energia dominante acima de 170 Hz, centroide ≫ pico (banda larga).

### O dicionário completo

![Dicionário completo](02_dicionario_completo.png)

**Imagem:** [`02_dicionario_completo.png`](02_dicionario_completo.png)

Todas as 36 chaves, na ordem do JSON, para os três sinais. Algumas que merecem nota:
- `taxa_aderencia_mascara_pct = 100.0` nos três (pasta 34);
- `colunas_interpoladas`: `[0, 667]`, `[0, 666]`, `[]` (pasta 31);
- `pcm_max = 31129` = 0,95 × 32767, o pico normalizado (pasta 36);
- `pixels_textos_removidos`: 608, 460, 500 (pasta 28).

---

## 4. Como regenerar as imagens

```bash
python resultados/explicacoes/46_analise__calcular_metricas/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_metricas_comparadas.png`](01_metricas_comparadas.png) | Barras por grupo de métrica |
| [`02_dicionario_completo.png`](02_dicionario_completo.png) | Tabela com as 36 chaves |
