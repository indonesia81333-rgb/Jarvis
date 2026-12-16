"""Android (Kivy) front end for Jarvis.

Reuses the same Ollama client and memory as the command-line app. A phone
cannot run Ollama itself, so enter the address of a machine on your network
that does (for example http://192.168.1.20:11434).
"""

import json
import os
import threading

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

from jarvis.cli import SYSTEM_PROMPT
from jarvis.client import OllamaClient
from jarvis.memory import Memory

Window.softinput_mode = "below_target"

DEFAULT_SETTINGS = {"host": "http://192.168.1.20:11434", "model": "llama3.2"}


class JarvisApp(App):
    title = "Jarvis"

    def build(self):
        os.environ["JARVIS_HOME"] = self.user_data_dir
        self.settings_path = os.path.join(self.user_data_dir, "settings.json")
        settings = self._load_settings()
        self.memory = Memory()
        self.history = [SYSTEM_PROMPT] + self.memory.load()
        self.busy = False

        root = BoxLayout(orientation="vertical", padding=8, spacing=8)

        top = BoxLayout(size_hint_y=None, height=48, spacing=8)
        self.host_input = TextInput(
            text=settings["host"], multiline=False, hint_text="Ollama host"
        )
        self.model_input = TextInput(
            text=settings["model"], multiline=False, size_hint_x=0.4, hint_text="Model"
        )
        reset = Button(text="Reset", size_hint_x=0.25)
        reset.bind(on_release=self.reset)
        top.add_widget(self.host_input)
        top.add_widget(self.model_input)
        top.add_widget(reset)

        self.log = Label(
            text="",
            size_hint_y=None,
            halign="left",
            valign="top",
            padding=(4, 4),
        )
        self.log.bind(
            width=lambda inst, w: setattr(inst, "text_size", (w, None)),
            texture_size=lambda inst, size: setattr(inst, "height", size[1]),
        )
        self.scroll = ScrollView()
        self.scroll.add_widget(self.log)

        bottom = BoxLayout(size_hint_y=None, height=56, spacing=8)
        self.entry = TextInput(multiline=False, hint_text="Message Jarvis")
        self.entry.bind(on_text_validate=self.send)
        send = Button(text="Send", size_hint_x=0.25)
        send.bind(on_release=self.send)
        bottom.add_widget(self.entry)
        bottom.add_widget(send)

        root.add_widget(top)
        root.add_widget(self.scroll)
        root.add_widget(bottom)

        restored = [m for m in self.history if m["role"] != "system"]
        for m in restored:
            self._append("you" if m["role"] == "user" else "jarvis", m["content"])
        if not restored:
            self._append("jarvis", "Ready. Set your Ollama host above, then say hello.")
        return root

    def _load_settings(self):
        try:
            with open(self.settings_path, encoding="utf-8") as f:
                data = json.load(f)
            return {
                "host": str(data.get("host", DEFAULT_SETTINGS["host"])),
                "model": str(data.get("model", DEFAULT_SETTINGS["model"])),
            }
        except (OSError, ValueError, AttributeError):
            return dict(DEFAULT_SETTINGS)

    def _save_settings(self, host, model):
        try:
            with open(self.settings_path, "w", encoding="utf-8") as f:
                json.dump({"host": host, "model": model}, f)
        except OSError:
            pass

    def _append(self, who, text):
        self.log.text += f"{who}> {text}\n\n"
        Clock.schedule_once(lambda dt: setattr(self.scroll, "scroll_y", 0), 0.05)

    def send(self, *_):
        text = self.entry.text.strip()
        if not text or self.busy:
            return
        host = self.host_input.text.strip()
        model = self.model_input.text.strip() or DEFAULT_SETTINGS["model"]
        self.entry.text = ""
        self.busy = True
        self.history.append({"role": "user", "content": text})
        self._append("you", text)
        messages = list(self.history)
        threading.Thread(
            target=self._worker, args=(host, model, messages), daemon=True
        ).start()

    def _worker(self, host, model, messages):
        try:
            reply = OllamaClient(model=model, host=host).chat(messages)
        except Exception as exc:
            Clock.schedule_once(lambda dt, e=exc: self._done(host, model, None, e))
            return
        Clock.schedule_once(lambda dt: self._done(host, model, reply, None))

    def _done(self, host, model, reply, error):
        self.busy = False
        if error is not None:
            self.history.pop()
            self._append("error", f"Could not reach the model: {error}")
            return
        self.history.append({"role": "assistant", "content": reply})
        self._append("jarvis", reply)
        self.memory.save(self.history)
        self._save_settings(host, model)

    def reset(self, *_):
        self.history = [SYSTEM_PROMPT]
        self.memory.clear()
        self.log.text = ""
        self._append("jarvis", "Conversation cleared.")


if __name__ == "__main__":
    JarvisApp().run()
