from bot.log_reader import parse_log, get_completed_requests
from collections import defaultdict, Counter


def execute():
    all_entries = parse_log()
    completed = get_completed_requests(all_entries)

    if not completed:
        print("\nNo hay datos en los logs para analizar.")
        return

    errors = [e for e in completed if e.status and e.status >= 500]
    latencies = sorted([e.latency_ms for e in completed if e.latency_ms is not None])

    # P95 Latency
    p95 = latencies[int(len(latencies) * 0.95)] if latencies else 0

    # Time span
    timestamps = [e.timestamp for e in completed]
    time_span_seconds = (max(timestamps) - min(timestamps)).total_seconds()

    # Requests/min
    rpm = (len(completed) / (time_span_seconds / 60)) if time_span_seconds > 0 else len(completed)

    # Error ratio
    error_ratio = (len(errors) / len(completed) * 100) if completed else 0

    # Throughput (req/s)
    throughput = (len(completed) / time_span_seconds) if time_span_seconds > 0 else len(completed)

    # Top failing endpoint
    fail_counter = Counter(e.api for e in errors)
    top_fail = fail_counter.most_common(1)

    print(f"\n{'='*60}")
    print(f"  STATS GENERALES")
    print(f"{'='*60}")
    print(f"  Total requests:     {len(completed)}")
    print(f"  P95 Latency:        {p95:.2f} ms")
    print(f"  Requests/min:       {rpm:.2f}")
    print(f"  Error Ratio:        {error_ratio:.2f}%")
    print(f"  Throughput:         {throughput:.2f} req/s")
    print(f"  Top Failing:        {top_fail[0][0] + ' (' + str(top_fail[0][1]) + ' errors)' if top_fail else 'N/A'}")

    # Per-module breakdown
    by_module: dict[str, list[float]] = defaultdict(list)
    module_errors: dict[str, int] = defaultdict(int)
    for e in completed:
        if e.latency_ms is not None:
            by_module[e.module].append(e.latency_ms)
        if e.status and e.status >= 500:
            module_errors[e.module] += 1

    print(f"\n  {'─'*50}")
    print(f"  POR MÓDULO:")
    print(f"  {'Módulo':<20} {'Avg Latency':<18} {'Requests':<12} {'Errors'}")
    print(f"  {'─'*50}")
    for mod in sorted(by_module.keys()):
        vals = by_module[mod]
        avg = sum(vals) / len(vals)
        errs = module_errors.get(mod, 0)
        print(f"  {mod:<20} {avg:>8.2f} ms       {len(vals):<12} {errs}")

    # Analysis
    print(f"\n{'='*60}")
    print(f"  ANÁLISIS")
    print(f"{'='*60}")

    # Bottleneck
    if by_module:
        slowest_mod = max(by_module.items(), key=lambda x: sum(x[1]) / len(x[1]))
        slowest_avg = sum(slowest_mod[1]) / len(slowest_mod[1])
        print(f"  BOTTLENECK: {slowest_mod[0]} (avg {slowest_avg:.2f} ms)")

    # Retry recommendation
    if error_ratio > 5:
        print(f"  RETRY: Error ratio alto ({error_ratio:.1f}%). Implementar retry con exponential backoff.")
    elif error_ratio > 1:
        print(f"  RETRY: Error ratio moderado ({error_ratio:.1f}%). Considerar retry selectivo.")
    else:
        print(f"  RETRY: Error ratio bajo ({error_ratio:.1f}%). No se requiere retry.")

    # Scaling recommendation
    if p95 > 1000:
        print(f"  ESCALAMIENTO: P95 ({p95:.0f} ms) excede 1s. Considerar escalamiento horizontal.")
    elif p95 > 500:
        print(f"  ESCALAMIENTO: P95 ({p95:.0f} ms) moderado. Monitorear bajo carga sostenida.")
    else:
        print(f"  ESCALAMIENTO: P95 ({p95:.0f} ms) aceptable. No requiere escalamiento inmediato.")

    if rpm > 500:
        print(f"  CARGA: {rpm:.0f} req/min. Considerar load balancing.")
