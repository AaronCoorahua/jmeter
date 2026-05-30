from datetime import date

CHART_HEIGHT = 12
COL_WIDTH = 14


def render_line_chart(title: str, data: list[tuple[date, float]], unit: str = "ms"):
    if not data:
        print("  No hay datos para graficar.")
        return

    values = [v for _, v in data]
    dates = [d for d, _ in data]

    max_val = max(values)
    min_val = min(values)
    val_range = max_val - min_val if max_val != min_val else max_val or 1

    y_label_w = max(len(f"{max_val:.0f}{unit}"), 6) + 1

    def val_to_row(v: float) -> int:
        if val_range == 0:
            return CHART_HEIGHT // 2
        return int((max_val - v) / val_range * (CHART_HEIGHT - 1))

    point_rows = [val_to_row(v) for v in values]

    print(f"\n{'='*65}")
    print(f"  {title}")
    print(f"{'='*65}\n")

    for r in range(CHART_HEIGHT):
        row_val = max_val - (r / (CHART_HEIGHT - 1)) * val_range
        y_label = f"{row_val:.0f}{unit}" if r % 3 == 0 else ""
        line = f"  {y_label:>{y_label_w}} │"

        for c, v in enumerate(values):
            if point_rows[c] == r:
                marker = f"● {v:.1f}{unit}"
                line += marker.ljust(COL_WIDTH)
            else:
                # draw connecting line if neighbors are above and below
                line += " " * COL_WIDTH

        print(line)

    # X axis
    axis = f"  {' ' * y_label_w} └" + "─" * (len(data) * COL_WIDTH)
    print(axis)

    # Date labels
    date_line = f"  {' ' * (y_label_w + 2)}"
    for d in dates:
        date_line += d.strftime("%d/%m").center(COL_WIDTH)
    print(date_line + "\n")

    # Summary
    if len(values) >= 2:
        diff = values[-1] - values[0]
        arrow = "↑" if diff > 0 else ("↓" if diff < 0 else "→")
        trend = f"SUBIENDO {arrow}" if diff > 0 else (f"BAJANDO {arrow}" if diff < 0 else f"ESTABLE {arrow}")
        print(f"  Tendencia : {trend}  ({diff:+.1f}{unit})")
    print(f"  Mínimo    : {min_val:.1f}{unit}")
    print(f"  Máximo    : {max_val:.1f}{unit}")
    if len(values) > 0:
        avg = sum(values) / len(values)
        print(f"  Promedio  : {avg:.1f}{unit}")
