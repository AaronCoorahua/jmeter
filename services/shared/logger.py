import logging
import time
import os
import threading
from uuid import uuid4
from contextlib import contextmanager
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

LOGS_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "logs")
LOG_FILE = os.path.join(LOGS_DIR, "monitor.log")

_lock = threading.Lock()
_logger_initialized = False


def get_logger() -> logging.Logger:
    global _logger_initialized
    logger = logging.getLogger("monitor")

    if not _logger_initialized:
        with _lock:
            if not _logger_initialized:
                logger.setLevel(logging.DEBUG)
                os.makedirs(LOGS_DIR, exist_ok=True)

                file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
                file_handler.setLevel(logging.DEBUG)
                file_handler.setFormatter(logging.Formatter("%(message)s"))
                logger.addHandler(file_handler)

                console_handler = logging.StreamHandler()
                console_handler.setLevel(logging.INFO)
                console_handler.setFormatter(logging.Formatter("%(message)s"))
                logger.addHandler(console_handler)

                _logger_initialized = True

    return logger


def _format_timestamp() -> str:
    now = time.time()
    ms = int((now % 1) * 1000)
    return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(now)) + f".{ms:03d}"


def log_start(trace_id: str, module: str, api: str, function: str):
    msg = f"[{_format_timestamp()}][{trace_id}][{module}][{api}][{function}] START"
    get_logger().info(msg)


def log_end(trace_id: str, module: str, api: str, function: str, status: int, latency_ms: float):
    msg = f"[{_format_timestamp()}][{trace_id}][{module}][{api}][{function}] END status={status} latency_ms={latency_ms:.2f}"
    get_logger().info(msg)


def log_error(trace_id: str, module: str, api: str, function: str, status: int, latency_ms: float, error: str):
    msg = f"[{_format_timestamp()}][{trace_id}][{module}][{api}][{function}] ERROR status={status} latency_ms={latency_ms:.2f} error=\"{error}\""
    get_logger().error(msg)


@contextmanager
def log_operation(trace_id: str, module: str, api: str, function: str):
    log_start(trace_id, module, api, function)
    start = time.perf_counter()
    try:
        yield
    except Exception as e:
        elapsed = (time.perf_counter() - start) * 1000
        log_error(trace_id, module, api, function, 500, elapsed, str(e))
        raise
    else:
        elapsed = (time.perf_counter() - start) * 1000
        log_end(trace_id, module, api, function, 200, elapsed)


def generate_trace_id() -> str:
    return f"trace-{uuid4().hex[:6]}"


class TracingMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, module_name: str):
        super().__init__(app)
        self.module_name = module_name

    async def dispatch(self, request: Request, call_next):
        trace_id = request.headers.get("X-Trace-ID") or generate_trace_id()
        request.state.trace_id = trace_id

        api = f"{request.method} {request.url.path}"
        log_start(trace_id, self.module_name, api, "middleware")
        start = time.perf_counter()

        try:
            response = await call_next(request)
            elapsed = (time.perf_counter() - start) * 1000
            log_end(trace_id, self.module_name, api, "middleware", response.status_code, elapsed)
            response.headers["X-Trace-ID"] = trace_id
            return response
        except Exception as e:
            elapsed = (time.perf_counter() - start) * 1000
            log_error(trace_id, self.module_name, api, "middleware", 500, elapsed, str(e))
            raise
