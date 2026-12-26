import csv
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

FILE = Path(__file__).with_name('expenses.csv')
FIELDS = ['Date', 'Category', 'Amount', 'Description']


def read_expenses():
    if not FILE.exists():
        return []
    with open(FILE, 'r', newline='', encoding='utf-8') as file:
        return list(csv.DictReader(file))


def add_expense():
    while True:
        value = input('Enter date (YYYY-MM-DD): ').strip()
        try:
            if date.fromisoformat(value).isoformat() == value:
                break
        except ValueError:
            pass
        print('Invalid date! Try again.')
    category = input('Enter category: ').strip().title()
    while not category:
        category = input('Enter a non-empty category: ').strip().title()
    while True:
        try:
            amount = Decimal(input('Enter amount (Rs.): ').strip())
            if amount.is_finite() and amount > 0:
                rounded = amount.quantize(Decimal('0.01'))
                if rounded == amount:
                    break
        except InvalidOperation:
            pass
        print('Enter a positive amount with at most 2 decimal places.')
    description = input('Enter description: ').strip()
    new_file = not FILE.exists() or FILE.stat().st_size == 0
    with open(FILE, 'a', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        if new_file:
            writer.writerow(FIELDS)
        writer.writerow([value, category, f'{amount:.2f}', description])
    print('Expense saved successfully!')


def view_expenses(category=None):
    rows = read_expenses()
    if category is not None:
        rows = [row for row in rows if row['Category'].casefold() == category.casefold()]
    if not rows:
        print('No expenses found.')
        return
    print(f"{'Date':12} {'Category':15} {'Amount':>10}  Description")
    for row in rows:
        print(f"{row['Date']:12} {row['Category']:15} {Decimal(row['Amount']):>10.2f}  {row['Description']}")
    print(f"Total: Rs. {sum(Decimal(row['Amount']) for row in rows):.2f}")


def summary():
    totals = {}
    for row in read_expenses():
        category = row['Category']
        totals[category] = totals.get(category, Decimal('0')) + Decimal(row['Amount'])
    if not totals:
        print('No expenses found.')
        return
    print('\nCategory Summary:')
    for category, total in sorted(totals.items()):
        print(f'{category}: Rs. {total:.2f}')
    print(f'Grand total: Rs. {sum(totals.values()):.2f}')


def main():
    while True:
        print('\n1. Add Expense\n2. View Expenses\n3. Filter by Category\n4. Category Summary\n5. Quit')
        choice = input('Enter your choice: ')
        try:
            if choice == '1':
                add_expense()
            elif choice == '2':
                view_expenses()
            elif choice == '3':
                view_expenses(input('Enter category: ').strip())
            elif choice == '4':
                summary()
            elif choice == '5':
                print('Goodbye!')
                break
            else:
                print('Invalid choice!')
                continue
        except (OSError, csv.Error, InvalidOperation, KeyError, TypeError, AttributeError) as error:
            print('Unable to process expenses:', error)
        input('\nPress Enter to continue...')


if __name__ == '__main__':
    main()
