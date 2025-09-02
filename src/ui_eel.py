import threading
from typing import Optional, Dict, Any

import eel
from sqlalchemy.orm import Session

from .auth import register_user, authenticate_user
from .config import settings
from pathlib import Path
import json
from .save_manager import ensure_default_slots, list_slots, save_slot, load_slot
from .game_state import GameState


def run_login_ui(db: Session) -> Optional[int]:
    """
    Launch an Eel (HTML/JS) UI for login/registration. Returns authenticated user_id or None.
    """
    eel.init("web")

    auth_event = threading.Event()
    result: Dict[str, Any] = {"user_id": None}

    # Settings storage
    app_root = Path(__file__).resolve().parent.parent
    settings_file = app_root / "user_settings.json"

    DEFAULTS: Dict[str, Any] = {
        "displayMode": "windowed",
        "volume": {"master": 80, "music": 60, "sfx": 70},
        "ui": {"fontScale": "normal", "highContrast": False},
    }

    # Exposed functions
    @eel.expose
    def py_register(username: str, email: str, password: str) -> Dict[str, Any]:
        try:
            if not username or not email or not password:
                return {"ok": False, "msg": "Datos incompletos."}
            user = register_user(db, username.strip(), email.strip(), password)
            # Ensure user has 3 default slots
            ensure_default_slots(db, user)
            return {"ok": True, "user_id": user.id}
        except ValueError as e:
            return {"ok": False, "msg": str(e)}
        except Exception:
            return {"ok": False, "msg": "Error interno."}

    @eel.expose
    def py_login(username: str, password: str) -> Dict[str, Any]:
        try:
            user = authenticate_user(db, username.strip(), password)
            if user is None:
                return {"ok": False, "msg": "Credenciales inválidas."}
            return {"ok": True, "user_id": user.id}
        except Exception:
            return {"ok": False, "msg": "Error interno."}

    @eel.expose
    def py_mark_authenticated(user_id: int) -> None:
        result["user_id"] = int(user_id)
        auth_event.set()

    @eel.expose
    def py_list_slots(user_id: int) -> Dict[str, Any]:
        try:
            from .models import User
            user = db.query(User).get(int(user_id))
            if not user:
                return {"ok": False, "msg": "Usuario no encontrado"}
            slots = ensure_default_slots(db, user)
            return {
                "ok": True,
                "slots": [
                    {
                        "slot_index": s.slot_index,
                        "has_save": bool(s.data),
                        "updated_at": s.updated_at.isoformat() if s.updated_at else None,
                    }
                    for s in slots
                ],
            }
        except Exception:
            return {"ok": False, "msg": "Error al listar partidas"}

    @eel.expose
    def py_new_game(user_id: int, slot_index: int) -> Dict[str, Any]:
        try:
            from .models import User
            user = db.query(User).get(int(user_id))
            if not user:
                return {"ok": False, "msg": "Usuario no encontrado"}
            state = GameState()
            save_slot(db, user, int(slot_index), state)
            return {"ok": True}
        except Exception:
            return {"ok": False, "msg": "Error al crear partida"}

    @eel.expose
    def py_load_game(user_id: int, slot_index: int) -> Dict[str, Any]:
        try:
            from .models import User
            user = db.query(User).get(int(user_id))
            if not user:
                return {"ok": False, "msg": "Usuario no encontrado"}
            state = load_slot(db, user, int(slot_index))
            if state is None:
                return {"ok": False, "msg": "Slot vacío"}
            return {"ok": True, "state": state.to_json()}
        except Exception:
            return {"ok": False, "msg": "Error al cargar partida"}

    # --- Simple persistent session (file-based) ---
    session_file = app_root / "session.json"

    def _read_session() -> Optional[int]:
        try:
            if session_file.exists():
                with session_file.open("r", encoding="utf-8") as f:
                    data = json.load(f)
                    uid = int(data.get("user_id"))
                    return uid
        except Exception:
            pass
        return None

    def _write_session(user_id: int) -> None:
        try:
            session_file.parent.mkdir(parents=True, exist_ok=True)
            with session_file.open("w", encoding="utf-8") as f:
                json.dump({"user_id": int(user_id)}, f)
        except Exception:
            pass

    def _clear_session() -> None:
        try:
            if session_file.exists():
                session_file.unlink()
        except Exception:
            pass

    @eel.expose
    def py_session_set(user_id: int) -> bool:
        try:
            _write_session(int(user_id))
            return True
        except Exception:
            return False

    @eel.expose
    def py_session_get() -> Dict[str, Any]:
        try:
            uid = _read_session()
            if not uid:
                return {"ok": False}
            from .models import User
            user = db.query(User).get(int(uid))
            if not user:
                _clear_session()
                return {"ok": False}
            return {"ok": True, "user_id": user.id, "username": user.username}
        except Exception:
            return {"ok": False}

    @eel.expose
    def py_session_clear() -> bool:
        _clear_session()
        return True

    @eel.expose
    def py_logout() -> bool:
        _clear_session()
        return True

    @eel.expose
    def py_session_check(user_id: int) -> Dict[str, Any]:
        """Lightweight check to validate a persisted session user_id exists."""
        try:
            from .models import User
            user = db.query(User).get(int(user_id))
            if not user:
                return {"ok": False}
            return {"ok": True, "user_id": user.id, "username": user.username}
        except Exception:
            return {"ok": False}

    # --- Settings helpers
    def _read_settings() -> Dict[str, Any]:
        try:
            if settings_file.exists():
                with settings_file.open("r", encoding="utf-8") as f:
                    data = json.load(f)
                    # merge defaults
                    out = DEFAULTS.copy()
                    out.update(data)
                    # nested merge for volume/ui
                    out["volume"] = {**DEFAULTS["volume"], **out.get("volume", {})}
                    out["ui"] = {**DEFAULTS["ui"], **out.get("ui", {})}
                    return out
        except Exception:
            pass
        return DEFAULTS.copy()

    def _write_settings(data: Dict[str, Any]) -> None:
        try:
            # ensure parent exists
            settings_file.parent.mkdir(parents=True, exist_ok=True)
            with settings_file.open("w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception:
            # don't crash UI on write errors
            pass

    @eel.expose
    def py_load_settings() -> Dict[str, Any]:
        return _read_settings()

    @eel.expose
    def py_save_settings(data: Dict[str, Any]) -> bool:
        current = _read_settings()
        # merge shallow + nested
        current.update({k: v for k, v in data.items() if k in ("displayMode", "volume", "ui")})
        if isinstance(data.get("volume"), dict):
            current["volume"].update({k: int(v) for k, v in data["volume"].items() if k in ("master", "music", "sfx")})
        if isinstance(data.get("ui"), dict):
            current["ui"].update({k: v for k, v in data["ui"].items() if k in ("fontScale", "highContrast")})
        _write_settings(current)
        return True

    @eel.expose
    def py_apply_display_mode(mode: str) -> bool:
        """Placeholder hook. Persist mode; Pygame will apply on game start."""
        data = _read_settings()
        if mode not in ("windowed", "borderless", "fullscreen"):
            return False
        data["displayMode"] = mode
        _write_settings(data)
        return True

    @eel.expose
    def py_set_volume(category: str, value: int) -> bool:
        data = _read_settings()
        if category not in ("master", "music", "sfx"):
            return False
        try:
            iv = max(0, min(100, int(value)))
        except Exception:
            return False
        data.setdefault("volume", {})[category] = iv
        _write_settings(data)
        return True

    # Start eel app non-blocking
    eel.start(
        "index.html",
        size=(1200, 800),
        block=False,
    )

    # Wait for auth or window close
    try:
        while not auth_event.is_set():
            eel.sleep(0.1)
    except (SystemExit, KeyboardInterrupt):
        pass

    return result["user_id"]
