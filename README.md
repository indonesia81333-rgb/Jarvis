# Jarvis

A small, local-first personal AI assistant. It talks to a model running on your own machine through [Ollama](https://ollama.com/), so your conversations stay on your device.

Inspired by [OpenJarvis](https://github.com/open-jarvis/OpenJarvis) (Stanford SAIL, Apache 2.0).

## Quick start

```bash
ollama pull llama3.2
pip install -e .
jarvis
```

Type `/exit` to quit and `/reset` to clear the conversation and saved memory.

## Memory

Jarvis remembers your recent conversation between sessions. The last 40 messages are saved to `~/.jarvis/history.json` (set `JARVIS_HOME` to use a different folder). Everything stays on your machine.

- `/reset` clears the chat and deletes the saved history.
- `jarvis --no-memory` starts a session that neither loads nor saves history.

## Android app (APK)

`src/main.py` is a small Kivy app that reuses the same client and memory code. A phone cannot run Ollama, so the app connects to a computer on your network that does.

**Get the APK (automatic)**

GitHub builds the APK by itself whenever you push changes to `src/`, `buildozer.spec`, or the workflow file on `main`. You can also start a build manually from the **Actions** tab (**Build Android APK** → **Run workflow**).

When a build succeeds, the APK is published on the **Releases** page of this repository. Open it on your phone, download the `.apk` file, and install it (allow installs from unknown sources). The first build can take 20-40 minutes. It is a debug-signed build, meant for personal use.

Pushing a tag that starts with `v` (for example `v0.1.0`) publishes a regular, non-prerelease release.

**Connect it to Ollama**

On the computer running Ollama, make it reachable from your network:

```bash
OLLAMA_HOST=0.0.0.0 ollama serve
```

In the app, enter that computer's address (for example `http://192.168.1.20:11434`) and the model name. The phone and computer must be on the same network.

## Roadmap

- [x] Persistent memory across sessions
- [x] Android app and automatic APK build
- [ ] Tool use (files, shell, web)
- [ ] Voice input and output
- [ ] Config file and presets
- [ ] Tests and CI
