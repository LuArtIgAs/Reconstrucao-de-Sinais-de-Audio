# `para_uint8` e `salvar`: explicação passo a passo

> **Arquivo:** `src/imagem.py`, métodos `ManipuladorImagem.para_uint8` e `ManipuladorImagem.salvar`
> **Etapa do pipeline:** exportação de resultados (Requisito 1 e imagens intermediárias do Requisito 2)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

As duas funções estão juntas porque `salvar` é só `para_uint8` + gravar no disco.

---

## Sumário

1. [O problema](#1-o-problema)
2. [Código completo](#2-código-completo)
3. [Passo a passo com imagens](#3-passo-a-passo-com-imagens)
4. [`salvar`](#4-salvar)
5. [Qual modo o projeto usa em cada caso](#5-qual-modo-o-projeto-usa-em-cada-caso)
6. [Como regenerar as imagens](#6-como-regenerar-as-imagens)

---

## 1. O problema

Toda a matemática do projeto trabalha em `float64`, e os resultados podem sair da faixa de uma imagem:
- um Gaussiano devolve valores em [0, 255], mas não inteiros;
- um Sobel devolve valores **negativos** e muito acima de 255;
- um arquivo PNG só aceita inteiros de 0 a 255 (`uint8`).

`para_uint8` resolve essa ponte, com **dois modos** para os dois tipos de filtro.

---

## 2. Código completo

```python
EPS_MAXIMO_NULO = 1e-12

@staticmethod
def para_uint8(matriz: np.ndarray, modo: str = "clip") -> np.ndarray:
    arr = np.asarray(matriz, dtype=np.float64)

    if modo == "clip":
        return np.clip(np.round(arr), 0, 255).astype(np.uint8)

    if modo == "abs_norm":
        abs_val = np.abs(arr)
        vmax = float(abs_val.max()) if abs_val.size > 0 else 0.0
        if vmax < EPS_MAXIMO_NULO:
            return np.zeros(arr.shape, dtype=np.uint8)
        return np.round(255.0 * abs_val / vmax).astype(np.uint8)

    raise ValueError(f"modo de exportação desconhecido: {modo}")

@classmethod
def salvar(cls, matriz, caminho, modo="clip") -> Path:
    destino = Path(caminho)
    destino.parent.mkdir(parents=True, exist_ok=True)
    img_u8 = cls.para_uint8(matriz, modo=modo)
    if img_u8.ndim == 3 and img_u8.shape[2] == 1:
        img_u8 = img_u8[:, :, 0]
    Image.fromarray(img_u8).save(destino)
    return destino
```

---

## 3. Passo a passo com imagens

### Passo 1: de onde vêm os valores fora da faixa

![Faixas de valores](01_faixas_de_valores_float.png)

**Imagem:** [`01_faixas_de_valores_float.png`](01_faixas_de_valores_float.png)

Histogramas (escala log) de três matrizes float64, com a faixa `uint8` em verde:
- **entrada (cinza):** só 0 e 255 (Shapes é preto e branco).
- **Gaussiano 5 × 5:** continua dentro de [0, 255], com valores intermediários nas bordas. Os pesos somam 1, então a média nunca sai da faixa.
- **Sobel Gx:** de cerca de −1020 a +1020. Os pesos somam 0 e a saída mede **variação**, não brilho.

### Passo 2: os dois modos lado a lado

![clip vs abs_norm](02_clip_vs_abs_norm.png)

**Imagem:** [`02_clip_vs_abs_norm.png`](02_clip_vs_abs_norm.png)

**Linha de cima (Gaussiano):**
- **02b `clip`:** arredonda e corta. Como os valores já estão em [0, 255], o resultado é fiel.
- **02c `abs_norm`:** idêntico neste caso, porque o máximo já é ≈ 255.

**Linha de baixo (Sobel Gx):**
- **02d:** a saída real, com sinal (vermelho positivo, azul negativo).
- **02e `clip`:** **errado**. Todos os negativos viram 0 (preto), então a borda vertical do meio (azul em 02d) **desaparece**. Os positivos acima de 255 saturam.
- **02f `abs_norm`:** correto. `|x|` torna as bordas negativas visíveis e a divisão pelo máximo leva o maior valor a 255.

### Passo 3: as curvas de transferência

![Curvas de transferência](03_curvas_de_transferencia.png)

**Imagem:** [`03_curvas_de_transferencia.png`](03_curvas_de_transferencia.png)

Para uma entrada de −1000 a 1000:
- **clip** é uma rampa de 0 a 255 e depois uma reta horizontal; tudo abaixo de 0 vira 0.
- **abs_norm** é um "V": −1000 e +1000 dão 255, e 0 dá 0.

### O caso especial `vmax < 1e-12`

Se a matriz for toda zero (ex.: Laplaciano de uma imagem constante), `255 * abs / vmax` seria `0 / 0 = NaN`. A função devolve uma imagem preta em vez disso.

---

## 4. `salvar`

1. `mkdir(parents=True, exist_ok=True)`: cria `resultados/requisito2/intermediarias/normal/` etc. se ainda não existirem.
2. `para_uint8(matriz, modo)`: a conversão acima.
3. `(H, W, 1)` → `(H, W)`: o Pillow não aceita um terceiro eixo de tamanho 1.
4. `Image.fromarray(...).save(destino)`: o formato é deduzido da extensão (`.png`).

---

## 5. Qual modo o projeto usa em cada caso

Em `AnalisadorAudio.salvar_intermediarias` (pasta 48):

| Arquivo | Modo | Motivo |
|---|---|---|
| `01_roi_painel.png`, `02_roi_plot.png`, `04_mascara...` | `clip` | já são imagens RGB uint8 |
| `03_sem_grid_eixos.png`, `05_curva_limpa.png` | `abs_norm` | proeminência azul vai até ~240; normalizar realça |
| `06_gaussiano`, `07_sobel`, `08_laplaciano` | `abs_norm` | Sobel e Laplaciano têm sinal e faixa arbitrária |

---

## 6. Como regenerar as imagens

```bash
python resultados/explicacoes/03_imagem__para_uint8_e_salvar/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_faixas_de_valores_float.png`](01_faixas_de_valores_float.png) | Histogramas das saídas float |
| [`02_clip_vs_abs_norm.png`](02_clip_vs_abs_norm.png) | Os dois modos em passa-baixa e derivativo |
| [`03_curvas_de_transferencia.png`](03_curvas_de_transferencia.png) | Entrada float → saída uint8 |
