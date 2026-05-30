from bot.log_reader import parse_log, group_by_trace


def execute(trace_id: str):
    all_entries = parse_log()
    by_trace = group_by_trace(all_entries)

    if not trace_id.startswith("trace-"):
        trace_id = f"trace-{trace_id}"

    entries = by_trace.get(trace_id)
    if not entries:
        available = list(by_trace.keys())[-5:]
        print(f"\n  Trace '{trace_id}' no encontrado.")
        print(f"  Últimos trace IDs disponibles: {', '.join(available)}")
        return

    entries_sorted = sorted(entries, key=lambda e: e.timestamp)

    print(f"\n{'='*65}")
    print(f"  CheckTrace — {trace_id}")
    print(f"{'='*65}")
    print(f"  {'Timestamp':<27} {'Módulo':<14} {'Función':<14} {'Msg'}")
    print(f"  {'-'*60}")

    for e in entries_sorted:
        ts = e.timestamp.strftime("%H:%M:%S.%f")[:-3]
        if "END" in e.message:
            status = f"END {e.status} {e.latency_ms:.1f}ms"
        elif "ERROR" in e.message:
            status = f"ERROR {e.status} {e.latency_ms:.1f}ms"
        else:
            status = "START"
        print(f"  {ts:<27} {e.module:<14} {e.function:<14} {status}")

    completed = [e for e in entries_sorted if e.latency_ms and "middleware" not in e.function and e.module == "search_api" and "END" in e.message]
    if completed:
        total_ms = max(e.latency_ms for e in entries_sorted if e.latency_ms)
        print(f"\n  Latencia total del request: {total_ms:.2f} ms")
