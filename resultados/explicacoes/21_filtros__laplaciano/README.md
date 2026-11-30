# `FiltroEspacial.laplaciano`: explicação passo a passo

> **Arquivo:** `src/filtros.py`, método `FiltroEspacial.laplaciano`
> **Etapa do pipeline:** Requisito 1 e Etapa 3 do Requisito 2 (imagem intermediária para análise)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. O que faz

```python
def laplaciano(self, imagem) -> np.ndarray:
    cinza = ManipuladorImagem.para_cinza(imagem)
    return self.aplicar(cinza, Kernels.laplaciano())
```

Converte para cinza e correlaciona com o kernel Laplaciano de 4 vizinhos (pasta 09). A saída é float64 **com sinal**.

---

## 2. Passo a passo com imagens

### O efeito

![Efeito](01_efeito.png)

**Imagem:** [`01_efeito.png`](01_efeito.png)

- **01b (com sinal):** cada contorno aparece como uma **linha dupla** (vermelho/azul). As regiões lisas, tanto os blocos de cor quanto o fundo, ficam em 0.
- **01c (`abs_norm`):** os contornos ficam finos. As listras finas do testpat acendem forte, porque são variações de alta frequência, exatamente o que uma segunda derivada realça.

### Sensibilidade ao ruído

![Sensibilidade a ruído](02_sensibilidade_a_ruido.png)

**Imagem:** [`02_sensibilidade_a_ruido.png`](02_sensibilidade_a_ruido.png)

Shapes com ruído gaussiano (σ = 12). O título de cada quadro mostra a razão entre a resposta nas bordas (percentil 99,9) e a resposta numa área lisa (mediana):
- **Sobel:** razão ≈ 23. As bordas se destacam bem do ruído.
- **Laplaciano:** razão ≈ 16. O ruído "acende" proporcionalmente mais.

**Por quê:** o Sobel tem suavização embutida (`[1 2 1]`); o Laplaciano não, e ainda tem peso −4 no centro. Cada derivada amplifica as altas frequências, e o ruído **é** alta frequência. Por isso, no pipeline, o Laplaciano é aplicado **depois** do Gaussiano (`filtrar_estrutura`, pasta 30).

### No pipeline

O Laplaciano do mapa suavizado vira `08_laplaciano_req1.png`: o miolo do traço fica negativo e as bordas positivas. Assim como o Sobel, é **só para análise visual**; não entra no cálculo de y(x).

---

## 3. Como regenerar as imagens

```bash
python resultados/explicacoes/21_filtros__laplaciano/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_efeito.png`](01_efeito.png) | Resposta com sinal e em módulo no testpat |
| [`02_sensibilidade_a_ruido.png`](02_sensibilidade_a_ruido.png) | Sobel × Laplaciano com ruído |
