"""Regenera as imagens de todas as pastas de explicação.

Uso (a partir da raiz do projeto):
    python resultados/explicacoes/gerar_todas.py
"""

import runpy
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent

falhas = []
for script in sorted(AQUI.glob("[0-9][0-9]_*/gerar_imagens.py")):
    print(f"== {script.parent.name}")
    try:
        runpy.run_path(str(script), run_name="__main__")
    except Exception as erro:  # segue para as próximas pastas
        falhas.append((script.parent.name, erro))
        print(f"   FALHOU: {erro}")

if falhas:
    print(f"\n{len(falhas)} pasta(s) falharam:")
    for nome, erro in falhas:
        print(f"  - {nome}: {erro}")
    sys.exit(1)
print("\nTodas as imagens foram geradas.")
