from bot.log_reader import parse_log, filter_by_module, filter_by_date_range, get_completed_requests, group_by_day
from bot.utils.date_utils import parse_date
from collections import defaultdict


def execute(module: str, start_str: str, end_str: str):
    start_date = parse_date(start_str)
    end_date = parse_date(end_str)

    entries = parse_log()
    entries = filter_by_module(entries, module)
    entries = filter_by_date_range(entries, start_date, end_date)
    entries = get_completed_requests(entries)

    if not entries:
        print(f"\nNo hay datos de latencia para '{module}' entre {start_date} y {end_date}")
        return

    by_day = group_by_day(entries)

    print(f"\n{'='*60}")
    print(f"  CheckLatency — {module} ({start_date} a {end_date})")
    print(f"{'='*60}")
    print(f"  {'Fecha':<15} {'Latencia Prom (ms)':<22} {'Requests'}")
    print(f"  {'-'*50}")

    for day in sorted(by_day.keys()):
        day_entries = by_day[day]
        latencies = [e.latency_ms for e in day_entries if e.latency_ms is not None]
        if not latencies:
            continue
        avg = sum(latencies) / len(latencies)
        print(f"  {day}      {avg:>10.2f} ms          {len(latencies)}")

    all_latencies = [e.latency_ms for e in entries if e.latency_ms is not None]
    total_avg = sum(all_latencies) / len(all_latencies)
    print(f"  {'-'*50}")
    print(f"  {'PROMEDIO':<15} {total_avg:>10.2f} ms          {len(all_latencies)}")
