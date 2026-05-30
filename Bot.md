# Bot - MonitorMach

CLI de observabilidad que parsea logs distribuidos para generar métricas de latencia y disponibilidad.

---

## Setup

```powershell
# 1. Activar entorno virtual
.\venv\Scripts\activate

# 2. Descargar datos (solo la primera vez)
python download_data.py

# 3. Levantar los 4 microservicios (terminal 1)
python run_all.py

# 4. Lanzar el bot (terminal 2)
python bot/cli.py
```

Servicios disponibles una vez corriendo:
| Servicio | Puerto |
|---|---|
| Search API (gateway) | http://localhost:8000 |
| POKE API | http://localhost:8001 |
| POKE Stats | http://localhost:8002 |
| POKE Images | http://localhost:8003 |

---

## Hacer un request de prueba

```powershell
Invoke-WebRequest -Uri "http://localhost:8000/poke/search" `
  -Method POST -ContentType "application/json" `
  -Body '{"Pokemon_Name": "pikachu"}' | Select-Object -ExpandProperty Content
```

---

## Comandos del Bot

Una vez dentro del bot (`bot>`) escribe cualquiera de estos comandos:

### `CheckLatency`
Muestra la latencia promedio por día de un módulo en un rango de fechas.
```
CheckLatency <module> <start-date> <end-date>
```
```
bot> CheckLatency poke_api 2026-05-27 2026-05-27
```

---

### `CheckAvailability`
Muestra la disponibilidad diaria. `Availability = HTTP200 / (HTTP200 + HTTP500)`
```
CheckAvailability <module> -Last5Days|-Last7Days
```
```
bot> CheckAvailability poke_stats -Last5Days
```

---

### `RenderGraph`
Renderiza una gráfica ASCII de latencia o disponibilidad.
```
RenderGraph -Latency|-Availability <module> -Last5Days|-Last7Days
```
```
bot> RenderGraph -Latency poke_api -Last5Days
bot> RenderGraph -Availability poke_stats -Last7Days
```

---

### `Stats`
Métricas generales de todos los módulos + análisis automático.
```
bot> Stats
```
Incluye: P95 latency, requests/min, error ratio, throughput, top failing endpoint.
Análisis: bottleneck, recomendación de retry y escalamiento.

---

### `CheckTrace`
Muestra el bloque completo de un request específico por su trace ID.
```
CheckTrace <trace-id>
```
```
bot> CheckTrace 78396e
```

---

## Módulos disponibles
| Nombre | Descripción |
|---|---|
| `search_api` | Gateway orquestador |
| `poke_api` | Proxy a pokeapi.co |
| `poke_stats` | Stats desde SQLite |
| `poke_images` | Servidor de imágenes |

---

## Logs

Todos los servicios escriben a un único archivo centralizado con `trace_id`:
```
logs/monitor.log
```
Formato:
```
[2026-05-27 21:18:17.232][trace-78396e][poke_stats][GET /stats/pikachu][get_stats] END status=200 latency_ms=2.18
```
