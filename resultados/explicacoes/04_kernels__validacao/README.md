# `_eh_inteiro` e `_validar_impar_positivo`: explicação passo a passo

> **Arquivo:** `src/kernels.py`, métodos `Kernels._eh_inteiro` e `Kernels._validar_impar_positivo`
> **Etapa do pipeline:** validação dos parâmetros dos kernels (Requisito 1)
> **Imagens desta pasta:** geradas por [`gerar_imagens.py`](gerar_imagens.py)

---

## 1. Onde entram

São chamadas no início das fábricas de kernels, **antes** de qualquer matriz ser criada:

| Fábrica | Valida |
|---|---|
| `Kernels.identidade(tamanho)` | `_validar_impar_positivo(tamanho)` |
| `Kernels.gaussiano(tamanho, sigma)` | `_validar_impar_positivo(tamanho)` + `sigma` finito > 0 |
| `Kernels.media(altura, largura)` | só `_eh_inteiro` e `>= 1` (aceita pares, ex.: 1 × 4) |

---

## 2. Código completo

```python
@staticmethod
def _eh_inteiro(valor: object) -> bool:
    return isinstance(valor, (int, np.integer)) and not isinstance(valor, bool)

@classmethod
def _validar_impar_positivo(cls, tamanho: int, nome: str) -> None:
    if not cls._eh_inteiro(tamanho) or tamanho < 1 or tamanho % 2 == 0:
        raise ValueError(f"tamanho {nome} deve ser inteiro ímpar positivo.")
```

---

## 3. Passo a passo com imagens

### Tabela-verdade

![Tabela-verdade](01_tabela_verdade.png)

**Imagem:** [`01_tabela_verdade.png`](01_tabela_verdade.png)

O que olhar:
- **`np.int64(7)` é aceito.** `isinstance(..., np.integer)` cobre os inteiros do NumPy, que aparecem quando o tamanho vem de uma conta com arrays.
- **`3.0` é recusado**, mesmo sendo "inteiro" matematicamente: um kernel com lado `3.0` quebraria indexações como `tamanho // 2` usadas como índice.
- **`True` é recusado.** Em Python, `bool` é subclasse de `int` (`True == 1`). Sem o `and not isinstance(valor, bool)`, `Kernels.media(True)` seria aceito como 1 × 1 por acidente.
- **`'3'` (string)** não é inteiro.
- **4, 0 e −3** passam em `_eh_inteiro`, mas falham na segunda parte: par, zero e negativo.

A ordem das condições importa: `not cls._eh_inteiro(tamanho)` vem **primeiro**, então `tamanho < 1` nunca é avaliado com uma string (o que lançaria `TypeError` em vez do `ValueError` esperado).

### Por que ímpar

![Por que ímpar](02_por_que_impar.png)

**Imagem:** [`02_por_que_impar.png`](02_por_que_impar.png)

- **3 × 3:** o centro geométrico `(1, 1)` cai **em cima de um pixel**. É a âncora: o pixel de saída corresponde a esse ponto.
- **4 × 4:** o centro geométrico `(1,5; 1,5)` cai **na quina entre quatro pixels**. Não existe pixel central, então a âncora teria de ser escolhida arbitrariamente.

Identidade e Gaussiano são **simétricos em torno do centro** por definição, então exigem lado ímpar. A média aceita lados pares porque a correlação trata a âncora de kernels pares (pastas 11 e 16).

---

## 4. Como regenerar as imagens

```bash
python resultados/explicacoes/04_kernels__validacao/gerar_imagens.py
```

| Arquivo | Conteúdo |
|---|---|
| [`01_tabela_verdade.png`](01_tabela_verdade.png) | Resultado das duas funções para 10 valores |
| [`02_por_que_impar.png`](02_por_que_impar.png) | Centro de kernels ímpar × par |
