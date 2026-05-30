import shlex
from bot.commands import check_latency, check_availability, render_graph, stats, check_trace


HELP_TEXT = """
Comandos disponibles:

  CheckLatency <module> <start-date> <end-date>
    Muestra la latencia promedio por día de un módulo.
    Ejemplo: CheckLatency poke_api 2026-05-20 2026-05-27

  CheckAvailability <module> -Last5Days|-Last7Days
    Muestra la disponibilidad diaria de un módulo.
    Ejemplo: CheckAvailability poke_stats -Last5Days

  RenderGraph -Availability|-Latency <module> -Last5Days|-Last7Days
    Renderiza una gráfica ASCII con tendencias.
    Ejemplo: RenderGraph -Latency poke_api -Last7Days

  Stats
    Muestra métricas generales: P95, RPM, error ratio, throughput,
    análisis de bottleneck, retry y escalamiento.

  CheckTrace <trace-id>
    Muestra el bloque completo de un request por su trace ID.
    Ejemplo: CheckTrace trace-78396e  (o solo: CheckTrace 78396e)

  help    - Muestra esta ayuda
  exit    - Salir del bot
"""


def parse_command(raw_input: str):
    try:
        tokens = shlex.split(raw_input)
    except ValueError:
        tokens = raw_input.strip().split()

    if not tokens:
        return

    command = tokens[0].lower()

    if command == "help":
        print(HELP_TEXT)

    elif command == "checklatency":
        if len(tokens) != 4:
            print("  Uso: CheckLatency <module> <start-date> <end-date>")
            return
        check_latency.execute(module=tokens[1], start_str=tokens[2], end_str=tokens[3])

    elif command == "checkavailability":
        if len(tokens) != 3:
            print("  Uso: CheckAvailability <module> -Last5Days|-Last7Days")
            return
        check_availability.execute(module=tokens[1], period=tokens[2])

    elif command == "rendergraph":
        if len(tokens) != 4:
            print("  Uso: RenderGraph -Availability|-Latency <module> -Last5Days|-Last7Days")
            return
        render_graph.execute(metric=tokens[1], module=tokens[2], period=tokens[3])

    elif command == "stats":
        stats.execute()

    elif command == "checktrace":
        if len(tokens) != 2:
            print("  Uso: CheckTrace <trace-id>")
            return
        check_trace.execute(trace_id=tokens[1])

    else:
        print(f"  Comando no reconocido: '{tokens[0]}'. Escribe 'help' para ver los comandos.")
