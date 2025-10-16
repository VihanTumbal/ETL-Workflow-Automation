import os
import sys
import pandas as pd
from sqlalchemy import create_engine

from etl.extract import read_config, extract_data
from etl.transform import transform_data
from etl.load import load_data


BASE_DIR = os.path.dirname(os.path.dirname(__file__))
# Ensure project root is on sys.path so 'etl' and 'utils' can be imported
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)


def run_source(config_name: str, engine):
    cfg = read_config(os.path.join(BASE_DIR, 'config', config_name))
    df = extract_data(cfg)
    df = transform_data(df, cfg)
    load_data(df, cfg, engine)


def main():
    # SQLite database for smoke testing
    db_path = os.path.join(BASE_DIR, 'data', 'warehouse', 'smoke_test.db')
    engine = create_engine(f'sqlite:///{db_path}')
    for cfg in ['suppliers.yaml', 'production.yaml', 'inventory.yaml']:
        run_source(cfg, engine)
    print('Smoke test completed.')


if __name__ == '__main__':
    main()



