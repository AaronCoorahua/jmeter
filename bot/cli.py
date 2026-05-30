import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from bot.parser import parse_command, HELP_TEXT


BANNER = """
╔══════════════════════════════════════════╗
║         BOT - MONITOR MACH               ║
║    Observability & Metrics CLI           ║
╚══════════════════════════════════════════╝
"""


def main():
    print(BANNER)
    print("Escribe 'help' para ver los comandos disponibles.\n")

    while True:
        try:
            user_input = input("bot> ").strip()
            if not user_input:
                continue
            if user_input.lower() == "exit":
                print("  Bye!")
                break
            parse_command(user_input)
        except KeyboardInterrupt:
            print("\n  Bye!")
            break
        except Exception as e:
            print(f"  Error: {e}")


if __name__ == "__main__":
    main()
