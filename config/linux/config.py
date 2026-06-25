# Конфигурация для Linux

PAS_DB = True                      # включение базы данных (если False, хранение паролей в текстовом файле)
HISTORY_FILE = 'history.log'       # файл-лог
COUNTER_FILE = 'usage.log'         # файл-счётчик
DB_DIR = '/home/security/'
BACKUP_DIR = '/home/security/backups/'

if PAS_DB:
    PASSWORD_FILE = 'passwords.db'    # база данных с паролями
else:
    PASSWORD_FILE = 'passwords.txt'   # текстовый файл с паролями

DB_PATH = DB_DIR + PASSWORD_FILE
