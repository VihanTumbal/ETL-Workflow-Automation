ETL Workflow Automation System for Supply Chain Data

Overview
This project provides a modular Python ETL framework orchestrated by Apache Airflow to extract CSVs, transform/validate with pandas, and load into PostgreSQL using SQLAlchemy.

Structure
- config/: YAML configs per source
- data/raw/: incoming CSVs
- data/warehouse/: destination area (optional staging)
- etl/: extract, transform, load modules
- dags/: Airflow DAGs
- utils/: shared utilities (logger)
- logs/: runtime logs
- reports/: run summaries

Quick start
1) Python 3.10+
2) Create virtual env and install requirements: pip install -r requirements.txt
3) Create .env from .env.example and set DB credentials.
4) Place CSVs in data/raw/ and update YAMLs in config/.
5) Run with Airflow or call modules directly for local testing.

Environment
The app reads PostgreSQL connection from environment variables. See .env.example.

Airflow
Option A: Local Airflow via Docker Compose
- Install Docker Desktop
- From project root: `docker compose -f docker-compose.airflow.yml up -d`
- Open `http://localhost:8080` and enable `supply_chain_etl`

Option B: WSL native install (Ubuntu) and point dags_folder to `dags/`

Logging
Logs are written to logs/etl_run_<date>.log. You can override path via ETL_LOG_DIR.

Migrations (Alembic)
- Ensure .env is set with Postgres creds
- Initialize DB objects: `alembic upgrade head`

Archiving
- After successful loads, source files in `data/raw/` are moved to `data/archive/<source_name>/` with a timestamped filename.


