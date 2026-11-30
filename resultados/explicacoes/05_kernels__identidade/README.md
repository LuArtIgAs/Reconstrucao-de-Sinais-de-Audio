# `identidade`: explicação passo a passo

> **Arquivo:** `src/kernels.py`, método `Kernels.identidade`
> **Etapa do pipeline:** Requisito 1 (kernel de teste) e caso-limite do Gaussiano
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. O que faz

Cria um kernel `tamanho × tamanho` com **1 no centro e 0 no resto**. Correlacionar uma imagem com ele devolve a **própria imagem**.

```python
@classmethod
def identidade(cls, tamanho: int = 3) -> np.ndarray:
    cls._validar_impar_positivo(tamanho, "da identidade")
    h = np.zeros((tamanho, tamanho), dtype=np.float64)
    h[tamanho // 2, tamanho // 2] = 1.0
    return h
```

---

## 2. Onde é usado

1. **Teste do Requisito 1:** `testar_requisito1.py` aplica a identidade e confere que a saída é igual à entrada. Se a correlação deslocasse a imagem 1 px, ou se o padding estivesse errado, esse teste falharia.
2. **Gaussiano com σ minúsculo:** em `Kernels.gaussiano`, se `2σ²` sofre *underflow* para 0, a função devolve `identidade(tamanho)`, porque o Gaussiano tende a um impulso quando σ → 0 (pasta 07).

---

## 3. Passo a passo com imagens

### O kernel

![Kernel](01_kernel.png)

**Imagem:** [`01_kernel.png`](01_kernel.png)

`identidade(1)`, `identidade(3)` e `identidade(5)`. O 1 fica sempre em `(tamanho // 2, tamanho // 2)`: `(0, 0)`, `(1, 1)` e `(2, 2)`. A divisão inteira `//` é o que exige lado ímpar: para lado 4, `4 // 2 = 2` não seria o centro.

### O efeito na imagem

![Efeito](02_efeito_na_imagem.png)

**Imagem:** [`02_efeito_na_imagem.png`](02_efeito_na_imagem.png)

- **02a:** recorte de `Shapes.png`.
- **02b:** a mesma imagem depois de `correlacionar(..., identidade(3))`.
- **02c:** a diferença é **exatamente 0** em todos os pixels. Cada pixel de saída é `1 × (pixel central) + 0 × (vizinhos)`. Mesmo na borda, os zeros do padding são multiplicados por 0 e não interferem.

---

## 4. Como regenerar as imagens

```bash
python resultados/explicacoes/05_kernels__identidade/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_kernel.png`](01_kernel.png) | Identidade 1 × 1, 3 × 3, 5 × 5 |
| [`02_efeito_na_imagem.png`](02_efeito_na_imagem.png) | Entrada, saída e diferença nula |
