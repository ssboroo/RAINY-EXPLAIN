"""Desktop session for the Mongolian Explainer Video studio."""
from __future__ import annotations

import asyncio
import json
import os
import tempfile
import threading
from pathlib import Path

from film import EXPLAINER, build_film, list_categories, list_styles, start_server, write_scene
from director_ai import plan_film
from mn_voice import DEFAULT_VOICE, VOICES


class Session:
    def __init__(self, root):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self.progress = 0
        self.busy = False
        self.stop = threading.Event()
        self.preview = None
        self.server = start_server(self.root)
        self.last = None

    def check(self):
        if self.stop.is_set():
            raise InterruptedError("Цуцлагдлаа.")

    def permit(self, *_args, **_kwargs):
        return True

    def progress_to(self, value):
        self.progress = max(0, min(100, float(value)))

    async def handle(self, action, args):
        import licensing6
        args = args or {}
        if action == "wire6":
            import subprocess, sys
            if not getattr(sys, "frozen", False):
                raise ValueError("Windows суулгац шаардлагатай.")
            subprocess.Popen([sys.executable, "--license"])
            return True
        if action == "license6":
            return licensing6.summary()
        if action == "google6":
            try:
                from trust6 import ORIGIN
            except ImportError:
                ORIGIN = ""
            if not ORIGIN:
                raise ValueError("Google нэвтрэлт энэ хувилбарт тохируулаагүй.")
            from google6 import sign_in
            data = await asyncio.to_thread(sign_in, ORIGIN)
            return licensing6.summary() | dict(email=data.get("email") or "", synced=bool(data.get("serial")))
        if action == "sync6":
            from trust6 import ORIGIN
            from google6 import sync
            data = sync(ORIGIN)
            return licensing6.summary() | dict(email=data.get("email") or "", synced=bool(data.get("serial")))
        if action == "logout6":
            from google6 import sign_out
            sign_out()
            return licensing6.summary()
        if action == "renew6":
            from serial6 import display
            result = licensing6.check(args["serial"])
            return display(result["expires"])
        if action in ("plan", "preview", "export"):
            licensing6.enforce()
        if action == "init":
            import model_manager
            port = self.server.server_address[1]
            styles = list_styles()
            for item in styles:
                if item.get("card"):
                    item["cardUrl"] = f"http://127.0.0.1:{port}/{item['card']}"
            return dict(voices=VOICES, defaultVoice=DEFAULT_VOICE, styles=styles,
                        categories=list_categories(), aspects=["16:9", "9:16"],
                        models=model_manager.snapshot(), recommended="qwen3-1.7b",
                        assetBase=f"http://127.0.0.1:{port}")
        if action == "status":
            import model_manager
            return dict(styles=len(list_styles()), voices=VOICES, models=model_manager.snapshot())
        if action == "modelState":
            import model_manager
            return model_manager.snapshot()
        if action == "progress":
            return self.progress
        if action == "cancel":
            self.stop.set()
            return True
        if action == "modelDownload":
            import model_manager
            return await asyncio.to_thread(model_manager.download, args["id"], self.progress_to, self.check)
        if action == "modelSelect":
            import model_manager
            return model_manager.select(args.get("id") or "")
        if action == "modelDelete":
            import model_manager
            return model_manager.delete(args["id"])
        if action == "modelApi":
            import model_manager
            return model_manager.save_api(args.get("base", ""), args.get("model", ""), args.get("key", ""))
        if action == "plan":
            self.stop.clear()
            plan = await asyncio.to_thread(plan_film, args.get("prompt", ""), args.get("script", ""),
                                           args.get("style", ""), self.check)
            return dict(style=plan["style"]["id"], title=plan["title"], lines=plan["lines"],
                        styles=list_styles())
        if action == "preview":
            self.stop.clear()
            plan = await asyncio.to_thread(plan_film, args.get("prompt", ""), args.get("script", ""),
                                           args.get("style", ""), self.check)
            folder = Path(tempfile.mkdtemp(dir=self.root, prefix="preview-"))
            scene = write_scene(folder, plan["style"], plan["title"], plan["lines"], args.get("aspect") or "16:9")
            self.server.scene_root = str(folder)
            port = self.server.server_address[1]
            aspect = args.get("aspect") or "16:9"
            return dict(url=f"http://127.0.0.1:{port}/scene/{scene.name}?aspect={aspect}",
                        style=plan["style"]["id"], lines=plan["lines"], title=plan["title"],
                        auto=plan.get("auto", False), category=plan["style"].get("category", ""))
        if action == "export":
            self.stop.clear()
            self.busy = True
            self.progress = 4
            try:
                dest = Path(args.get("path") or (self.root / "rainy-explain.mp4"))
                result = await asyncio.to_thread(
                    build_film, args.get("prompt", ""), args.get("script", ""),
                    args.get("style", ""), int(args.get("voice", DEFAULT_VOICE)),
                    args.get("aspect") or "16:9", dest, self.check,
                )
                self.last = dest
                self.progress = 100
                return result
            finally:
                self.busy = False
        raise ValueError("Үйлдэл олдсонгүй.")


async def run_editor(test=False):
    raise RuntimeError("Шинэ студи native_window-оор нээгдэнэ.")
