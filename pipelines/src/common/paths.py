import os
from pathlib import Path

# Raiz do repositório: pipelines/src/common/paths.py
PROJECT_ROOT = Path(__file__).resolve().parents[3]

# Em containers o pacote fica instalado fora do repositório: defina
# SIGESGUARDA_DATA_DIR apontando para o diretório de dados montado.
DATA_DIR = Path(os.getenv('SIGESGUARDA_DATA_DIR', PROJECT_ROOT / 'data'))

BRONZE_DIR = DATA_DIR / 'bronze'
SILVER_DIR = DATA_DIR / 'silver'
GOLD_DIR = DATA_DIR / 'gold'
