import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from etl.extract import read_config, extract_data  # noqa: E402
from etl.transform import transform_data  # noqa: E402
from etl.load import load_data, get_engine  # noqa: E402


def run_for(config_filename: str):
    cfg_path = os.path.join(BASE_DIR, 'config', config_filename)
    cfg = read_config(cfg_path)
    df = extract_data(cfg)
    df = transform_data(df, cfg)
    engine = get_engine()
    load_data(df, cfg, engine)


def main():
    for name in ['suppliers.yaml', 'production.yaml', 'inventory.yaml']:
        run_for(name)
    print('PostgreSQL run completed.')


if __name__ == '__main__':
    main()


