import subprocess
import sys
import time
import os

SERVICES = [
    ("POKE Stats",   "services.poke_stats.main:app",   8002),
    ("POKE Images",  "services.poke_images.main:app",  8003),
    ("POKE API",     "services.poke_api.main:app",     8001),
    ("Search API",   "services.search_api.main:app",   8000),
]


def main():
    cwd = os.path.dirname(os.path.abspath(__file__))
    processes = []

    for name, module, port in SERVICES:
        print(f"Starting {name} on port {port}...")
        proc = subprocess.Popen(
            [
                sys.executable, "-m", "uvicorn",
                module,
                "--host", "0.0.0.0",
                "--port", str(port),
            ],
            cwd=cwd,
        )
        processes.append((name, proc))
        time.sleep(1)

    print(f"\nAll {len(SERVICES)} services running!")
    print("  Search API:   http://localhost:8000")
    print("  POKE API:     http://localhost:8001")
    print("  POKE Stats:   http://localhost:8002")
    print("  POKE Images:  http://localhost:8003")
    print("\nPress Ctrl+C to stop all services.\n")

    try:
        for _, proc in processes:
            proc.wait()
    except KeyboardInterrupt:
        print("\nStopping all services...")
        for name, proc in processes:
            proc.terminate()
            print(f"  {name} stopped.")


if __name__ == "__main__":
    main()
