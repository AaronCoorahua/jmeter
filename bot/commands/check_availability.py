from bot.log_reader import parse_log, filter_by_module, filter_by_date_range, get_completed_requests, group_by_day
from bot.utils.date_utils import get_period_dates


def execute(module: str, period: str):
    start_date, end_date = get_period_dates(period)

    entries = parse_log()
    entries = filter_by_module(entries, module)
    entries = filter_by_date_range(entries, start_date, end_date)
    entries = get_completed_requests(entries)

    if not entries:
        print(f"\nNo hay datos de disponibilidad para '{module}' en {period}")
        return

    by_day = group_by_day(entries)

    print(f"\n{'='*60}")
    print(f"  CheckAvailability — {module} ({period.lstrip('-')})")
    print(f"{'='*60}")
    print(f"  {'Fecha':<15} {'HTTP 200':<10} {'HTTP 500':<10} {'Availability'}")
    print(f"  {'-'*50}")

    for day in sorted(by_day.keys()):
        day_entries = by_day[day]
        ok = sum(1 for e in day_entries if e.status == 200)
        err = sum(1 for e in day_entries if e.status and e.status >= 500)
        total = ok + err
        avail = (ok / total * 100) if total > 0 else 0
        print(f"  {day}      {ok:<10} {err:<10} {avail:.1f}%")

    total_ok = sum(1 for e in entries if e.status == 200)
    total_err = sum(1 for e in entries if e.status and e.status >= 500)
    total_all = total_ok + total_err
    total_avail = (total_ok / total_all * 100) if total_all > 0 else 0
    print(f"  {'-'*50}")
    print(f"  {'TOTAL':<15} {total_ok:<10} {total_err:<10} {total_avail:.1f}%")
