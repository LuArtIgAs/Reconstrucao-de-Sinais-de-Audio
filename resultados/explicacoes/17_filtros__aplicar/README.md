# `FiltroEspacial.aplicar`: explicação passo a passo

> **Arquivo:** `src/filtros.py`, método `FiltroEspacial.aplicar` (e o construtor `__init__`)
> **Etapa do pipeline:** ponte entre o Requisito 1 e o Requisito 2
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. O que faz

```python
class FiltroEspacial:
    def __init__(self, didatica: bool = False) -> None:
        self.didatica = didatica

    def aplicar(self, imagem, kernel) -> np.ndarray:
        return Correlacao2D.correlacionar(imagem, kernel, didatica=self.didatica)
```

Correlaciona uma imagem com **qualquer kernel**, lembrando da escolha `didatica` feita na construção do objeto. Todos os outros métodos de `FiltroEspacial` (média, Gaussiano, Sobel, Laplaciano) chamam `aplicar` com um kernel específico.

---

## 2. Passo a passo com imagens

### Um kernel arbitrário

![Kernel arbitrário](01_kernel_arbitrario.png)

**Imagem:** [`01_kernel_arbitrario.png`](01_kernel_arbitrario.png)

Um kernel de "relevo" que não existe em `Kernels`. `aplicar` aceita qualquer matriz 2D. O quadro **01d** compara `FiltroEspacial(didatica=False)` com `FiltroEspacial(didatica=True)`: a diferença é zero. O parâmetro muda só a **velocidade**, nunca o resultado.

### Onde fica na arquitetura

![Arquitetura](02_arquitetura.png)

**Imagem:** [`02_arquitetura.png`](02_arquitetura.png)

`FiltroEspacial` é uma **fachada**: quem usa (o `ExtratorSinalAudio` do Requisito 2) pede "um Gaussiano 3 × 3" sem saber como kernels são construídos nem como a correlação funciona. Cada método:
1. pede o kernel à fábrica `Kernels`;
2. (Sobel/Laplaciano) converte para cinza;
3. chama `aplicar` → `Correlacao2D.correlacionar`.

É assim que o Requisito 2 cumpre a exigência de **reaproveitar a correlação feita à mão** do Requisito 1, em vez de usar o SciPy.

---

## 3. Como regenerar as imagens

```bash
python resultados/explicacoes/17_filtros__aplicar/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_kernel_arbitrario.png`](01_kernel_arbitrario.png) | Kernel livre; didática = rápida |
| [`02_arquitetura.png`](02_arquitetura.png) | Fachada → fábrica → motor |
