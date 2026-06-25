from config import *


def count_operations():
    operation_counts = {}  # словарь для подсчёта операций
    total_lines = 0        # общее количество строк

    # Читаем файл HISTORY_FILE
    with open(DB_DIR + HISTORY_FILE, 'r', encoding='utf-8') as file:
        for line in file:
            line = line.strip()  # Убираем пробелы/переносы строк
            if not line:
                continue  # Пропускаем пустые строки

            # Разбиваем строку и извлекаем операцию
            parts = line.split()
            operation = parts[-1]  # Последнее слово — операция

            # Обновляем счётчик
            operation_counts[operation] = operation_counts.get(operation, 0) + 1
            total_lines += 1  # Учитываем строку

    # Записываем результат в COUNTER_FILE
    with open(DB_DIR + COUNTER_FILE, 'w', encoding='utf-8') as output_file:
        # Сортируем операции по алфавиту для упорядоченного вывода
        for op in sorted(operation_counts.keys()):
            output_file.write(f"{op}: {operation_counts[op]}\n")
        output_file.write(f"Всего операций: {total_lines}\n")
