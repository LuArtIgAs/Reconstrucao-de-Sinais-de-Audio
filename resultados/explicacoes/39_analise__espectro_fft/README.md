# `_espectro_fft`: explicação passo a passo

> **Arquivo:** `src/analise_espectral.py`, método `AnalisadorAudio._espectro_fft`
> **Etapa do pipeline:** análise do Requisito 2 (base de todas as métricas espectrais e do gráfico de FFT)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. O que faz

Calcula o **espectro de amplitude unilateral** de um sinal real, com janela de Hann e normalização tal que **uma senoide de amplitude A apareça com pico ≈ A**, qualquer que seja o tamanho do sinal.

```python
@staticmethod
def _espectro_fft(sinal, fs):
    n = len(sinal)
    if n == 0:
        return np.array([]), np.array([])
    janela = np.hanning(n)
    soma_janela = float(np.sum(janela))
    freqs = np.fft.rfftfreq(n, d=1.0 / fs)
    if soma_janela <= 0.0:                 # np.hanning(1) == [0]
        return freqs, np.zeros_like(freqs)
    espectro = np.abs(np.fft.rfft(sinal * janela)) * (2.0 / soma_janela)
    espectro[0] *= 0.5                     # DC
    if n % 2 == 0:
        espectro[-1] *= 0.5                # Nyquist
    return freqs, espectro
```

---

## 2. Passo a passo com imagens

![Construção](01_construcao.png)

**Imagem:** [`01_construcao.png`](01_construcao.png)

Sinal de teste: `0,6·sen(120 Hz) + 0,3·sen(300,3 Hz) + 0,2`, com 2500 amostras a 5 kHz (o mesmo formato dos sinais reconstruídos).

### Passo 1: janela de Hann (01a)

`sinal × janela`: a janela (tracejada) vai suavemente de 0 a 1 e volta a 0. A FFT supõe que o trecho se repete periodicamente; sem a janela, o salto entre o fim e o começo do trecho cria frequências falsas (**vazamento espectral**). A janela elimina esse salto.

### Passo 2: `rfft` e eixo de frequências

- `np.fft.rfft`: FFT de sinal **real**. Devolve só as frequências de 0 a fs/2 (1251 valores para n = 2500), porque a outra metade é espelhada.
- `np.fft.rfftfreq(n, 1/fs)`: frequência de cada valor. Resolução **Δf = fs / n = 2 Hz**.

**01b:** o módulo cru da `rfft`. Os picos estão nos lugares certos, mas a altura (~750 a 120 Hz) **depende de n** e da janela; não tem significado físico.

### Passo 3: normalização (01c)

`× 2 / soma(janela)`:
- **÷ soma(janela):** a FFT soma n produtos, e a janela reduz essa soma. Dividir pela soma da janela desfaz as duas coisas.
- **× 2:** a energia de uma senoide real se divide entre +f e −f; a `rfft` só mostra +f, então dobra-se.
- **DC e Nyquist × 0,5:** esses dois bins **não têm par** espelhado, então o × 2 não se aplica a eles.

Resultado: **DC = 0,200, 120 Hz = 0,600**, exatamente as amplitudes do sinal. Os ~300 Hz dão **0,296** e não 0,300: 300,3 Hz não cai exatamente num bin de 2 Hz, então parte da energia vai para os bins vizinhos.

### Normalização e vazamento

![Normalização e vazamento](02_normalizacao_e_vazamento.png)

**Imagem:** [`02_normalizacao_e_vazamento.png`](02_normalizacao_e_vazamento.png)

- **02a:** senoide de amplitude 0,5 com N = 500, 2500 e 10000. Os picos ficam **todos em ≈ 0,5**; só a largura muda (Δf menor com mais amostras).
- **02b (escala log):** com a janela retangular (sem janela), uma frequência fora do bin espalha energia por **todo** o espectro, caindo devagar. Com Hann, a energia fica concentrada perto do pico e cai muito mais rápido.

### Nos sinais reais

![Sinais reais](03_sinais_reais.png)

**Imagem:** [`03_sinais_reais.png`](03_sinais_reais.png)

O espectro do ciclo completo dos 3 sinais reconstruídos. A unidade é a **mesma do sinal**: fração de 100%, porque o `sinal_5khz_fisico` está em escala física. O VSD tem bem mais energia acima de 170 Hz; o Normal e o Still concentram energia abaixo disso.

---

## 3. Casos-limite

- `n = 0`: arrays vazios (não quebra quando a janela sistólica fica fora do sinal).
- `n = 1`: `np.hanning(1) = [0]`, soma 0, então devolve zeros em vez de dividir por zero.

---

## 4. Como regenerar as imagens

```bash
python resultados/explicacoes/39_analise__espectro_fft/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_construcao.png`](01_construcao.png) | Janela, FFT crua, FFT normalizada |
| [`02_normalizacao_e_vazamento.png`](02_normalizacao_e_vazamento.png) | Independência de N; Hann × retangular |
| [`03_sinais_reais.png`](03_sinais_reais.png) | Espectro dos 3 sinais |
