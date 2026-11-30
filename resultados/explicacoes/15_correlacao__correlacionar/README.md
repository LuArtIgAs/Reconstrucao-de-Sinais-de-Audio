# `Correlacao2D.correlacionar`: explicação passo a passo

> **Arquivo:** `src/correlacao.py`, método `Correlacao2D.correlacionar`
> **Etapa do pipeline:** **API pública do Requisito 1**, usada por `FiltroEspacial` e, portanto, pela Etapa 3 do Requisito 2
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. O que faz

Correlação 2D **não normalizada** com *zero padding*, implementada do zero (sem `scipy.signal.correlate2d`, `cv2.filter2D` ou `np.pad`):

```python
@classmethod
def correlacionar(cls, imagem, kernel, didatica=False) -> np.ndarray:
    img, h = cls._preparar(imagem, kernel)      # float64, sem alfa, formas válidas
    return cls._executar(img, h, didatica=didatica)
```

É uma fachada de duas linhas. O trabalho está nas funções das pastas 10 a 14:

```
correlacionar
 ├─ _preparar                         (pasta 10)
 └─ _executar                         (pasta 14)
     └─ _correlacionar_canal_rapida   (pasta 13)   ou   _didatica (pasta 12)
         └─ zero_padding              (pasta 11)
```

**Garantias da saída:**
- mesmo `(altura, largura)` da entrada (e mesmo número de canais, sem o alfa);
- `float64`, **sem recorte de faixa**: negativos e valores > 255 são preservados.

---

## 2. Passo a passo com imagens

### O que a definição implica: um teste de deslocamento

![Deslocamento](01_deslocamento_revela_a_definicao.png)

**Imagem:** [`01_deslocamento_revela_a_definicao.png`](01_deslocamento_revela_a_definicao.png)

Kernel 3 × 3 com **1 no canto inferior-direito** e 0 no resto. Pela fórmula `g(i, j) = Σ h(u, v) f(i + u − 1, j + v − 1)`, o único termo vivo é `u = v = 2`, logo `g(i, j) = f(i + 1, j + 1)`. Cada pixel de saída **copia o vizinho de baixo-direita**, e a imagem inteira se desloca **1 px para cima e para a esquerda**.

É o comportamento que distingue **correlação** de **convolução**: na convolução, o mesmo kernel deslocaria a imagem para **baixo-direita** (pasta 16).

### Validação contra o SciPy

![Validação](02_validacao_scipy.png)

**Imagem:** [`02_validacao_scipy.png`](02_validacao_scipy.png)

Cinco kernels (média, Gauss, Sobel x, Laplaciano e um kernel **par** 1 × 4). Linha de cima: a saída. Linha de baixo: diferença para `scipy.ndimage.correlate(..., mode="constant", cval=0)`, que só é usado aqui, para conferir. Todas as diferenças são **0** (ou da ordem de 1e-13, arredondamento). Isso inclui o kernel par, o que confirma que a convenção de âncora do projeto (centro inferior-direito) é a mesma do SciPy.

### A saída não é cortada

![Saída sem clip](03_saida_sem_clip.png)

**Imagem:** [`03_saida_sem_clip.png`](03_saida_sem_clip.png)

Para uma entrada em [0, 255], o Sobel x sai em **[−1020, 1020]**. A função não interfere: decidir como exibir é trabalho de `para_uint8` (pasta 03). Isso permite usar a saída numericamente, por exemplo na magnitude do Sobel e no centroide da extração.

---

## 3. Como regenerar as imagens

```bash
python resultados/explicacoes/15_correlacao__correlacionar/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_deslocamento_revela_a_definicao.png`](01_deslocamento_revela_a_definicao.png) | Kernel de deslocamento |
| [`02_validacao_scipy.png`](02_validacao_scipy.png) | Saídas e diferença para o SciPy |
| [`03_saida_sem_clip.png`](03_saida_sem_clip.png) | Faixa de valores preservada |
