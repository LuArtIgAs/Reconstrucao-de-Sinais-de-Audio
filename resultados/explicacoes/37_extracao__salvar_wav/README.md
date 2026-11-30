# `salvar_wav`: explicação passo a passo

> **Arquivo:** `src/extracao_audio.py`, método `ExtratorSinalAudio.salvar_wav`
> **Etapa do pipeline:** Requisito 2, **Etapa 5** (gravação do áudio)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. O que faz

```python
@staticmethod
def salvar_wav(pcm_int16, caminho, fs: int = 5000) -> Path:
    destino = Path(caminho)
    destino.parent.mkdir(parents=True, exist_ok=True)
    dados = np.asarray(pcm_int16, dtype="<i2")     # little-endian signed 16-bit

    with wave.open(str(destino), "wb") as wav:
        wav.setnchannels(1)                        # mono
        wav.setsampwidth(2)                        # 16 bits = 2 bytes
        wav.setframerate(int(fs))                  # 5000 Hz
        wav.writeframes(dados.tobytes())
    return destino
```

Usa só o módulo `wave` da biblioteca padrão. O formato exigido pela especificação: **PCM 16 bits, mono, 5000 Hz**.

---

## 2. Passo a passo com imagens

### A estrutura do arquivo

![Estrutura do arquivo](01_estrutura_do_arquivo.png)

**Imagem:** [`01_estrutura_do_arquivo.png`](01_estrutura_do_arquivo.png)

- **01a:** os primeiros 64 bytes do `.wav` gerado para o painel (a). O cabeçalho de **44 bytes** contém os blocos `RIFF`, `WAVE`, `fmt ` (formato: PCM, 1 canal, 5000 Hz, 2 bytes/amostra) e `data`, escritos pelo `wave` a partir dos três `set*`. Depois vêm as amostras. Tamanho total: 44 + 2500 × 2 = **5044 bytes**.
- **01b:** como cada amostra vira 2 bytes. O WAV exige **little-endian** (byte menos significativo primeiro). `dtype="<i2"` força essa ordem (`<` = little-endian, `i` = inteiro com sinal, `2` = 2 bytes) independente da máquina. Negativos usam complemento de dois, por exemplo −1 = `0xffff` → bytes `ff ff`.

Na maioria dos computadores (x86, ARM) o `int16` nativo já é little-endian, e o `<i2` é uma garantia de portabilidade.

### Ida e volta

![Ida e volta](02_ida_e_volta.png)

**Imagem:** [`02_ida_e_volta.png`](02_ida_e_volta.png)

O arquivo é gravado numa pasta temporária, relido com `wave` e comparado com o array original: **idênticos amostra por amostra**. O formato é sem perdas.

---

## 3. Saída real

`reconstruir_audio.py` grava `resultados/requisito2/audio/normal.wav`, `still.wav` e `vsd.wav`, com 2500 amostras (0,5 s) cada. Os três são normalizados para pico de ±31129 (pasta 36).

---

## 4. Como regenerar as imagens

```bash
python resultados/explicacoes/37_extracao__salvar_wav/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_estrutura_do_arquivo.png`](01_estrutura_do_arquivo.png) | Bytes do cabeçalho e codificação little-endian |
| [`02_ida_e_volta.png`](02_ida_e_volta.png) | Gravar e reler dá o mesmo sinal |
