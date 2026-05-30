from bot.log_reader import parse_log, filter_by_module, filter_by_date_range, get_completed_requests, group_by_day
from bot.utils.date_utils import get_period_dates
from bot.utils.ascii_graph import render_line_chart


def execute(metric: str, module: str, period: str):
    start_date, end_date = get_period_dates(period)
    metric_clean = metric.lstrip("-").lower()

    entries = parse_log()
    entries = filter_by_module(entries, module)
    entries = filter_by_date_range(entries, start_date, end_date)
    entries = get_completed_requests(entries)

    if not entries:
        print(f"\nNo hay datos para '{module}' en {period}")
        return

    by_day = group_by_day(entries)
    daily_data = []

    for day in sorted(by_day.keys()):
        day_entries = by_day[day]

        if metric_clean == "latency":
            latencies = [e.latency_ms for e in day_entries if e.latency_ms is not None]
            if latencies:
                daily_data.append((day, sum(latencies) / len(latencies)))

        elif metric_clean == "availability":
            ok = sum(1 for e in day_entries if e.status == 200)
            err = sum(1 for e in day_entries if e.status and e.status >= 500)
            total = ok + err
            if total > 0:
                daily_data.append((day, ok / total * 100))

    if not daily_data:
        print(f"\nNo hay datos suficientes para graficar.")
        return

    unit = "ms" if metric_clean == "latency" else "%"
    title = f"{metric_clean.capitalize()} — {module} ({period.lstrip('-')})"
    render_line_chart(title, daily_data, unit=unit)
