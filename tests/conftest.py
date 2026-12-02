# Este arquivo é lido automaticamente pelo pytest antes dos testes.
# Ele deixa os testes enxergarem os arquivos da pasta src.
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
