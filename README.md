# Jarvis

A small, local-first personal AI assistant. It talks to a model running on your own machine through [Ollama](https://ollama.com/), so your conversations stay on your device.

Inspired by [OpenJarvis](https://github.com/open-jarvis/OpenJarvis) (Stanford SAIL, Apache 2.0).

## Quick start

```bash
ollama pull llama3.2
pip install -e .
jarvis
```

Type `/exit` to quit and `/reset` to clear the conversation.

## Roadmap

- [ ] Persistent memory across sessions
- [ ] Tool use (files, shell, web)
- [ ] Voice input and output
- [ ] Config file and presets
- [ ] Tests and CI
