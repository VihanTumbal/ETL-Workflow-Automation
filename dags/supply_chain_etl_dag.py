from datetime import datetime, timedelta
import os
import yaml
import pandas as pd
from airflow import DAG
from airflow.operators.python import PythonOperator, get_current_context

from etl.extract import extract_data, read_config
from etl.transform import transform_data
from etl.load import load_data, get_engine
from utils.paths import get_reports_dir
from utils.logger import get_logger


BASE_DIR = os.environ.get('ETL_BASE_DIR', os.getcwd())


def _run_for_source(config_file: str):
    logger = get_logger('etl')
    cfg_path = os.path.join(BASE_DIR, 'config', config_file)
    cfg = read_config(cfg_path)
    df = extract_data(cfg)
    df = transform_data(df, cfg)
    engine = get_engine()
    load_data(df, cfg, engine)
    # Optionally append to per-run summary CSV
    reports_dir = get_reports_dir()
    summary_path = os.path.join(
        reports_dir, f"etl_summary_{datetime.utcnow().strftime('%Y-%m-%d')}.csv"
    )
    row = {
        'source_name': cfg['source_name'],
        'records_extracted': len(df),
        'records_loaded': len(df),
        'errors': 0,
        'duration_sec': 0,
    }
    try:
        if os.path.exists(summary_path):
            pd.DataFrame([row]).to_csv(summary_path, mode='a', header=False, index=False)
        else:
            pd.DataFrame([row]).to_csv(summary_path, index=False)
    except Exception as e:
        logger.warning(f"Failed to write summary: {e}")


default_args = {
    'owner': 'etl',
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
}


with DAG(
    'supply_chain_etl',
    schedule_interval='@daily',
    start_date=datetime(2025, 10, 17),
    catchup=False,
    default_args=default_args,
) as dag:

    suppliers_task = PythonOperator(
        task_id='suppliers_etl',
        python_callable=_run_for_source,
        op_kwargs={'config_file': 'suppliers.yaml'},
    )

    production_task = PythonOperator(
        task_id='production_etl',
        python_callable=_run_for_source,
        op_kwargs={'config_file': 'production.yaml'},
    )

    inventory_task = PythonOperator(
        task_id='inventory_etl',
        python_callable=_run_for_source,
        op_kwargs={'config_file': 'inventory.yaml'},
    )

    # Run sequentially to model extract->transform->load per source
    suppliers_task >> production_task >> inventory_task


