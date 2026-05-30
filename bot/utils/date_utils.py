from datetime import datetime, timedelta, date


def get_period_dates(period: str) -> tuple[date, date]:
    today = datetime.now().date()
    period_lower = period.lstrip("-").lower()
    if period_lower == "last5days":
        return today - timedelta(days=4), today
    elif period_lower == "last7days":
        return today - timedelta(days=6), today
    elif period_lower == "last3days":
        return today - timedelta(days=2), today
    else:
        raise ValueError(f"Periodo no reconocido: {period}. Usa -Last5Days, -Last7Days o -Last3Days")


def parse_date(date_str: str) -> date:
    for fmt in ("%Y-%m-%d", "%d/%m", "%d/%m/%Y"):
        try:
            parsed = datetime.strptime(date_str, fmt)
            if fmt == "%d/%m":
                parsed = parsed.replace(year=datetime.now().year)
            return parsed.date()
        except ValueError:
            continue
    raise ValueError(f"Formato de fecha no reconocido: {date_str}. Usa YYYY-MM-DD o DD/MM")
