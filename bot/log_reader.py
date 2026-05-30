import re
import os
from datetime import datetime, date
from dataclasses import dataclass, field
from typing import Optional
from collections import defaultdict

LOGS_DIR = os.path.join(os.path.dirname(__file__), "..", "logs")
LOG_FILE = os.path.join(LOGS_DIR, "monitor.log")

LOG_PATTERN = re.compile(
    r"\[(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\.\d{3})\]"
    r"\[(trace-[a-f0-9]+)\]"
    r"\[([^\]]+)\]"
    r"\[([^\]]+)\]"
    r"\[([^\]]+)\]"
    r"\s+(.*)"
)

END_PATTERN = re.compile(r"END status=(\d+) latency_ms=([\d.]+)")
ERROR_PATTERN = re.compile(r"ERROR status=(\d+) latency_ms=([\d.]+)")


@dataclass
class LogEntry:
    timestamp: datetime
    trace_id: str
    module: str
    api: str
    function: str
    message: str
    status: Optional[int] = None
    latency_ms: Optional[float] = None
    is_error: bool = False


def parse_log() -> list[LogEntry]:
    if not os.path.exists(LOG_FILE):
        return []

    entries = []
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        for line in f:
            match = LOG_PATTERN.match(line.strip())
            if not match:
                continue

            ts_str, trace_id, module, api, func, msg = match.groups()
            ts = datetime.strptime(ts_str, "%Y-%m-%d %H:%M:%S.%f")

            entry = LogEntry(
                timestamp=ts,
                trace_id=trace_id,
                module=module,
                api=api,
                function=func,
                message=msg,
            )

            end_match = END_PATTERN.search(msg)
            err_match = ERROR_PATTERN.search(msg)

            if end_match:
                entry.status = int(end_match.group(1))
                entry.latency_ms = float(end_match.group(2))
            elif err_match:
                entry.status = int(err_match.group(1))
                entry.latency_ms = float(err_match.group(2))
                entry.is_error = True

            entries.append(entry)

    return entries


def filter_by_module(entries: list[LogEntry], module: str) -> list[LogEntry]:
    module_lower = module.lower().strip()
    return [e for e in entries if e.module.lower() == module_lower]


def filter_by_date_range(entries: list[LogEntry], start: date, end: date) -> list[LogEntry]:
    return [e for e in entries if start <= e.timestamp.date() <= end]


def get_completed_requests(entries: list[LogEntry]) -> list[LogEntry]:
    return [e for e in entries if e.status is not None]


def group_by_trace(entries: list[LogEntry]) -> dict[str, list[LogEntry]]:
    groups: dict[str, list[LogEntry]] = defaultdict(list)
    for e in entries:
        groups[e.trace_id].append(e)
    return dict(groups)


def group_by_day(entries: list[LogEntry]) -> dict[date, list[LogEntry]]:
    groups: dict[date, list[LogEntry]] = defaultdict(list)
    for e in entries:
        groups[e.timestamp.date()].append(e)
    return dict(groups)
