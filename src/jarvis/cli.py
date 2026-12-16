"""Command-line chat loop for Jarvis."""

import argparse

from .client import OllamaClient
from .memory import Memory

SYSTEM_PROMPT = {
    "role": "system",
    "content": "You are Jarvis, a helpful, concise personal assistant.",
}


def main() -> None:
    parser = argparse.ArgumentParser(prog="jarvis")
    parser.add_argument("--model", default="llama3.2")
    parser.add_argument("--host", default="http://localhost:11434")
    parser.add_argument(
        "--no-memory",
        action="store_true",
        help="do not load or save conversation history",
    )
    args = parser.parse_args()

    client = OllamaClient(model=args.model, host=args.host)
    memory = None if args.no_memory else Memory()
    history = [SYSTEM_PROMPT]
    if memory:
        restored = memory.load()
        history.extend(restored)
        if restored:
            print(f"Restored {len(restored)} earlier messages.")
    print("Jarvis ready. /reset clears the chat and memory, /exit quits.")

    warned = False
    while True:
        try:
            text = input("you> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not text:
            continue
        if text == "/exit":
            break
        if text == "/reset":
            history = [SYSTEM_PROMPT]
            if memory:
                memory.clear()
            print("Conversation cleared.")
            continue

        history.append({"role": "user", "content": text})
        try:
            reply = client.chat(history)
        except Exception as exc:
            history.pop()
            print(f"[error] Could not reach the model: {exc}")
            continue
        history.append({"role": "assistant", "content": reply})
        print(f"jarvis> {reply}")

        if memory and not memory.save(history) and not warned:
            print(f"[warning] Could not save history to {memory.path}")
            warned = True


if __name__ == "__main__":
    main()
