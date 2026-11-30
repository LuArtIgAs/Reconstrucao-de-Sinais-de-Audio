# `ExtratorSinalAudio.processar`: explicação passo a passo

> **Arquivo:** `src/extracao_audio.py`, método `ExtratorSinalAudio.processar` (e o construtor `__init__`)
> **Etapa do pipeline:** **ponto de entrada das Etapas 3, 4 e 5** do Requisito 2
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. O construtor

```python
def __init__(self, fs=5000, tamanho_gauss=3, sigma_gauss=0.8, ganho_pico=0.95, didatica=False):
    self.fs = int(fs)
    self.tamanho_gauss = int(tamanho_gauss)
    self.sigma_gauss = float(sigma_gauss)
    self.ganho_pico = float(ganho_pico)
    self.filtro = FiltroEspacial(didatica=didatica)
```

| Parâmetro | Valor usado | Efeito |
|---|---|---|
| `fs` | 5000 | taxa do `.wav` (especificação) |
| `tamanho_gauss`, `sigma_gauss` | 3, 0,8 | Gaussiano da Etapa 3 (pasta 07) |
| `ganho_pico` | 0,95 | pico do PCM em 95% do fundo de escala (pasta 36) |
| `didatica` | False | correlação rápida (pasta 13) |

---

## 2. O que `processar` faz

```python
def processar(self, roi, dir_wav=None) -> SinalReconstruido:
    mapa_suavizado, magnitude_sobel, laplaciano = self.filtrar_estrutura(roi.mapa_curva_limpa)
    y_refinado, colunas_interpoladas, aderencia = self.extrair_curva_1d(roi, mapa_suavizado)
    sinal_pct, t_audio, sinal_5k_fisico, pcm = self.reamostrar_e_quantizar(roi, y_refinado)

    if dir_wav is not None:
        self.salvar_wav(pcm, Path(dir_wav) / f"{roi.nome}.wav", fs=self.fs)

    return SinalReconstruido(roi=roi, mapa_suavizado=mapa_suavizado, ...)
```

Encadeia quatro funções e empacota tudo num `SinalReconstruido`:

```
RoiGrafico ─► filtrar_estrutura ─► extrair_curva_1d ─► reamostrar_e_quantizar ─► [salvar_wav] ─► SinalReconstruido
               (pasta 30)           (pasta 35)          (pasta 36)                (pasta 37)
```

`dir_wav=None` pula a gravação. Os testes (`testar_requisito2.py`) usam isso para validar sem escrever arquivos.

---

## 3. Passo a passo com imagens

![Fluxo — Normal](01_fluxo_normal.png)

**Imagens:** [`01_fluxo_normal.png`](01_fluxo_normal.png), [`01_fluxo_still.png`](01_fluxo_still.png), [`01_fluxo_vsd.png`](01_fluxo_vsd.png)

De cima para baixo, o que cada etapa produz:
1. **entrada:** `roi.mapa_curva_limpa` (saída da segmentação);
2. **`filtrar_estrutura`:** `mapa_suavizado`;
3. **`extrair_curva_1d`:** y(x) em vermelho sobre o `roi_plot` (aderência 100% nos três);
4. **`reamostrar_e_quantizar`:** `sinal_5khz_fisico` em %, com a cor de cada sinal;
5. **`pcm_int16`**, o que vai para o `.wav` (2500 amostras a 5 kHz).

Comparando os três:
- **Normal:** S1 e S2 bem definidos e **silêncio** entre eles (sístole).
- **Still:** S1/S2 e, entre eles, uma oscilação **regular e de baixa amplitude** (o sopro musical).
- **VSD:** a sístole inteira é preenchida por oscilações **intensas e irregulares** (o sopro de banda larga).

---

## 4. Campos do `SinalReconstruido`

| Campo | Origem |
|---|---|
| `roi` | entrada |
| `mapa_suavizado`, `sobel_magnitude`, `laplaciano` | `filtrar_estrutura` |
| `y_extraido`, `colunas_interpoladas`, `taxa_aderencia_mascara` | `extrair_curva_1d` |
| `sinal_percentual`, `t_audio`, `sinal_5khz_fisico`, `pcm_int16` | `reamostrar_e_quantizar` |
| `fs` | construtor |

É a entrada de todo o módulo de análise (pastas 39 a 51).

---

## 5. Como regenerar as imagens

```bash
python resultados/explicacoes/38_extracao__processar/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_fluxo_normal.png`](01_fluxo_normal.png) | As 4 etapas — (a) |
| [`01_fluxo_still.png`](01_fluxo_still.png) | Idem — (b) |
| [`01_fluxo_vsd.png`](01_fluxo_vsd.png) | Idem — (c) |
