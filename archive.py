import tarfile
import os
from config import *


def create_backup():
    source_file = os.path.join(DB_DIR, PASSWORD_FILE)
    archive_path = os.path.join(DB_DIR, 'backup.tar.gz')

    if not os.path.isfile(source_file):
        print(f"Ошибка: файл '{source_file}' не найден. Архивация не выполнена.")
        return

    with tarfile.open(archive_path, 'w:gz') as tar:
        tar.add(source_file, arcname=PASSWORD_FILE)
        print(f"Архив {'backup.tar.gz'} создан!")

    size = os.path.getsize(archive_path)
    print(f"Размер архива: {size} байт.")


create_backup()
