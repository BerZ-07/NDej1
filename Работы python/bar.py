import time
from progress.bar import Bar
bar = Bar("progressBar", max = 5)
for i in range(5):
    bar.next()
    time.sleep(1)

bar.finish()




RATES = {"USD": 90.0, "EUR": 100.0, "RUB": 1.0}
VALID_TYPES = {"доход", "расход"}


class Transaction:
    """Класс для представления транзакции"""
    
    def __init__(self, type_, amount, currency, description, line_number):
        self.type = type_.lower()
        self.amount = amount
        self.currency = currency.upper()
        self.description = description
        self.line_number = line_number
        self.amount_rub = self._convert_to_rub()
    
    def _convert_to_rub(self):
        """Конвертирует сумму в рубли"""
        return self.amount * RATES[self.currency]
    
    def __str__(self):
        return f"{self.type}: {self.amount} {self.currency} ({self.description})"


def parse_line(line, line_number):
    """
    Парсит строку с транзакцией и возвращает объект Transaction
    """
    parts = line.strip().split(";")
    
    if len(parts) != 4:
        raise ValueError(f"Строка {line_number} — неверный формат (ожидалось 4 поля, получено {len(parts)})")
    
    type_, amount_str, currency, description = [part.strip() for part in parts]
    
    # Валидация типа операции
    if not type_:
        raise ValueError(f"Строка {line_number} — пустой тип операции")
    if type_.lower() not in VALID_TYPES:
        raise ValueError(f"Строка {line_number} — неверный тип операции: {type_}")
    
    # Валидация и преобразование суммы
    if not amount_str:
        raise ValueError(f"Строка {line_number} — пустая сумма")
    
    try:
        amount = float(amount_str.replace(",", "."))
    except ValueError:
        raise ValueError(f"Строка {line_number} — ошибка преобразования суммы: {amount_str}")
    
    if amount <= 0:
        raise ValueError(f"Строка {line_number} — отрицательная или нулевая сумма: {amount}")
    
    # Валидация валюты
    if not currency:
        raise ValueError(f"Строка {line_number} — пустая валюта")
    
    currency = currency.upper()
    if currency not in RATES:
        raise ValueError(f"Строка {line_number} — неподдерживаемая валюта: {currency}")
    
    # Валидация описания
    if not description:
        raise ValueError(f"Строка {line_number} — пустое описание")
    
    return Transaction(type_, amount, currency, description, line_number)


def calculate_totals(transactions):
    """Вычисляет итоговые суммы доходов и расходов"""
    total_income = sum(tx.amount_rub for tx in transactions if tx.type == "доход")
    total_expense = sum(tx.amount_rub for tx in transactions if tx.type == "расход")
    balance = total_income - total_expense
    
    return total_income, total_expense, balance


def find_largest_transaction(transactions):
    """Находит самую крупную транзакцию"""
    if not transactions:
        return None
    return max(transactions, key=lambda tx: tx.amount_rub)


def analyze_categories(transactions):
    """Анализирует транзакции по категориям (описаниям)"""
    categories = {}
    
    for transaction in transactions:
        category = transaction.description.lower()
        
        if category not in categories:
            categories[category] = {"доход": 0.0, "расход": 0.0, "count": 0}
        
        categories[category][transaction.type] += transaction.amount_rub
        categories[category]["count"] += 1
    
    return categories


def generate_report(transactions, errors):
    """Генерирует итоговый отчет"""
    report_lines = []
    
    # Основная статистика
    total_income, total_expense, balance = calculate_totals(transactions)
    largest_transaction = find_largest_transaction(transactions)
    categories = analyze_categories(transactions)
    
    report_lines.append(f"Транзакций обработано: {len(transactions)}")
    report_lines.append(f"Ошибок при разборе: {len(errors)}")
    report_lines.append(f"Итого доход (RUB) = {total_income:.2f}")
    report_lines.append(f"Итого расход (RUB) = {total_expense:.2f}")
    report_lines.append(f"Баланс (RUB) = {balance:.2f}")
    
    # Самая крупная транзакция
    if largest_transaction:
        report_lines.append(
            f"Самая крупная транзакция: строка {largest_transaction.line_number}, "
            f"{largest_transaction.type}, {largest_transaction.amount} {largest_transaction.currency} = "
            f"{largest_transaction.amount_rub:.2f} RUB, описание: {largest_transaction.description}"
        )
    
    # Статистика по категориям
    report_lines.append("Статистика по категориям:")
    for category, values in sorted(categories.items()):
        report_lines.append(
            f"  {category} — операций {values['count']}, "
            f"доход {values.get('доход', 0):.2f}, "
            f"расход {values.get('расход', 0):.2f} (RUB)"
        )
    
    # Детали ошибок
    if errors:
        report_lines.append("Ошибки (подробно):")
        for error in errors:
            report_lines.append("  " + error)
    
    return "\n".join(report_lines)


def process_file(file_path):
    """
    Основная функция обработки файла с транзакциями
    """
    transactions = []
    errors = []
    
    try:
        with open(file_path, encoding="utf-8") as file:
            for line_number, line in enumerate(file, 1):
                if not line.strip(): # Пропускаем пустые строки
                    continue
                
                try:
                    transaction = parse_line(line, line_number)
                    transactions.append(transaction)
                except ValueError as e:
                    errors.append(str(e))
    
    except FileNotFoundError:
        return {"error": f"Файл не найден: {file_path}"}
    except Exception as e:
        return {"error": f"Ошибка при открытии файла: {e}"}
    
    # Проверка на пустой результат
    if not transactions and not errors:
        return {"error": "Файл пуст или нет корректных строк"}
    
    report = generate_report(transactions, errors)
    return {"report": report}


def main():
    """Основная функция программы"""
    file_path = "transactions.txt"
    result = process_file(file_path)
    
    if "error" in result:
        print("ERROR:", result["error"])
    else:
        print(result["report"])


if __name__ == '__main__':
    main()