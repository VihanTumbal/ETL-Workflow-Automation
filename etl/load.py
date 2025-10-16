import os
from typing import Dict, Any, Iterable
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from dotenv import load_dotenv
from utils.logger import get_logger
import json


def get_engine() -> Engine:
    load_dotenv()
    host = os.getenv('POSTGRES_HOST', 'localhost')
    port = os.getenv('POSTGRES_PORT', '5432')
    db = os.getenv('POSTGRES_DB', 'etl_warehouse')
    user = os.getenv('POSTGRES_USER', 'etl_user')
    pwd = os.getenv('POSTGRES_PASSWORD', 'changeme')
    url = f"postgresql+psycopg2://{user}:{pwd}@{host}:{port}/{db}"
    return create_engine(url, pool_pre_ping=True)


def _ensure_table(engine: Engine, table: str, df_sample: pd.DataFrame, unique_cols: Iterable[str] | None) -> None:
    # Create table if not exists using pandas to_sql with if_exists='append'
    # by attempting to write zero rows
    with engine.begin() as conn:
        df_sample.head(0).to_sql(table, conn, if_exists='append', index=False)
        # For PostgreSQL, ensure a unique index exists for ON CONFLICT to work
        if engine.dialect.name == 'postgresql' and unique_cols:
            index_name = f"ux_{table}_{'_'.join(unique_cols)}"
            cols_sql = ", ".join([f'"{c}"' for c in unique_cols])
            conn.execute(text(
                f'CREATE UNIQUE INDEX IF NOT EXISTS "{index_name}" ON "{table}" ({cols_sql});'
            ))


def upsert_dataframe(df: pd.DataFrame, table: str, engine: Engine, unique_cols: Iterable[str] | None) -> None:
    # SQLite fallback: replace table on each load for smoke/local testing
    if engine.dialect.name == 'sqlite':
        df.to_sql(table, engine, if_exists='replace', index=False)
        return
    if not unique_cols:
        df.to_sql(table, engine, if_exists='append', index=False)
        return

    # Write to temp table and merge
    temp_table = f"{table}_staging"
    df.to_sql(temp_table, engine, if_exists='replace', index=False)

    # Build MERGE-like upsert using ON CONFLICT (PostgreSQL)
    cols = list(df.columns)
    non_key_cols = [c for c in cols if c not in unique_cols]
    on_conflict = ",".join(unique_cols)
    set_assignments = ", ".join([f'"{c}" = EXCLUDED."{c}"' for c in non_key_cols])
    col_list = ", ".join([f'"{c}"' for c in cols])

    sql = f"""
        INSERT INTO "{table}" ({col_list})
        SELECT {col_list} FROM "{temp_table}"
        ON CONFLICT ({on_conflict}) DO UPDATE SET {set_assignments};
    """
    with engine.begin() as conn:
        conn.execute(text(sql))
        conn.execute(text(f'DROP TABLE IF EXISTS "{temp_table}"'))


def load_data(df: pd.DataFrame, config: Dict[str, Any], engine: Engine | None = None) -> None:
    logger = get_logger('etl')
    engine = engine or get_engine()
    table_name = config["target_table"]
    unique_cols = config.get('validation', {}).get('unique', [])
    _ensure_table(engine, table_name, df, unique_cols)
    upsert_dataframe(df, table_name, engine, unique_cols)
    logger.info(f"Loaded {len(df)} rows into table {table_name}")

    # Archive source file after successful load
    try:
        from utils.paths import get_base_dir
        from utils.archive import archive_file
        base = get_base_dir()
        src_path = config.get('input_path')
        abs_path = os.path.join(base, src_path) if not os.path.isabs(src_path) else src_path
        archived = archive_file(abs_path, base, config.get('source_name', table_name))
        if archived:
            logger.info(f"Archived source file to {archived}")
    except Exception as e:
        logger.warning(f"Archiving failed: {e}")


if __name__ == '__main__':
    # Simple smoke run disabled; this module is used by DAG or script
    pass


