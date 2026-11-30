# `FiltroEspacial.gaussiano`: explicação passo a passo

> **Arquivo:** `src/filtros.py`, método `FiltroEspacial.gaussiano`
> **Etapa do pipeline:** **Etapa 3 do Requisito 2**: é o filtro cuja saída alimenta a extração da curva
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. O que faz

```python
def gaussiano(self, imagem, tamanho: int = 5, sigma: float = 1.0) -> np.ndarray:
    return self.aplicar(imagem, Kernels.gaussiano(tamanho, sigma))
```

Pede o kernel gaussiano (pasta 07) e correlaciona. Como a média, **não** converte para cinza.

No pipeline é chamado assim (`ExtratorSinalAudio.filtrar_estrutura`, pasta 30):

```python
self.filtro.gaussiano(mapa_curva_limpa, tamanho=3, sigma=0.8)
```

Repare que lá a entrada **não** é a imagem RGB: é o `mapa_curva_limpa`, um mapa 2D de proeminência azul com fundo 0. As imagens desta pasta usam o RGB só para o efeito ficar visível a olho.

---

## 2. Passo a passo com imagens

### Efeito na curva para vários parâmetros

![Efeito na curva](01_efeito_na_curva.png)

**Imagem:** [`01_efeito_na_curva.png`](01_efeito_na_curva.png)

Zoom no S1 do painel (a):
- **3 × 3, σ = 0,8 (pipeline):** quase idêntico ao original. Só suaviza o serrilhado dos pixels do traço.
- **5 × 5, σ = 1,2:** traço mais grosso e claro.
- **9 × 9, σ = 2:** os picos finos começam a se fundir.
- **15 × 15, σ = 4:** a forma de onda vira uma mancha. Os picos de S1 desaparecem e as bordas escurecem por causa do *zero padding* (pasta 11).
- **Média 5 × 5:** comparável ao Gaussiano 9 × 9 em borrão, com transições mais "quadradas".

### Perfil vertical: o que acontece com o traço

![Perfil](02_perfil.png)

**Imagem:** [`02_perfil.png`](02_perfil.png)

Uma coluna (x = 75) vista como gráfico de intensidade. O traço da curva é um **vale** (escuro no fundo branco):
- **Gaussiano 3, σ 0,8:** o vale fica um pouco mais raso, mas a **posição do mínimo não muda**.
- **Gaussiano 9, σ 2** e **média 9:** o vale fica raso e largo. A posição ainda é próxima, mas picos estreitos vizinhos começam a se misturar.

**Por que suavizar então?** A extração calcula a altura do traço como **média ponderada** pela intensidade (centroide, pasta 35). Um traço serrilhado, com degraus de 1 px, gera um y(x) com ruído de quantização. A suavização leve espalha a intensidade de forma contínua e o centroide passa a ter **precisão subpixel**, sem deslocar os picos.

---

## 3. Como regenerar as imagens

```bash
python resultados/explicacoes/19_filtros__gaussiano/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_efeito_na_curva.png`](01_efeito_na_curva.png) | 4 Gaussianos + média no S1 |
| [`02_perfil.png`](02_perfil.png) | Perfil vertical do traço |
