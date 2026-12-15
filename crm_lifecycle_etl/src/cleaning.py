
import re
import pandas as pd
from datetime import datetime

def clean_email(email):
    if pd.isna(email):
        return None

    email = str(email).strip().lower()

    if not email:
        return None

    pattern = r"^[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}$"

    if re.match(pattern, email):
        return email

    return None


def test_missing_nan_email():
    import numpy as np
    assert clean_email(np.nan) is None

def test_empty_email():
    assert clean_email("   ") is None

    return None

def clean_phone(phone):
    if pd.isna(phone):
        return None

    phone = str(phone).strip()

    if not phone:
        return None

    # Keep only digits
    digits = re.sub(r"\D", "", phone)

    # Accept phone numbers containing 10 to 15 digits
    if 10 <= len(digits) <= 15:
        return digits

    return None

def clean_date(date_value):
    if pd.isna(date_value):
        return None

    date_value = str(date_value).strip()

    if not date_value:
        return None

    formats = [
        "%Y-%m-%d",   # 2026-11-16
        "%d/%m/%Y",   # 16/11/2026
        "%d-%b-%Y",   # 16-Nov-2026
    ]

    for fmt in formats:
        try:
            parsed_date = datetime.strptime(date_value, fmt)
            return parsed_date.strftime("%Y-%m-%d")
        except ValueError:
            continue

    return None

def clean_amount(amount):
    if pd.isna(amount):
        return None

    amount = str(amount).strip()

    if not amount:
        return None

    # Remove currency symbols and commas
    amount = re.sub(r"[$₹€£,]", "", amount)

    try:
        value = float(amount)

        if value < 0:
            return None

        return value

    except ValueError:
        return None