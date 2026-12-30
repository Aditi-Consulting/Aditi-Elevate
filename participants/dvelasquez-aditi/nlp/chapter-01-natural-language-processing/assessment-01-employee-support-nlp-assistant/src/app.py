"""Command line interface.

    python src/app.py "VPN keeps dropping on my laptop"
    python src/app.py            # interactive; type 'quit' to exit
"""
import json
import sys

from assistant import Assistant


def main(argv):
    assistant = Assistant()
    if argv:
        print(json.dumps(assistant.handle(" ".join(argv)), indent=2))
        return
    print("Employee IT support assistant. Type 'quit' to exit.")
    while True:
        try:
            query = input("> ")
        except (EOFError, KeyboardInterrupt):
            break
        if query.strip().lower() in {"quit", "exit"}:
            break
        print(json.dumps(assistant.handle(query), indent=2))


if __name__ == "__main__":
    main(sys.argv[1:])
