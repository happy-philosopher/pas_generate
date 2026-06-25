import sys
import os
import base64
import sqlite3
import shutil
import time
from datetime import datetime
from password_generator import generate_password
from config import *
from usage_monitor import count_operations


def encrypt_password(password):
    return base64.b64encode(password.encode()).decode()


def decrypt_password(encrypted_password):
    return base64.b64decode(encrypted_password).decode()


# Работа с текстовым файлом
def read_data():
    """Считать данные из файла (формат: сервис логин зашифрованный_пароль)."""
    if not os.path.exists(DB_PATH):
        return []
    data = []
    with open(DB_PATH, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            parts = line.split(maxsplit=2)  # разделяем на 3 части
            if len(parts) != 3:
                print(f"Ошибка формата в строке {line_num}: {line}")
                continue
            service, login, encrypted_password = parts
            data.append({
                'service': service,
                'login': login,
                'encrypted_password': encrypted_password
            })
    return data


def write_data(data):
    """Записать данные в текстовый файл."""
    with open(DB_PATH, 'w', encoding='utf-8') as f:
        for entry in data:
            f.write(f"{entry['service']} {entry['login']} {entry['encrypted_password']}\n")


def init_storage():
    """Инициализация хранилища (БД или файл)."""
    if PAS_DB:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('''CREATE TABLE IF NOT EXISTS passwords
                     (service TEXT PRIMARY KEY, login TEXT, password TEXT)''')
        conn.commit()
        conn.close()
    else:
        # Создаём директорию, если её нет
        os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
        # Создаём пустой файл, если его нет
        if not os.path.exists(DB_PATH):
            open(DB_PATH, 'w', encoding='utf-8').close()


def add_password(service_app, login, password=None):
    if password is None:
        print("Выберите уровень генерации пароля:")
        print("1 - Простой (8 букв)")
        print("2 - Сложный (12 символов, буквы+цифры+спецсимволы)")
        choice = input("Ваш выбор (1/2): ")
        if choice == '1':
            password = generate_password('simple')
        elif choice == '2':
            password = generate_password('complex')
        else:
            print("Неверный выбор!")
            return

    encrypted_password = encrypt_password(password)

    if PAS_DB:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        try:
            c.execute("INSERT INTO passwords (service, login, password) VALUES (?, ?, ?)",
                      (service_app, login, encrypted_password))
            conn.commit()
            print(f"Пароль для сервиса {service_app} успешно добавлен!")
        except sqlite3.IntegrityError:
            print(f"Сервис {service_app} уже существует!")
        finally:
            conn.close()
    else:
        data = read_data()
        service_exists = any(entry['service'] == service_app for entry in data)
        if service_exists:
            print(f"Сервис {service_app} уже существует!")
        else:
            data.append({'service': service_app, 'login': login, 'encrypted_password': encrypted_password})
            write_data(data)
            print(f"Пароль для сервиса {service_app} успешно добавлен!")

    log_history('add')
    count_operations()


def list_services():
    if PAS_DB:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT service FROM passwords")
        services = [row[0] for row in c.fetchall()]
        conn.close()
    else:
        data = read_data()
        services = [entry['service'] for entry in data]

    if services:
        print("Сохранённые сервисы:")
        for service_app in services:
            print(f"- {service_app}")
    else:
        print("Нет сохранённых сервисов.")
    log_history('list')
    count_operations()


def get_password(service_app):
    if PAS_DB:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT login, password FROM passwords WHERE service = ?", (service_app,))
        result = c.fetchone()
        conn.close()
        if result:
            login, encrypted_password = result
            password = decrypt_password(encrypted_password)
            print(f"Сервис: {service_app}")
            print(f"Логин: {login}")
            print(f"Пароль: {password}")
        else:
            print(f"Сервис {service_app} не найден!")
    else:
        data = read_data()
        entry = next((e for e in data if e['service'] == service_app), None)
        if entry:
            login = entry['login']
            password = decrypt_password(entry['encrypted_password'])
            print(f"Сервис: {service_app}")
            print(f"Логин: {login}")
            print(f"Пароль: {password}")
        else:
            print(f"Сервис {service_app} не найден!")

    log_history('get')
    count_operations()


def delete_password(service_app):
    if PAS_DB:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("DELETE FROM passwords WHERE service = ?", (service_app,))
        if c.rowcount > 0:
            print(f"Запись для сервиса {service_app} удалена!")
        else:
            print(f"Сервис {service_app} не найден!")
        conn.commit()
        conn.close()
    else:
        data = read_data()
        new_data = [entry for entry in data if entry['service'] != service_app]
        if len(new_data) == len(data):
            print(f"Сервис {service_app} не найден!")
        else:
            write_data(new_data)
            print(f"Запись для сервиса {service_app} удалена!")

    log_history('del')
    count_operations()


def backup_database():
    if not os.path.exists(BACKUP_DIR):
        os.makedirs(BACKUP_DIR)
    ext = '.db' if PAS_DB else '.txt'
    backup_path = os.path.join(BACKUP_DIR, f"passwords_backup_{int(time.time())}{ext}")
    shutil.copy2(DB_PATH, backup_path)
    print(f"Резервная копия создана: {backup_path}")
    log_history('backup')
    count_operations()


def log_history(operation):
    current_time = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
    with open(os.path.join(DB_DIR, HISTORY_FILE), 'a', encoding='utf-8') as f:
        f.write(f"{current_time} {operation}\n")


# Основная программа
init_storage()  # инициализация БД или текстового файла

if len(sys.argv) < 2:
    print("Использование: python password_manager.py <команда> [аргументы]")
    print("Команды: add, list, get, del, backup")
else:
    command = sys.argv[1]

    if command == 'add':
        if len(sys.argv) >= 4:
            service = sys.argv[2]
            login = sys.argv[3]
            password = sys.argv[4] if len(sys.argv) > 4 else None
            add_password(service, login, password)
        else:
            print("Использование: python password_manager.py add <сервис> <логин> [пароль]")

    elif command == 'list':
        list_services()

    elif command == 'get':
        if len(sys.argv) == 3:
            get_password(sys.argv[2])
        else:
            print("Использование: python password_manager.py get <сервис>")

    elif command == 'del':
        if len(sys.argv) == 3:
            delete_password(sys.argv[2])
        else:
            print("Использование: python password_manager.py del <сервис>")

    elif command == 'backup':
        backup_database()

    else:
        print("Неизвестная команда!")
