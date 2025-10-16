import os
from datetime import datetime
import logging
from logging.handlers import RotatingFileHandler

LOG_DIR = os.environ.get('ETL_LOG_DIR', r'C:\ETL Workflow automation\logs')
os.makedirs(LOG_DIR, exist_ok=True)

LOG_FORMAT = '[%(asctime)s] %(levelname)s %(message)s'
DATE_FORMAT = '%Y-%m-%d %H:%M:%S'


class RunContextFilter(logging.Filter):
    def __init__(self, run_id: str | None = None) -> None:
        super().__init__()
        self.run_id = run_id or datetime.utcnow().strftime('%Y%m%d%H%M%S')

    def filter(self, record: logging.LogRecord) -> bool:
        if not hasattr(record, 'run_id'):
            record.run_id = self.run_id
        return True


def get_logger(name: str = 'etl', run_id: str | None = None) -> logging.Logger:
    logger = logging.getLogger(name)
    if getattr(logger, '_initialized', False):
        return logger

    logger.setLevel(logging.INFO)

    ch = logging.StreamHandler()
    ch.setFormatter(logging.Formatter(LOG_FORMAT, DATE_FORMAT))

    log_file = os.path.join(
        LOG_DIR, f"etl_run_{datetime.utcnow().strftime('%Y-%m-%d')}.log"
    )
    fh = RotatingFileHandler(log_file, maxBytes=5_000_000, backupCount=5, encoding='utf-8')
    fh.setFormatter(logging.Formatter(LOG_FORMAT, DATE_FORMAT))

    run_filter = RunContextFilter(run_id)
    ch.addFilter(run_filter)
    fh.addFilter(run_filter)

    logger.addHandler(ch)
    logger.addHandler(fh)

    logger._initialized = True  # type: ignore[attr-defined]
    return logger


if __name__ == '__main__':
    log = get_logger()
    log.info('Logger initialized')


