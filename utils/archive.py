import os
import shutil
from datetime import datetime


def archive_file(source_path: str, base_dir: str, source_name: str) -> str:
    if not os.path.exists(source_path):
        return ''
    archive_dir = os.path.join(base_dir, 'data', 'archive', source_name)
    os.makedirs(archive_dir, exist_ok=True)
    filename = os.path.basename(source_path)
    ts = datetime.utcnow().strftime('%Y%m%d%H%M%S')
    dest = os.path.join(archive_dir, f"{os.path.splitext(filename)[0]}_{ts}{os.path.splitext(filename)[1]}")
    shutil.move(source_path, dest)
    return dest


