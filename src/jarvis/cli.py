"""Command-line chat loop for Jarvis."""

import argparse

from .client import OllamaClient

SYSTEM_PROMPT = {
    "role": "system",
    "content": "You are Jarvis, a helpful, concise personal assistant.",
}


def main() -> None:
    parser = argparse.ArgumentParser(prog="jarvis")
    parser.add_argument("--model", default="llama3.2")
    parser.add_argument("--host", default="http://localhost:11434")
    args = parser.parse_args()

    client = OllamaClient(model=args.model, host=args.host)
    history = [SYSTEM_PROMPT]
    print("Jarvis ready. /reset clears the chat, /exit quits.")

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


if __name__ == "__main__":
    main()
