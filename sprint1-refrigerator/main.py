"""Учёт продуктов и их сроков годности."""

import datetime
from decimal import Decimal


DATE_FORMAT = '%Y-%m-%d'


def add(items, title, amount, expiration_date=None):
    """Добавить партию продукта с необязательным сроком годности."""
    if expiration_date is not None:
        expiration_date = datetime.datetime.strptime(
            expiration_date, DATE_FORMAT
        ).date()

    if title not in items:
        items[title] = []

    items[title].append({
        'amount': amount,
        'expiration_date': expiration_date,
    })


def add_by_note(items, note):
    """Добавить партию из строки «название количество [дата]»."""
    parts = note.split()
    try:
        datetime.datetime.strptime(parts[-1], DATE_FORMAT)
    except ValueError:
        title = ' '.join(parts[:-1])
        amount = Decimal(parts[-1])
        expiration_date = None
    else:
        title = ' '.join(parts[:-2])
        amount = Decimal(parts[-2])
        expiration_date = parts[-1]

    add(items, title, amount, expiration_date)


def find(items, needle):
    """Найти продукты по части названия без учёта регистра."""
    needle = needle.lower()
    return [title for title in items if needle in title.lower()]


def get_amount(items, needle):
    """Вернуть суммарное количество найденных продуктов."""
    total = Decimal('0')
    for title in find(items, needle):
        for batch in items[title]:
            total += batch['amount']
    return total


def get_expired(items, in_advance_days=0):
    """Вернуть продукты со сроком годности по указанную дату включительно."""
    threshold = datetime.date.today() + datetime.timedelta(
        days=in_advance_days
    )
    expired = []

    for title, batches in items.items():
        total = Decimal('0')
        for batch in batches:
            expiration_date = batch['expiration_date']
            if expiration_date is not None and expiration_date <= threshold:
                total += batch['amount']

        if total > 0:
            expired.append((title, total))

    return expired
