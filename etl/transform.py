from typing import Dict, Any
import pandas as pd
from utils.logger import get_logger
import json


_TYPE_MAP = {
    'int': 'Int64',
    'float': 'float64',
    'str': 'string',
    'date': 'datetime64[ns]',
    'datetime': 'datetime64[ns]',
}


def _enforce_types(df: pd.DataFrame, columns: Dict[str, str]) -> pd.DataFrame:
    for col, dtype in columns.items():
        if dtype in ('date', 'datetime'):
            df[col] = pd.to_datetime(df[col], errors='coerce')
        elif dtype == 'int':
            df[col] = pd.to_numeric(df[col], errors='coerce').astype('Int64')
        elif dtype == 'float':
            df[col] = pd.to_numeric(df[col], errors='coerce')
        elif dtype == 'str':
            df[col] = df[col].astype('string')
    return df


def transform_data(df: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
    logger = get_logger('etl')

    df = df.drop_duplicates()

    non_null_cols = config.get('validation', {}).get('non_null', [])
    if non_null_cols:
        # capture rows that would be dropped (row-level errors)
        mask = df[non_null_cols].isnull().any(axis=1)
        if mask.any():
            error_rows = df.loc[mask]
            # minimal inline capture to logs; DB capture handled in load.py
            logger.info(f"Dropping {len(error_rows)} rows due to non-null violation on {non_null_cols}")
        df = df.dropna(subset=non_null_cols)

    df = _enforce_types(df, config.get('columns', {}))

    unique_cols = config.get('validation', {}).get('unique', [])
    if unique_cols:
        before = len(df)
        df = df.drop_duplicates(subset=unique_cols, keep='last')
        removed = before - len(df)
        if removed:
            logger.info(f"Removed {removed} duplicate rows based on {unique_cols}")

    logger.info(f"Transformed {len(df)} valid records")
    return df


