
from crm_lifecycle_etl.src.cleaning import clean_email
from crm_lifecycle_etl.src.cleaning import clean_phone
from crm_lifecycle_etl.src.cleaning import clean_date
from crm_lifecycle_etl.src.cleaning import clean_amount

def test_valid_email():
    assert clean_email("Emma@Gmail.com") == "emma@gmail.com"

def test_email_with_spaces():
    assert clean_email("  john@gmail.com  ") == "john@gmail.com"

def test_invalid_email():
    assert clean_email("john.gmail.com") is None

def test_missing_email():
    assert clean_email(None) is None

def test_missing_nan_email():
    import numpy as np
    assert clean_email(np.nan) is None

def test_empty_email():
    assert clean_email("   ") is None

def test_valid_phone():
    assert clean_phone("(885) 555-6147") == "8855556147"

def test_phone_with_country_code():
    assert clean_phone("+91 9877834855") == "919877834855"

def test_invalid_phone():
    assert clean_phone("12345") is None

def test_missing_phone():
    assert clean_phone(None) is None

def test_date_yyyy_mm_dd():
    assert clean_date("2026-11-16") == "2026-11-16"

def test_date_dd_mm_yyyy():
    assert clean_date("16/11/2026") == "2026-11-16"

def test_date_dd_mon_yyyy():
    assert clean_date("16-Nov-2026") == "2026-11-16"

def test_invalid_date():
    assert clean_date("2026-35-80") is None

def test_missing_date():
    assert clean_date(None) is None

def test_amount_with_dollar():
    assert clean_amount("$5,000") == 5000.0

def test_amount_with_rupee():
    assert clean_amount("₹10,500") == 10500.0

def test_invalid_amount():
    assert clean_amount("Invalid") is None

def test_negative_amount():
    assert clean_amount("-500") is None