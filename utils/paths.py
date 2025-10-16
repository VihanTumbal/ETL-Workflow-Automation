import os


def get_base_dir() -> str:
    base = os.environ.get('ETL_BASE_DIR')
    return base if base else os.getcwd()


def get_reports_dir() -> str:
    base = get_base_dir()
    path = os.path.join(base, 'reports')
    os.makedirs(path, exist_ok=True)
    return path


