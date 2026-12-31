from datetime import date, datetime
import pandas as pd

DATE_FORMATS = ("%Y-%m-%d", "%Y-%m-%d %H:%M:%S", "%d-%m-%Y", "%d/%m/%Y")

def parse_date(value):
    """Kosong -> None. Format tidak dikenal -> ValueError."""
    if pd.isna(value) or str(value).strip() == "":
        return None
    if isinstance(value, (datetime, date)):
        return pd.Timestamp(value)
    for fmt in DATE_FORMATS:
        try:
            return pd.Timestamp(datetime.strptime(str(value).strip(), fmt))
        except ValueError:
            pass
    raise ValueError(f"Tanggal tidak dikenal: {value}")