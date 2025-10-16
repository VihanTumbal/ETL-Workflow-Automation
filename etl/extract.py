import os
from typing import Dict, Any
import pandas as pd
import yaml
from utils.logger import get_logger


def read_config(config_path: str) -> Dict[str, Any]:
    with open(config_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def validate_columns(df: pd.DataFrame, expected: Dict[str, str]) -> None:
    missing = [c for c in expected.keys() if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")


def extract_data(config: Dict[str, Any]) -> pd.DataFrame:
    logger = get_logger('etl')
    path = config["input_path"]
    abs_path = os.path.join(os.getcwd(), path) if not os.path.isabs(path) else path

    if not os.path.exists(abs_path):
        logger.warning(f"File not found: {abs_path}")
        raise FileNotFoundError(abs_path)

    ext = os.path.splitext(abs_path)[1].lower()
    if ext in ['.csv', '.txt']:
        df = pd.read_csv(abs_path)
    elif ext in ['.xlsx', '.xls']:
        df = pd.read_excel(abs_path)
    else:
        raise ValueError(f"Unsupported file type: {ext}")

    validate_columns(df, config.get('columns', {}))

    logger.info(f"Extracted {len(df)} records from {os.path.basename(abs_path)}")
    return df


if __name__ == '__main__':
    import sys
    cfg_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join('config', 'suppliers.yaml')
    cfg = read_config(cfg_path)
    _ = extract_data(cfg)


