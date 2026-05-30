# LabJmeter

Guía rápida para levantar el proyecto y probar el bot.

## 1. Crear el entorno virtual

```bash
python -m venv venv
```

## 2. Activar el entorno

**Windows (PowerShell):**
```powershell
.\venv\Scripts\Activate.ps1
```

**Linux / macOS:**
```bash
source venv/bin/activate
```

## 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

## 4. Descargar datos

```bash
python download_data.py
```

## 5. Ejecutar todo

```bash
python run_all.py
```

## 6. Probar el bot

Abre **otra terminal** (con el `venv` activado) y lanza el bot:

```bash
python bot/cli.py
```

> Consulta todos los comandos del bot (CheckLatency, CheckAvailability, RenderGraph, Stats, CheckTrace) en [Bot.md](Bot.md).

## 7. Generar carga con JMeter (Opcional)

**Nota:** Los logs de pruebas de carga ya están incluidos en el repositorio (`logs/monitor.log`). Por lo tanto, no es necesario ejecutar JMeter para utilizar el bot y sus comandos de análisis. La siguiente sección se proporciona como referencia para ejecutar pruebas de carga adicionales.

---

La prueba de carga se corre con **Apache JMeter** (herramienta aparte, no se instala
con `pip`). El plan está en [load_tests/test_plan.jmx](load_tests/test_plan.jmx):
100 usuarios, ramp 30s, 100 loops, leyendo nombres de
[load_tests/pokemon_names.csv](load_tests/pokemon_names.csv) y haciendo
`POST /poke/search` contra el SearchAPI (`http://localhost:8000`).

Con los servicios corriendo (paso 5), desde la raíz del proyecto:

**Modo consola (recomendado):**
```bash
jmeter -n -t load_tests/test_plan.jmx -l load_tests/results/results.jtl
```

**Modo gráfico:**
```bash
jmeter -t load_tests/test_plan.jmx
```

Cada request que atienden los servicios queda registrado en **`logs/monitor.log`**,
que es la fuente de datos que luego lee el bot (paso 6) para calcular latencia,
disponibilidad y métricas.
