#!/usr/bin/env python3
# ============================================================
#   24x7 Danger Hosting Bot
#   All Credit by @BOTS_UPDATE_07
# ============================================================
#
#   ⚠️  WARNING: This watermark is protected.
#   Removing or changing the credit will break the bot.
#   Do NOT touch the watermark section below.
#
# ============================================================

import os, sys, subprocess, threading, time, shutil, zipfile
import tarfile, sqlite3, ast, importlib, importlib.util
import html as html_lib, logging, hashlib, base64, csv, json
from datetime import datetime, timedelta
import re, secrets, signal

# ╔══════════════════════════════════════════════════════╗
# ║           ★  CONFIGURATION — EDIT HERE  ★           ║
# ╠══════════════════════════════════════════════════════╣
# ║  Bot Token  → Get from @BotFather on Telegram       ║
BOT_TOKEN      = "8820986293:AAEUF0UvpfK_b7Ch1h4mdzHuwikfq-N4UTE"
# ║                                                      ║
# ║  Admin Chat ID  → Your Telegram numeric user ID     ║
ADMIN_ID       = 8781077406
# ADMIN_ID is the Owner. Additional admins are stored persistently in SQLite.
OWNER_ID       = 8781077406
admin_ids      = {8781077406}
# ║                                                      ║
# ║  Channel Username  → e.g. @MyChannel                ║
CHANNEL_LINK   = "@BOTS_UPDATE_07"
# ║                                                      ║
# ║  Channel URL  → Full link shown to users            ║
CHANNEL_URL    = "https://t.me/BOTS_UPDATE_07"
# ║  Owner username (no @) → used by the "Contact Owner" button   ║
OWNER_USERNAME = "XLARYAN_0100"
# ║  Credit handle shown on welcome / updates / contact screens   ║
CREDIT_HANDLE  = "@BOTS_UPDATE_07"
# Becomes True automatically inside generated clone bots.
IS_CLONE       = False
# Host bot username (no @). Filled automatically into every generated clone.
HOST_BOT_USERNAME = "ARYAN_HOSTING_0728_BOT"
# Admin panel password. Clones get their own random one via the ADMIN_PASSWORD env var.
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD") or "ARYAN"
# ╚══════════════════════════════════════════════════════╝

# ============================================================
#   ⚠️  WATERMARK PROTECTION — DO NOT MODIFY BELOW
#   Changing or removing this section will corrupt the bot.
# ============================================================
_WM_AUTHOR  = "XLARYAN_0100"
_WM_HANDLE  = "@XLARYAN_0100"
_WM_CREDIT  = "All Credit by @BOTS_UPDATE_07"
_WM_HASH    = hashlib.sha256((_WM_AUTHOR + _WM_HANDLE + _WM_CREDIT).encode()).hexdigest()
_WM_ENCODED = base64.b64encode(_WM_CREDIT.encode()).decode()

def _verify_watermark():
    """Verify watermark integrity on startup. Do NOT modify."""
    try:
        decoded  = base64.b64decode(_WM_ENCODED.encode()).decode()
        expected = _WM_AUTHOR + _WM_HANDLE + _WM_CREDIT
        chk      = hashlib.sha256(expected.encode()).hexdigest()
        if chk != _WM_HASH or decoded != _WM_CREDIT:
            raise RuntimeError("Watermark tampered")
        with open(__file__, "r", encoding="utf-8") as _f:
            _src = _f.read()
        for _key in (_WM_AUTHOR, _WM_HANDLE, _WM_CREDIT):
            if _key not in _src:
                raise RuntimeError("Watermark removed from source")
    except RuntimeError:
        import traceback, random, string
        print("\n" + "="*60)
        print("💀 FATAL ERROR: Watermark has been tampered with.")
        print("   This bot is protected by @BOTS_UPDATE_07.")
        print("   Restoring original credit is required to run.")
        print("="*60 + "\n")
        # Corrupt runtime to make bot non-functional
        raise SystemExit(
            "".join(random.choices(string.ascii_letters, k=512))
        )
    except Exception:
        pass  # File read errors are non-fatal

_verify_watermark()
# ============================================================
#   END OF WATERMARK PROTECTION
# ============================================================

# Auto install required packages
def _boot_pip(pkg):
    """Install a package for the host itself. Works on normal, PEP-668 and no-pip systems."""
    env = dict(os.environ, PIP_BREAK_SYSTEM_PACKAGES="1", PIP_DISABLE_PIP_VERSION_CHECK="1", PIP_NO_INPUT="1")
    try:
        import pip  # noqa: F401
    except ImportError:
        try:
            subprocess.run([sys.executable, "-m", "ensurepip", "--upgrade"], capture_output=True, timeout=180)
        except Exception:
            pass
    base = [sys.executable, "-m", "pip", "install", "--disable-pip-version-check", "--no-input", "--prefer-binary"]
    for extra in ([], ["--break-system-packages"], ["--user"], ["--user", "--break-system-packages"]):
        try:
            r = subprocess.run(base + extra + [pkg], capture_output=True, text=True, timeout=600, env=env)
            if r.returncode == 0:
                importlib.invalidate_caches()
                return True
        except Exception:
            pass
    return False

# Auto install required packages
def install_requirements():
    pkgs = {"pyTelegramBotAPI": "telebot", "requests": "requests", "psutil": "psutil"}
    for pkg, mod in pkgs.items():
        try:
            __import__(mod)
        except ImportError:
            print(f"Installing {pkg}...")
            if not _boot_pip(pkg):
                print(f"Could not install {pkg}. Run manually:  {sys.executable} -m pip install {pkg} --break-system-packages")
                raise SystemExit(1)

install_requirements()

import requests
import psutil
import telebot
from telebot.types import (InlineKeyboardMarkup, InlineKeyboardButton,
                            ReplyKeyboardMarkup, KeyboardButton)

# ── v4: coloured buttons (Bot API "style") + emoji-free labels ───────────────
_EMOJI_RE = re.compile("[\U0001F000-\U0001FAFF\U00002190-\U000021FF\U00002300-\U000023FF\U000025A0-\U000025FF\U00002600-\U000027BF\U00002B00-\U00002BFF\U0000FE0F\U0000200D\U000020E3]+")
_UI_LABEL_MAP = {}
_UI_CACHE = {"t": 0.0, "colors": True, "noemoji": True}

def _ui_flags():
    now = time.time()
    if now - _UI_CACHE["t"] > 5:
        try:
            _UI_CACHE["colors"] = str(get_setting("ui_colors", "1")).strip() == "1"
            _UI_CACHE["noemoji"] = str(get_setting("ui_noemoji", "1")).strip() == "1"
        except Exception:
            pass
        _UI_CACHE["t"] = now
    return _UI_CACHE["colors"], _UI_CACHE["noemoji"]

def _ui_clean(t):
    c = re.sub(r"\s{2,}", " ", _EMOJI_RE.sub("", t or "")).strip(" -\u2014")
    return c or t

def _ui_style(t):
    """primary = blue, success = green, danger = red."""
    s = (t or "").lower()
    if not re.search(r"\bunblock", s) and re.search(
            "\U0001F534|\U0001F5D1|\u274C|\U0001F6AB|\\boff\\b|\\b(delete|reject|remove|stop|block|ban|clear|exit|cancel|kill|wipe|disable|revoke)\\b", s):
        return "danger"
    if re.search("\U0001F7E2|\u2705|\u25B6|\U0001F680|\\bon\\b|\\b(start|approve|apply|accept|confirm|add|create|unblock|run|verify|save|deploy|enable|upload|pay|buy)\\b", s):
        return "success"
    return "primary"

_IKB_BASE = InlineKeyboardButton
class InlineKeyboardButton(_IKB_BASE):
    def __init__(self, text, *a, style=None, **k):
        super().__init__(text, *a, **k)
        self._ui_style = style
    def to_dict(self):
        d = super().to_dict()
        try:
            colors, noemoji = _ui_flags()
            raw = d.get("text", "")
            if colors:
                d["style"] = self._ui_style or _ui_style(raw)
            if noemoji:
                d["text"] = _ui_clean(raw)
        except Exception:
            pass
        return d

_KB_BASE = KeyboardButton
class KeyboardButton(_KB_BASE):
    def __init__(self, text, *a, style=None, **k):
        super().__init__(text, *a, **k)
        self._ui_style = style
    def to_dict(self):
        d = super().to_dict()
        try:
            colors, noemoji = _ui_flags()
            raw = d.get("text", "")
            if colors:
                d["style"] = self._ui_style or _ui_style(raw)
            if noemoji:
                clean = _ui_clean(raw)
                old = _UI_LABEL_MAP.get(clean)
                if clean != raw and (old is None or old == raw):
                    _UI_LABEL_MAP[clean] = raw
                    d["text"] = clean
        except Exception:
            pass
        return d

# ── Logging ──────────────────────────────────────────────
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ── Thresholds (env overridable) ─────────────────────────
CPU_THRESHOLD        = float(os.environ.get("CPU_THRESHOLD", "90.0"))
MEMORY_THRESHOLD     = float(os.environ.get("MEMORY_THRESHOLD", "90.0"))
MAX_RUNNING_PROCESSES = int(os.environ.get("MAX_RUNNING_PROCESSES", "10"))
MAX_FILES_PER_USER   = int(os.environ.get("MAX_FILES_PER_USER", "1"))

# ── Directories ───────────────────────────────────────────
BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
DATA_DIR   = os.path.join(BASE_DIR, "data")
DB_PATH    = os.path.join(DATA_DIR, "metadata.db")
UPLOADS_DIR = os.path.join(DATA_DIR, "uploads")
LOGS_DIR   = os.path.join(DATA_DIR, "logs")
TEMP_DIR   = os.path.join(DATA_DIR, "temp")

for _d in [DATA_DIR, UPLOADS_DIR, LOGS_DIR, TEMP_DIR]:
    os.makedirs(_d, exist_ok=True)

START_TIME = datetime.utcnow()

# ── Database ──────────────────────────────────────────────
# SQLite connection: wait for temporary locks instead of failing immediately.
conn    = sqlite3.connect(DB_PATH, check_same_thread=False, timeout=60)
conn.row_factory = sqlite3.Row
db_lock = threading.RLock()

# Give SQLite a generous busy timeout. WAL also reduces read/write contention.
try:
    conn.execute("PRAGMA busy_timeout=60000")
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
except sqlite3.OperationalError as e:
    logger_msg = f"SQLite startup pragma warning: {e}"
    print(logger_msg)

def _init_db_once():
    with db_lock:
        cur = conn.cursor()
        cur.execute('''CREATE TABLE IF NOT EXISTS files (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER, username TEXT, filename TEXT,
            orig_name TEXT, path TEXT, uploaded_at TEXT,
            file_type TEXT, pid INTEGER, status TEXT DEFAULT 'Stopped', approval_status TEXT DEFAULT 'approved',
            auto_stop_at TEXT DEFAULT NULL, db_path TEXT DEFAULT NULL
        )''')
        cur.execute('''CREATE TABLE IF NOT EXISTS runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            file_id INTEGER, started_at TEXT, finished_at TEXT,
            pid INTEGER, log_path TEXT, exit_code INTEGER
        )''')
        cur.execute('''CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY, username TEXT,
            joined_at TEXT, last_seen TEXT
        )''')
        try:
            cur.execute("ALTER TABLE users ADD COLUMN joined_channel INTEGER DEFAULT 0")
        except sqlite3.OperationalError:
            pass
        try:
            cur.execute("ALTER TABLE files ADD COLUMN approval_status TEXT DEFAULT 'approved'")
        except sqlite3.OperationalError:
            pass
        try:
            cur.execute("ALTER TABLE files ADD COLUMN auto_stop_at TEXT DEFAULT NULL")
        except sqlite3.OperationalError:
            pass
        try:
            cur.execute("ALTER TABLE files ADD COLUMN db_path TEXT DEFAULT NULL")
        except sqlite3.OperationalError:
            pass
        conn.commit()

# Retry database initialization when another process/session temporarily
# holds SQLite's schema lock.
def init_db():
    last_error = None
    for attempt in range(1, 11):
        try:
            _init_db_once()
            return
        except sqlite3.OperationalError as e:
            last_error = e
            if "locked" not in str(e).lower():
                raise
            print(f"⚠️ SQLite database is locked; retry {attempt}/10...")
            time.sleep(min(2 * attempt, 10))
    raise sqlite3.OperationalError(
        f"database is still locked after 10 retries: {last_error}"
    )

init_db()

# Any process from a previous bot session is not managed by this process.
# Reset persisted RUNNING flags so the UI reflects the real current session.
with db_lock:
    conn.execute("UPDATE files SET status='Stopped', pid=NULL WHERE status='Running'")
    conn.commit()

# ── Admin Settings ────────────────────────────────────────
def init_admin_settings():
    with db_lock:
        cur = conn.cursor()
        cur.execute("CREATE TABLE IF NOT EXISTS bot_settings (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
        cur.execute("CREATE TABLE IF NOT EXISTS admins (user_id INTEGER PRIMARY KEY)")
        cur.execute("INSERT OR IGNORE INTO admins (user_id) VALUES (?)", (OWNER_ID,))
        cur.execute("INSERT OR IGNORE INTO bot_settings (key,value) VALUES ('python_approval','0')")
        cur.execute("INSERT OR IGNORE INTO bot_settings (key,value) VALUES ('maintenance','0')")
        cur.execute("INSERT OR IGNORE INTO bot_settings (key,value) VALUES ('max_files_per_user',?)", (str(MAX_FILES_PER_USER),))
        cur.execute("INSERT OR IGNORE INTO bot_settings (key,value) VALUES ('how_to_use_link','https://t.me/your_channel')")
        cur.execute("INSERT OR IGNORE INTO bot_settings (key,value) VALUES ('auto_cleanup_days','30')")
        cur.execute("INSERT OR IGNORE INTO bot_settings (key,value) VALUES ('global_auto_stop_at','')")
        cur.execute("INSERT OR IGNORE INTO bot_settings (key,value) VALUES ('premium_price','50')")
        cur.execute("INSERT OR IGNORE INTO bot_settings (key,value) VALUES ('premium_days','30')")
        cur.execute("INSERT OR IGNORE INTO bot_settings (key,value) VALUES ('premium_file_limit','10')")
        cur.execute("INSERT OR IGNORE INTO bot_settings (key,value) VALUES ('fampay_upi','')")
        cur.execute("INSERT OR IGNORE INTO bot_settings (key,value) VALUES ('fampay_api_key','')")
        cur.execute("INSERT OR IGNORE INTO bot_settings (key,value) VALUES ('premium_python_approval','0')")
        cur.execute("INSERT OR IGNORE INTO bot_settings (key,value) VALUES ('premium_expire_auto_delete','0')")
        cur.execute("INSERT OR IGNORE INTO bot_settings (key,value) VALUES ('premium_qr_expiry_minutes','5')")
        cur.execute("INSERT OR IGNORE INTO bot_settings (key,value) VALUES ('premium_payment_proofs_url','')")
        cur.execute("INSERT OR IGNORE INTO bot_settings (key,value) VALUES ('premium_button_enabled','1')")
        # Admin-controlled upload copies: both default OFF.
        cur.execute("INSERT OR IGNORE INTO bot_settings (key,value) VALUES ('premium_file_message','0')")
        cur.execute("INSERT OR IGNORE INTO bot_settings (key,value) VALUES ('free_file_message','0')")
        # Admin-controlled notification when a genuinely new user starts the bot.
        cur.execute("INSERT OR IGNORE INTO bot_settings (key,value) VALUES ('new_user_start_message','1')")
        cur.execute("INSERT OR IGNORE INTO bot_settings (key,value) VALUES ('how_to_use_button_enabled','1')")
        cur.execute("INSERT OR IGNORE INTO bot_settings (key,value) VALUES ('premium_plans',?)", (json.dumps([{"name":"1 Month","price":99.0,"days":30}]),))
        # Premium payment gateways (FamPay + ZapUPI)
        cur.execute("INSERT OR IGNORE INTO bot_settings (key,value) VALUES ('fampay_enabled','0')")
        cur.execute("INSERT OR IGNORE INTO bot_settings (key,value) VALUES ('fampay_upi_id','')")
        cur.execute("INSERT OR IGNORE INTO bot_settings (key,value) VALUES ('zapupi_enabled','0')")
        cur.execute("INSERT OR IGNORE INTO bot_settings (key,value) VALUES ('zapupi_zap_key','')")
        cur.execute("INSERT OR IGNORE INTO bot_settings (key,value) VALUES ('webhook_base_url','')")
        cur.execute("""CREATE TABLE IF NOT EXISTS premium_payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL, username TEXT, plan_index INTEGER, plan_name TEXT,
            amount REAL NOT NULL, order_id TEXT UNIQUE, gateway TEXT NOT NULL,
            gateway_order_id TEXT, payment_status TEXT DEFAULT 'pending',
            purchase_time TEXT, premium_start TEXT, premium_expiry TEXT
        )""")
        # Store the exact Telegram payment message so it can be removed
        # automatically when Premium is activated (Verify OR background auto-verify).
        try:
            cur.execute("ALTER TABLE premium_payments ADD COLUMN payment_chat_id INTEGER DEFAULT NULL")
        except sqlite3.OperationalError:
            pass
        try:
            cur.execute("ALTER TABLE premium_payments ADD COLUMN payment_message_id INTEGER DEFAULT NULL")
        except sqlite3.OperationalError:
            pass
        try:
            cur.execute("ALTER TABLE premium_payments ADD COLUMN payment_expires_at TEXT DEFAULT NULL")
        except sqlite3.OperationalError:
            pass
        cur.execute("CREATE INDEX IF NOT EXISTS idx_premium_payments_user ON premium_payments(user_id, payment_status)")
        cur.execute("CREATE TABLE IF NOT EXISTS admin_logs (id INTEGER PRIMARY KEY AUTOINCREMENT, admin_id INTEGER, action TEXT, target TEXT, created_at TEXT)")
        cur.execute("CREATE TABLE IF NOT EXISTS activity_logs (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, action TEXT, details TEXT, created_at TEXT)")
        try:
            cur.execute("ALTER TABLE users ADD COLUMN blocked INTEGER DEFAULT 0")
        except sqlite3.OperationalError:
            pass
        try:
            cur.execute("ALTER TABLE users ADD COLUMN max_files INTEGER DEFAULT NULL")
        except sqlite3.OperationalError:
            pass
        try:
            cur.execute("ALTER TABLE users ADD COLUMN auto_stop_at TEXT DEFAULT NULL")
        except sqlite3.OperationalError:
            pass
        try:
            cur.execute("ALTER TABLE users ADD COLUMN premium_until TEXT DEFAULT NULL")
        except sqlite3.OperationalError:
            pass
        conn.commit()

PREMIUM_PY_APPROVAL_KEY = "premium_python_approval"

def premium_python_approval_enabled():
    """Read Premium Python Approval from the same bot_settings table used by
    the rest of the admin settings. This keeps the toggle persistent and
    avoids querying a non-existent/old `settings` table.
    """
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT value FROM bot_settings WHERE key=?",
            (PREMIUM_PY_APPROVAL_KEY,)
        )
        row = cur.fetchone()
        if not row:
            # Self-heal older databases that do not have the setting yet.
            with db_lock:
                conn.execute(
                    "INSERT OR IGNORE INTO bot_settings (key,value) VALUES (?,?)",
                    (PREMIUM_PY_APPROVAL_KEY, "0")
                )
                conn.commit()
            return False

        try:
            value = row["value"]
        except Exception:
            value = row[0]

        return str(value).strip().lower() in ("1", "true", "on", "yes")
    except Exception:
        logger.exception("premium_python_approval_enabled failed")
        return False

def set_premium_python_approval(enabled):
    """Persist Premium Python Approval quickly in the shared bot_settings table."""
    try:
        with db_lock:
            conn.execute(
                "INSERT INTO bot_settings(key,value) VALUES(?,?) "
                "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                (PREMIUM_PY_APPROVAL_KEY, "1" if enabled else "0")
            )
            conn.commit()
        return True
    except Exception:
        logger.exception("set_premium_python_approval failed")
        return False

def premium_expire_auto_delete_enabled():
    return str(get_setting("premium_expire_auto_delete", "0")).strip().lower() in ("1", "true", "on", "yes")

def set_premium_expire_auto_delete(enabled):
    set_setting("premium_expire_auto_delete", "1" if enabled else "0")

def python_approval_enabled():
    cur = conn.cursor(); cur.execute("SELECT value FROM bot_settings WHERE key='python_approval'")
    row = cur.fetchone(); return bool(row and str(row[0]) == "1")

def set_python_approval(enabled):
    with db_lock:
        conn.execute("INSERT OR REPLACE INTO bot_settings (key,value) VALUES ('python_approval',?)", ("1" if enabled else "0",))
        if not enabled:
            conn.execute("UPDATE files SET approval_status='approved' WHERE approval_status='pending'")
        conn.commit()

init_admin_settings()

# Paid Clone Bot delivery orders (separate from Premium subscriptions).
with db_lock:
    conn.execute("INSERT OR IGNORE INTO bot_settings (key,value) VALUES ('clone_price','50')")
    conn.execute("""CREATE TABLE IF NOT EXISTS clone_orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL, username TEXT, amount REAL NOT NULL,
        order_id TEXT UNIQUE NOT NULL, gateway TEXT NOT NULL,
        gateway_order_id TEXT, payment_status TEXT DEFAULT 'pending',
        created_at TEXT NOT NULL, expires_at TEXT,
        payment_chat_id INTEGER, payment_message_id INTEGER
    )""")
    conn.commit()

# Load persistent admins (Owner is always present).
try:
    with db_lock:
        _admin_cur = conn.cursor()
        _admin_cur.execute("SELECT user_id FROM admins")
        admin_ids.update(int(r[0]) for r in _admin_cur.fetchall())
except Exception as _admin_load_e:
    logger.warning("Could not load admins: %s", _admin_load_e)

def get_setting(key, default=None):
    try:
        cur = conn.cursor(); cur.execute("SELECT value FROM bot_settings WHERE key=?", (key,))
        row = cur.fetchone()
        return row[0] if row else default
    except Exception:
        return default

def set_setting(key, value):
    with db_lock:
        conn.execute("INSERT OR REPLACE INTO bot_settings (key,value) VALUES (?,?)", (key, str(value)))
        conn.commit()

def file_message_enabled(user_id):
    """Whether an uploaded project file should also be copied to the admin.
    Premium and Free users have separate persistent switches.
    Admin uploads are never mirrored by these user-file switches.
    """
    if user_id == ADMIN_ID:
        return False
    key = "premium_file_message" if is_premium(user_id) else "free_file_message"
    return str(get_setting(key, "0")).strip().lower() in ("1", "true", "on", "yes")

def file_message_label(key):
    return "ON 🟢" if str(get_setting(key, "0")).strip().lower() in ("1", "true", "on", "yes") else "OFF 🔴"

def new_user_start_message_enabled():
    return str(get_setting("new_user_start_message", "1")).strip().lower() in ("1", "true", "on", "yes")

def new_user_start_message_label():
    return "ON 🟢" if new_user_start_message_enabled() else "OFF 🔴"

def send_upload_file_to_admin(message, file_path, display_name, orig_name, file_type, user_id):
    """Mirror a normal user upload to the admin when that user-type switch is ON.

    Free/Premium file-message switches are independent from Python Approval.
    Send to every currently configured admin, not only the legacy ADMIN_ID,
    and report delivery failures instead of silently losing the upload.
    """
    if not file_message_enabled(user_id):
        return False
    if not os.path.isfile(file_path):
        logger.error("Admin upload mirror: file missing for user %s: %s", user_id, file_path)
        return False

    try:
        username = message.from_user.username
        rank = "⭐ Premium User" if is_premium(user_id) else "🆓 Free User"
        caption = (
            "📥 <b>New File Upload</b>\n\n"
            f"👤 User: <b>{html_lib.escape(message.from_user.first_name or 'User')}</b>\n"
            f"✳️ Username: <b>{html_lib.escape('@' + username if username else 'Not set')}</b>\n"
            f"🆔 User ID: <code>{user_id}</code>\n"
            f"🏷️ Type: <b>{rank}</b>\n"
            f"📦 Project: <b>{html_lib.escape(display_name)}</b>\n"
            f"📄 File: <b>{html_lib.escape(orig_name)}</b>\n"
            f"🧩 Format: <b>{html_lib.escape(file_type)}</b>"
        )

        targets = set(admin_ids)
        targets.add(ADMIN_ID)
        targets.discard(user_id)
        delivered = 0
        errors = []

        for target_id in targets:
            try:
                with open(file_path, "rb") as df:
                    bot.send_document(target_id, df, caption=caption, parse_mode="HTML")
                delivered += 1
            except Exception as e:
                errors.append(f"admin={target_id}: {e}")
                logger.error("Admin upload mirror failed for user %s -> %s: %s", user_id, target_id, e)

        if delivered:
            if errors:
                logger.warning("Upload mirrored to %s admin(s), some deliveries failed: %s", delivered, " | ".join(errors))
            return True

        logger.error("Upload was enabled but no admin delivery succeeded for user %s: %s", user_id, " | ".join(errors))
        return False
    except Exception as e:
        logger.exception("Admin upload-file message error for user %s: %s", user_id, e)
        return False

def maintenance_enabled():
    return str(get_setting('maintenance','0')) == '1'

def effective_max_files():
    try: return max(1, int(get_setting('max_files_per_user', MAX_FILES_PER_USER)))
    except Exception: return MAX_FILES_PER_USER

def effective_user_max_files(user_id):
    """Return this user's custom upload limit, or the global limit when not customized."""
    try:
        cur = conn.cursor()
        cur.execute("SELECT max_files FROM users WHERE user_id=?", (user_id,))
        row = cur.fetchone()
        if row and row["max_files"] is not None:
            return max(1, int(row["max_files"]))
    except Exception:
        pass
    return effective_max_files()

def set_user_max_files(user_id, limit):
    """Set a per-user upload limit. Use None to return the user to the global limit."""
    with db_lock:
        conn.execute("UPDATE users SET max_files=? WHERE user_id=?", (limit, user_id))
        conn.commit()

def log_admin(action, target=''):
    try:
        with db_lock:
            conn.execute("INSERT INTO admin_logs(admin_id,action,target,created_at) VALUES (?,?,?,?)", (ADMIN_ID, action, str(target), datetime.utcnow().isoformat()))
            conn.commit()
    except Exception: pass

def log_activity(user_id, action, details=''):
    try:
        with db_lock:
            conn.execute("INSERT INTO activity_logs(user_id,action,details,created_at) VALUES (?,?,?,?)", (user_id, action, str(details), datetime.utcnow().isoformat()))
            conn.commit()
    except Exception: pass

# ── DB Helpers ────────────────────────────────────────────
def add_file_record(user_id, username, filename, orig_name, path, file_type):
    with db_lock:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO files (user_id,username,filename,orig_name,path,uploaded_at,file_type) VALUES (?,?,?,?,?,?,?)",
            (user_id, username, filename, orig_name, path, datetime.utcnow().isoformat(), file_type)
        )
        conn.commit()
        return cur.lastrowid

def list_user_files(user_id):
    cur = conn.cursor()
    cur.execute("SELECT id,filename,orig_name,uploaded_at,file_type,status,pid FROM files WHERE user_id=? ORDER BY id DESC", (user_id,))
    rows = cur.fetchall()
    # UI status must come from the live process registry, not stale DB values.
    result = []
    with proc_lock:
        for row in rows:
            running = False
            entry = processes.get(row[0])
            if entry:
                try:
                    running = entry['process'].poll() is None
                except Exception:
                    running = False
            result.append((row[0], row[1], row[2], row[3], row[4],
                           'Running' if running else 'Stopped',
                           row[6] if running else None))
    return result

def is_file_running(file_id):
    """Return the real runtime state for a file; never trust a stale DB flag."""
    with proc_lock:
        entry = processes.get(file_id)
        if not entry:
            return False
        try:
            if entry['process'].poll() is None:
                return True
        except Exception:
            pass
        return False

def get_file_record(file_id):
    cur = conn.cursor()
    cur.execute("SELECT * FROM files WHERE id=?", (file_id,))
    return cur.fetchone()

def _delete_project_storage(rec):
    """Permanently delete a project's files and every DB artifact tied to it.

    This deliberately removes the active DB plus SQLite sidecar files
    (-wal/-shm/-journal). It also checks the exact project directory and the
    deterministic legacy DB resolver, so an old database cannot survive a
    My Files deletion and reappear on the next upload.
    """
    path = str(rec["path"] or "")
    candidates = set()

    saved_db = rec["db_path"] if "db_path" in rec.keys() else None
    if saved_db:
        candidates.add(os.path.abspath(str(saved_db)))

    try:
        resolved = _resolve_legacy_db_for_record(rec)
        if resolved:
            candidates.add(os.path.abspath(str(resolved)))
    except Exception:
        logger.exception("DB resolver failed while deleting file %s", rec["id"])

    # Collect DBs directly inside this exact project directory.
    project_dir = path if os.path.isdir(path) else os.path.dirname(path)
    if project_dir and os.path.isdir(project_dir):
        try:
            for name in os.listdir(project_dir):
                full = os.path.abspath(os.path.join(project_dir, name))
                if os.path.isfile(full) and name.lower().endswith((".db", ".sqlite", ".sqlite3")):
                    candidates.add(full)
        except OSError:
            pass

    removed_db = 0
    for db in list(candidates):
        # Never touch the bot's own metadata DB.
        if os.path.abspath(db) == os.path.abspath(DB_PATH):
            continue
        for artifact in (db, db + "-wal", db + "-shm", db + "-journal"):
            try:
                if os.path.isfile(artifact):
                    os.remove(artifact)
                    if artifact == db:
                        removed_db += 1
            except OSError as e:
                logger.warning("Could not delete DB artifact %s: %s", artifact, e)

    removed_disk = False
    try:
        if path and os.path.isdir(path):
            shutil.rmtree(path, ignore_errors=True)
            removed_disk = not os.path.exists(path)
        elif path and os.path.isfile(path):
            os.remove(path)
            removed_disk = True
    except Exception:
        logger.exception("Project disk delete failed for file %s", rec["id"])

    # Final pass: remove DB sidecars that may have been inside a directory
    # after the project tree was removed, but never remove metadata.db.
    for db in candidates:
        if os.path.abspath(db) == os.path.abspath(DB_PATH):
            continue
        for artifact in (db, db + "-wal", db + "-shm", db + "-journal"):
            try:
                if os.path.isfile(artifact):
                    os.remove(artifact)
            except OSError:
                pass

    return removed_disk, removed_db


def remove_file_record(file_id):
    with db_lock:
        cur = conn.cursor()
        cur.execute("DELETE FROM files WHERE id=?", (file_id,))
        conn.commit()

def record_run_start(file_id, pid, log_path):
    with db_lock:
        cur = conn.cursor()
        cur.execute("INSERT INTO runs (file_id,started_at,pid,log_path) VALUES (?,?,?,?)",
                    (file_id, datetime.utcnow().isoformat(), pid, log_path))
        conn.commit()
        return cur.lastrowid

def record_run_finish(run_id, exit_code):
    with db_lock:
        cur = conn.cursor()
        cur.execute("UPDATE runs SET finished_at=?,exit_code=? WHERE id=?",
                    (datetime.utcnow().isoformat(), exit_code, run_id))
        conn.commit()

def update_file_status(file_id, pid, status):
    with db_lock:
        cur = conn.cursor()
        cur.execute("UPDATE files SET pid=?,status=? WHERE id=?", (pid, status, file_id))
        conn.commit()

def update_user_joined(user_id, joined):
    with db_lock:
        cur = conn.cursor()
        cur.execute("UPDATE users SET joined_channel=? WHERE user_id=?", (1 if joined else 0, user_id))
        conn.commit()

# ── Access Check ───────────────────────────────────────────
def require_join(func):
    # Channel join verification disabled: users can use the bot directly.
    return func

# ── Process Store ─────────────────────────────────────────
processes = {}
proc_lock = threading.Lock()

# Project names entered through 📤 Upload File. The name is applied to
# the very next document uploaded by that user.
pending_upload_names = {}

# ── System Monitoring ─────────────────────────────────────
def get_system_load():
    try:
        return float(psutil.cpu_percent(interval=0.1)), float(psutil.virtual_memory().percent), len(processes)
    except Exception:
        return 0.0, 0.0, 0

def should_stop_due_to_load():
    cpu, mem, cnt = get_system_load()
    if cnt >= MAX_RUNNING_PROCESSES:
        return True, f"Too many running processes ({cnt}/{MAX_RUNNING_PROCESSES})"
    if cpu >= CPU_THRESHOLD:
        return True, f"High CPU load ({cpu}%)"
    if mem >= MEMORY_THRESHOLD:
        return True, f"High memory usage ({mem}%)"
    return False, None

# ── File Utilities ────────────────────────────────────────
def get_file_type(filename):
    if not filename: return "unknown"
    n = filename.lower()
    if n.endswith(".py"):   return "python"
    if n.endswith(".js"):   return "javascript"
    if n.endswith(".zip"):  return "zip"
    if any(n.endswith(e) for e in [".tar", ".tar.gz", ".tgz"]): return "archive"
    return "unknown"

def extract_archive(file_path, extract_dir):
    """Safe extraction: blocks zip-slip, symlinks, password zips and zip-bombs."""
    try:
        low = file_path.lower()
        if low.endswith(".zip"):
            safe_extract_zip(file_path, extract_dir)
        elif low.endswith((".tar.gz", ".tgz")):
            safe_extract_tar(file_path, extract_dir, "r:gz")
        elif low.endswith(".tar"):
            safe_extract_tar(file_path, extract_dir, "r")
        else:
            return False, "Unsupported archive format"
        return True, None
    except Exception as e:
        return False, str(e)

def find_main_file(directory):
    priority = ["main.py","bot.py","app.py","server.py","index.py","script.py",
                "main.js","bot.js","app.js","server.js","index.js","script.js"]
    for f in priority:
        p = os.path.join(directory, f)
        if os.path.isfile(p): return p
    for root, _, files in os.walk(directory):
        for f in priority:
            if f in files: return os.path.join(root, f)
    for root, _, files in os.walk(directory):
        for f in files:
            if f.endswith((".py", ".js")): return os.path.join(root, f)
    return None

# ── Robust dependency installer (v4) ─────────────────────────────────
_PIP_ENV = dict(os.environ, PIP_BREAK_SYSTEM_PACKAGES="1", PIP_DISABLE_PIP_VERSION_CHECK="1", PIP_NO_INPUT="1")
_pip_lock = threading.Lock()
_PKG_OK = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._\-]*(\[[A-Za-z0-9_,\-]+\])?(\s*(==|>=|<=|~=|!=|<|>)\s*[A-Za-z0-9.*+!_\-]+(\s*,\s*(==|>=|<=|~=|!=|<|>)\s*[A-Za-z0-9.*+!_\-]+)*)?$")
_PIP_LOG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "logs", "pip_install.log")

def _pip_log(msg):
    try:
        os.makedirs(os.path.dirname(_PIP_LOG_FILE), exist_ok=True)
        with open(_PIP_LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"[{datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")
        if os.path.getsize(_PIP_LOG_FILE) > 400_000:
            with open(_PIP_LOG_FILE, "r", encoding="utf-8", errors="replace") as f:
                tail = f.read()[-150_000:]
            with open(_PIP_LOG_FILE, "w", encoding="utf-8") as f:
                f.write(tail)
    except Exception:
        pass

def _ensure_pip():
    try:
        import pip  # noqa: F401
    except ImportError:
        try:
            subprocess.run([sys.executable, "-m", "ensurepip", "--upgrade"], capture_output=True, timeout=180)
        except Exception:
            pass

def _pip_install(pkgs, timeout=420):
    """Install packages. Tries normal, --break-system-packages and --user. -> (ok, error_tail)"""
    pkgs = [p for p in pkgs if p]
    if not pkgs:
        return True, ""
    _ensure_pip()
    base = [sys.executable, "-m", "pip", "install", "--disable-pip-version-check", "--no-input", "--prefer-binary"]
    last = ""
    with _pip_lock:
        for extra in ([], ["--break-system-packages"], ["--user"], ["--user", "--break-system-packages"]):
            try:
                r = subprocess.run(base + extra + pkgs, capture_output=True, text=True, timeout=timeout, env=_PIP_ENV)
                if r.returncode == 0:
                    importlib.invalidate_caches()
                    return True, ""
                last = (r.stderr or r.stdout or "")[-700:]
                low = last.lower()
                if "no matching distribution" in low or "could not find a version" in low:
                    break
            except subprocess.TimeoutExpired:
                last = "timeout"
                break
            except Exception as e:
                last = str(e)
    _pip_log(f"FAILED {' '.join(pkgs)[:200]} :: {last.strip()[-400:]}")
    return False, last

def _unpin(spec):
    return re.split(r"\s*(?:==|>=|<=|~=|!=|<|>)", spec, 1)[0].strip()

def _pip_install_many(specs):
    """Bulk first, then one by one, then without version pin. -> (installed, failed)"""
    specs = list(dict.fromkeys(specs))
    if not specs:
        return [], []
    ok, _ = _pip_install(specs)
    if ok:
        return specs, []
    done, failed = [], []
    for s in specs:
        ok, _ = _pip_install([s])
        if not ok and _unpin(s) != s:
            ok, _ = _pip_install([_unpin(s)])
        (done if ok else failed).append(s)
    return done, failed

def _clean_req_line(line):
    line = line.split(" #")[0].strip()
    if not line or line.startswith(("#", "-", "git+", "http://", "https://", ".", "/")) or "://" in line or "@" in line:
        return None
    base = line.split(";")[0].strip()
    marker = line.split(";", 1)[1] if ";" in line else ""
    if marker and not re.fullmatch(r"[A-Za-z0-9_.\s<>=!'\"(),]+", marker):
        return None
    return line if _PKG_OK.match(base) else None

def install_requirements_from_file(req_path, chat_id, file_name):
    if not os.path.exists(req_path):
        return False, "requirements.txt not found"
    if str(get_setting("auto_install", "1")).strip() != "1":
        return True, "Auto-install OFF"
    try:
        with open(req_path, encoding="utf-8", errors="replace") as f:
            reqs = [c for c in (_clean_req_line(l) for l in f) if c]
    except Exception as e:
        return False, f"requirements.txt read error: {e}"
    if not reqs:
        return True, "No requirements"
    done, failed = _pip_install_many(reqs)
    msg = f"Installed {len(done)} package(s)"
    if failed:
        msg += f", failed {len(failed)}: {', '.join(failed[:5])}"
    return not failed, msg

def extract_imports(file_path):
    imports = set()
    try:
        with open(file_path, encoding='utf-8') as f: content = f.read()
        tree = ast.parse(content)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for a in node.names: imports.add(a.name.split('.')[0])
            elif isinstance(node, ast.ImportFrom):
                if node.module and node.level == 0: imports.add(node.module.split('.')[0])
    except Exception as e:
        logger.error(f"Import parse error: {e}")
    return imports

_IMPORT_PIP_MAP = {
    'telebot': 'pyTelegramBotAPI', 'telegram': 'python-telegram-bot', 'pyrogram': 'pyrogram', 'telethon': 'telethon',
    'aiogram': 'aiogram', 'PIL': 'Pillow', 'yt_dlp': 'yt-dlp', 'youtube_dl': 'youtube_dl', 'cv2': 'opencv-python-headless',
    'Crypto': 'pycryptodome', 'Cryptodome': 'pycryptodomex', 'bs4': 'beautifulsoup4', 'yaml': 'PyYAML',
    'dotenv': 'python-dotenv', 'sklearn': 'scikit-learn', 'dateutil': 'python-dateutil', 'jwt': 'PyJWT',
    'googleapiclient': 'google-api-python-client', 'google_auth_oauthlib': 'google-auth-oauthlib', 'discord': 'discord.py',
    'flask': 'Flask', 'flask_cors': 'flask-cors', 'flask_sqlalchemy': 'Flask-SQLAlchemy', 'sqlalchemy': 'SQLAlchemy',
    'fastapi': 'fastapi', 'uvicorn': 'uvicorn', 'aiohttp': 'aiohttp', 'websockets': 'websockets', 'websocket': 'websocket-client',
    'lxml': 'lxml', 'pandas': 'pandas', 'numpy': 'numpy', 'openpyxl': 'openpyxl', 'matplotlib': 'matplotlib', 'scipy': 'scipy',
    'pymongo': 'pymongo', 'bson': 'pymongo', 'motor': 'motor', 'redis': 'redis', 'psycopg2': 'psycopg2-binary',
    'pymysql': 'PyMySQL', 'mysql': 'mysql-connector-python', 'aiosqlite': 'aiosqlite', 'aiofiles': 'aiofiles',
    'httpx': 'httpx', 'requests': 'requests', 'urllib3': 'urllib3', 'pytz': 'pytz', 'tzlocal': 'tzlocal', 'qrcode': 'qrcode',
    'gtts': 'gTTS', 'speech_recognition': 'SpeechRecognition', 'pydub': 'pydub', 'moviepy': 'moviepy', 'ffmpeg': 'ffmpeg-python',
    'instaloader': 'instaloader', 'tweepy': 'tweepy', 'openai': 'openai', 'anthropic': 'anthropic', 'selenium': 'selenium',
    'cachetools': 'cachetools', 'apscheduler': 'APScheduler', 'schedule': 'schedule', 'colorama': 'colorama',
    'termcolor': 'termcolor', 'rich': 'rich', 'tqdm': 'tqdm', 'emoji': 'emoji', 'humanize': 'humanize', 'pyfiglet': 'pyfiglet',
    'wikipedia': 'wikipedia', 'googletrans': 'googletrans==4.0.0rc1', 'deep_translator': 'deep-translator',
    'phonenumbers': 'phonenumbers', 'user_agents': 'user-agents', 'fake_useragent': 'fake-useragent', 'cloudscraper': 'cloudscraper',
    'socks': 'PySocks', 'nest_asyncio': 'nest-asyncio', 'uvloop': 'uvloop', 'orjson': 'orjson', 'ujson': 'ujson',
    'shortuuid': 'shortuuid', 'py7zr': 'py7zr', 'patoolib': 'patool', 'magic': 'python-magic', 'pytesseract': 'pytesseract',
    'speedtest': 'speedtest-cli', 'docx': 'python-docx', 'pptx': 'python-pptx', 'fitz': 'PyMuPDF', 'PyPDF2': 'PyPDF2',
    'reportlab': 'reportlab', 'jinja2': 'Jinja2', 'markdown': 'Markdown', 'tgcrypto': 'TgCrypto', 'pyshorteners': 'pyshorteners',
    'pexpect': 'pexpect', 'paramiko': 'paramiko', 'psutil': 'psutil', 'pyfiglet': 'pyfiglet', 'validators': 'validators',
}
# Generic project-local style names: never fetched from PyPI (typosquat / wrong-package risk).
_NEVER_PIP = {
    'config', 'configs', 'utils', 'util', 'helpers', 'helper', 'keep_alive', 'database', 'db', 'bot', 'main', 'handlers',
    'models', 'settings', 'constants', 'keyboards', 'states', 'functions', 'modules', 'plugins', 'core', 'lib', 'libs',
    'data', 'tools', 'commands', 'services', 'middlewares', 'filters', 'app', 'server', 'client', 'api', 'cogs', 'extensions',
    'strings', 'texts', 'messages', 'buttons', 'menu', 'admin', 'user', 'users', 'storage', 'cache', 'logger', 'logs',
    'bot_config', 'secrets', 'info', 'script', 'test', 'tests', 'common', 'shared', 'base', 'init', 'run', 'start',
}

def _have_module(name):
    try:
        return importlib.util.find_spec(name) is not None
    except (ImportError, ValueError, AttributeError):
        return False
    except Exception:
        return False

def _local_module_names(local_dir):
    names = set()
    if not local_dir or not os.path.isdir(local_dir):
        return names
    base_depth = local_dir.rstrip(os.sep).count(os.sep)
    for root, dirs, files in os.walk(local_dir):
        if root.count(os.sep) - base_depth >= 3:
            dirs[:] = []
        for d in dirs:
            names.add(d)
        for fn in files:
            if fn.endswith(".py"):
                names.add(fn[:-3])
    return names

def extract_project_imports(directory, main_file=None):
    imps = set()
    if main_file and os.path.isfile(main_file):
        imps |= extract_imports(main_file)
    if directory and os.path.isdir(directory):
        n = 0
        for root, dirs, files in os.walk(directory):
            dirs[:] = [d for d in dirs if d not in ("node_modules", ".git", "__pycache__", "venv", ".venv", "env")]
            for fn in files:
                if fn.endswith(".py"):
                    n += 1
                    if n > 300:
                        return imps
                    fp = os.path.join(root, fn)
                    try:
                        if os.path.getsize(fp) <= 2 * 1024 * 1024:
                            imps |= extract_imports(fp)
                    except OSError:
                        pass
    return imps

def install_missing_imports(imports, chat_id, file_name, local_dir=None):
    """Install missing third-party imports. Never raises; returns (ok, message)."""
    if str(get_setting("auto_install", "1")).strip() != "1":
        return True, "Auto-install OFF"
    stdlib = set(getattr(sys, "stdlib_module_names", ()))
    local = _local_module_names(local_dir)
    missing = [m for m in sorted(imports)
               if m and m not in stdlib and m not in local and m not in _NEVER_PIP
               and not m.startswith("_") and not _have_module(m)]
    if not missing:
        return True, "All required imports are available"
    specs = list(dict.fromkeys(_IMPORT_PIP_MAP.get(m, m) for m in missing))
    done, failed = _pip_install_many(specs)
    importlib.invalidate_caches()
    still = [m for m in missing if not _have_module(m)]
    # a module can legitimately differ from its package name; judge by import result when we can
    failed_names = [m for m in still if _IMPORT_PIP_MAP.get(m, m) in failed]
    msg = f"Auto-installed: {', '.join(done)}" if done else "Nothing new installed"
    if failed_names:
        msg += f"; failed: {', '.join(failed_names[:8])}"
    return not failed_names, msg

# ── Bot Instance ──────────────────────────────────────────
bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML")

_orig_process_new_updates = bot.process_new_updates
def _process_new_updates_v4(updates):
    try:
        for u in updates:
            m = getattr(u, "message", None)
            if m is not None and getattr(m, "text", None) in _UI_LABEL_MAP:
                m.text = _UI_LABEL_MAP[m.text]
    except Exception:
        pass
    return _orig_process_new_updates(updates)
bot.process_new_updates = _process_new_updates_v4

# ── Keyboards ─────────────────────────────────────────────
def premium_button_enabled():
    return str(get_setting("premium_button_enabled", "1")).strip().lower() in ("1", "true", "on", "yes")

def set_premium_button_enabled(enabled):
    set_setting("premium_button_enabled", "1" if enabled else "0")

def premium_button_label():
    return "ON 🟢" if premium_button_enabled() else "OFF 🔴"

def how_to_use_button_enabled():
    return str(get_setting("how_to_use_button_enabled", "1")).strip().lower() in ("1", "true", "on", "yes")

def set_how_to_use_button_enabled(enabled):
    set_setting("how_to_use_button_enabled", "1" if enabled else "0")

def how_to_use_button_label():
    return "ON 🟢" if how_to_use_button_enabled() else "OFF 🔴"

def main_menu_kb():
    kb = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    kb.add(KeyboardButton("📢 Updates Channel"))
    kb.add(KeyboardButton("📤 Upload File"), KeyboardButton("📁 My Files"))
    if how_to_use_button_enabled():
        kb.add(KeyboardButton("📖 How To Use Bot"))
    kb.add(KeyboardButton("⚡ Bot Speed"), KeyboardButton("📊 Statistics"))
    if premium_button_enabled():
        kb.add(KeyboardButton("💎 Premium"))
    kb.add(KeyboardButton("🎁 Refer & Earn"), KeyboardButton("👤 My Profile"))
    kb.add(KeyboardButton("🧰 My Tools"), KeyboardButton("📞 Contact Owner"))
    if _flag("clone_enabled", "1"):
        kb.add(KeyboardButton("🧬 Clone Bot — FREE"))
    return kb

def admin_panel_kb():
    kb = InlineKeyboardMarkup(row_width=2)
    kb.add(InlineKeyboardButton("➕ Add Admin", callback_data="admin_add_admin"),
           InlineKeyboardButton("➖ Remove Admin", callback_data="admin_remove_admin"))
    kb.add(InlineKeyboardButton("📋 List Admins", callback_data="admin_list_admins"))
    kb.add(InlineKeyboardButton("📊 Dashboard", callback_data="admin_dashboard"), InlineKeyboardButton("📈 Analytics", callback_data="admin_analytics"))
    kb.add(InlineKeyboardButton("🔎 Search User", callback_data="admin_search_user"), InlineKeyboardButton("👥 User Manager", callback_data="admin_manage_users"))
    kb.add(InlineKeyboardButton("📁 File Manager", callback_data="admin_manage_files"), InlineKeyboardButton("📦 Export Users", callback_data="admin_export_users"))
    kb.add(InlineKeyboardButton("⭐ Premium User File Delete", callback_data="admin_premium_file_delete_menu"))
    kb.add(InlineKeyboardButton("🆓 Free User File Delete", callback_data="admin_free_file_delete_menu"))
    kb.add(InlineKeyboardButton("🖥️ Processes", callback_data="admin_processes"), InlineKeyboardButton("⚡ Process On", callback_data="admin_process_on"))
    kb.add(InlineKeyboardButton("⏰ Auto Stop", callback_data="admin_auto_stop_menu"))
    kb.add(InlineKeyboardButton("📢 Advanced Broadcast", callback_data="admin_broadcast_menu"), InlineKeyboardButton("💬 Message User", callback_data="admin_message_user"))
    kb.add(InlineKeyboardButton("🗄️ DB Manager", callback_data="admin_db_manager"), InlineKeyboardButton("💾 DB Backup", callback_data="admin_backup"))
    kb.add(InlineKeyboardButton("👑 User Fills Set", callback_data="admin_user_files_set_menu"))
    kb.add(InlineKeyboardButton("💎 Premium Control", callback_data="admin_premium_menu"))
    kb.add(InlineKeyboardButton("🧬 Clone Settings (FREE)", callback_data="x3:clone_cfg"), InlineKeyboardButton("📡 Log Groups", callback_data="x3:fg"))
    kb.add(InlineKeyboardButton("👑 SUPER ADMIN TOOLS", callback_data="x3:menu"))
    kb.add(InlineKeyboardButton("📨 File Messages", callback_data="admin_file_messages"))
    kb.add(InlineKeyboardButton("📖 How To Use: " + how_to_use_button_label(), callback_data="admin_how_to_use_toggle"), InlineKeyboardButton("📖 Set How To Use Link", callback_data="admin_set_how_to_use"))
    kb.add(InlineKeyboardButton("🧹 Cleanup", callback_data="admin_cleanup"))
    kb.add(InlineKeyboardButton("📜 Admin Logs", callback_data="admin_logs"), InlineKeyboardButton("🖥️ System Status", callback_data="admin_system"))
    kb.add(InlineKeyboardButton("⚙️ Settings", callback_data="admin_settings"))
    _ext_admin_rows(kb)
    kb.add(InlineKeyboardButton("❌ Exit Admin", callback_data="admin_exit"))
    return kb
def file_actions_kb(file_id, is_running=False):
    kb = InlineKeyboardMarkup()
    if is_running:
        kb.row(InlineKeyboardButton("⏹ Stop",    callback_data=f"stop:{file_id}"),
               InlineKeyboardButton("🔁 Restart", callback_data=f"restart:{file_id}"))
    else:
        kb.row(InlineKeyboardButton("▶️ Start",   callback_data=f"start:{file_id}"),
               InlineKeyboardButton("🔁 Restart", callback_data=f"restart:{file_id}"))
    kb.row(
        InlineKeyboardButton("🗑 Delete",   callback_data=f"delete:{file_id}"),
        InlineKeyboardButton("📄 Logs",     callback_data=f"logs:{file_id}"),
        InlineKeyboardButton("⬇️ Download", callback_data=f"download:{file_id}")
    )
    kb.row(
        InlineKeyboardButton("🗄️ Upload .db", callback_data=f"upload_db:{file_id}"),
        InlineKeyboardButton("📥 Download .db", callback_data=f"download_db:{file_id}")
    )
    kb.row(InlineKeyboardButton("✏️ Change Main File", callback_data=f"change_main_file:{file_id}"))
    kb.row(InlineKeyboardButton("🔑 Change Token", callback_data=f"x_u:tok:{file_id}"),
           InlineKeyboardButton("🛡 Scan Report", callback_data=f"x_u:scan:{file_id}"),
           InlineKeyboardButton("📈 Live Stats", callback_data=f"x_u:stats:{file_id}"))
    kb.row(InlineKeyboardButton("⬅️ Back", callback_data="back_to_files"))
    return kb

# ── Paid Clone Bot Feature ─────────────────────────────────
def clone_price():
    try:
        return max(1.0, float(get_setting("clone_price", "50")))
    except Exception:
        return 50.0

def _auto_verify_clone_orders():
    """Paid clones were removed (clones are FREE via referrals) - kept as a no-op for the payment loop."""
    return

def admin_clone_price_receive(message):
    raw = (message.text or '').strip()
    if raw.lower() == '/cancel':
        bot.send_message(message.chat.id, '❌ Cancelled.', reply_markup=admin_panel_kb()); return
    try:
        value = float(raw)
        if value < 1 or value > 100000: raise ValueError
        set_setting('clone_price', str(value))
        bot.send_message(message.chat.id, f'✅ Clone Bot price set to ₹{value:g}.', reply_markup=admin_panel_kb())
    except ValueError:
        msg = bot.send_message(message.chat.id, '❌ Invalid price. ₹1 se ₹100000 tak amount bhejein, ya /cancel.')
        bot.register_next_step_handler(msg, admin_clone_price_receive)

def admin_clone_orders_screen(chat_id, message_id=None):
    with db_lock:
        rows = conn.execute("SELECT user_id,amount,order_id,gateway,payment_status,created_at FROM clone_orders ORDER BY id DESC LIMIT 20").fetchall()
    if not rows: body = 'Abhi koi Clone Bot order nahi hai.'
    else:
        body = '\n'.join(f"• User <code>{r[0]}</code> — ₹{float(r[1]):g} — <code>{html_lib.escape(str(r[2]))}</code> — {html_lib.escape(str(r[4]))}" for r in rows)
    _edit_or_send(chat_id, message_id, '🧬 <b>CLONE ORDERS (latest 20)</b>\n\n' + body, InlineKeyboardMarkup().add(InlineKeyboardButton('🔙 Admin Panel', callback_data='admin_back')))

# ── Handlers ──────────────────────────────────────────────
def _notify_new_user_to_admin(message):
    """New user alert: DM to Admin (switch) + text-only forward to every Log Group."""
    try:
        user = message.from_user
        if user.id == ADMIN_ID or user.id in admin_ids:
            return
        with db_lock:
            row = conn.execute("SELECT user_id FROM users WHERE user_id=?", (user.id,)).fetchone()
            total = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
            ref = conn.execute("SELECT referrer_id FROM referrals WHERE referred_id=?", (user.id,)).fetchone()
        if row:
            return
        username = f"@{user.username}" if user.username else "@Not set"
        when = datetime.now().strftime('%d-%m-%Y %I:%M:%S %p')
        if new_user_start_message_enabled():
            bot.send_message(
                ADMIN_ID,
                "🆕 <b>New User Started Bot</b>\n\n"
                f"👤 Name: <b>{html_lib.escape(user.first_name or 'User')}</b>\n"
                f"🆔 User ID: <code>{user.id}</code>\n"
                f"🔗 Username: <b>{html_lib.escape(username)}</b>\n"
                f"🕐 Started: <code>{when}</code>"
            )
        fwd_event("new_user",
            "🆕✨ <b>NEW USER JOINED</b> ✨🆕\n\n"
            f"👤 Name: <b>{html_lib.escape(user.first_name or 'User')}</b>\n"
            f"🔗 Username: <b>{html_lib.escape(username)}</b>\n"
            f"🆔 ID: <code>{user.id}</code>\n"
            + (f"🎁 Referred by: <code>{ref[0]}</code>\n" if ref else "")
            + f"👥 Total users: <b>{total + 1}</b>\n"
            f"🤖 Bot: @{html_lib.escape(_bot_username() or '')}\n🕐 {when}")
    except Exception as e:
        logger.error(f"New-user notification failed: {e}")

def _send_user_db_project_menu(chat_id, user_id, message_id=None):
    """Show the user's saved project names before sending its attached .db."""
    files = list_user_files(user_id)
    if not files:
        text = "🗄️ <b>Download .db</b>\n\n❌ Aapka koi project nahi hai."
        if message_id:
            _edit_or_send(chat_id, message_id, text, InlineKeyboardMarkup())
        else:
            bot.send_message(chat_id, text)
        return

    kb = InlineKeyboardMarkup(row_width=1)
    shown = 0
    for fid, fname, orig, uploaded, ftype, status, pid in files:
        rec = get_file_record(fid)
        if not rec:
            continue
        db_file = None
        saved_db = rec["db_path"] if "db_path" in rec.keys() else None
        if saved_db and os.path.isfile(str(saved_db)):
            db_file = os.path.abspath(str(saved_db))
        else:
            db_file = _resolve_legacy_db_for_record(rec)
            if db_file:
                _attach_resolved_db(rec, db_file)
        # Only show projects that actually have a deterministic DB.
        if db_file and os.path.isfile(db_file):
            kb.add(InlineKeyboardButton(
                f"🗄️ {orig}", callback_data=f"download_db:{fid}"
            ))
            shown += 1

    kb.add(InlineKeyboardButton("⬅️ Back Menu", callback_data="back_to_main"))
    if not shown:
        text = (
            "🗄️ <b>Download .db</b>\n\n"
            "❌ Kisi project ki .db file nahi mili.\n\n"
            "Agar project run hone ke baad .db create karta hai, pehle project ko Start/Restart karo."
        )
    else:
        text = "🗄️ <b>Select Project</b>\n\nJis project ki .db chahiye, uske naam par click karo:"
    if message_id:
        _edit_or_send(chat_id, message_id, text, kb)
    else:
        bot.send_message(chat_id, text, reply_markup=kb)

@bot.message_handler(commands=['start', 'help'])
def start_handler(message):
    user = message.from_user
    user_id = user.id
    if user_id not in admin_ids and maintenance_enabled():
        bot.send_message(message.chat.id, "🛠️ <b>Maintenance Mode</b>\n\nBot is temporarily under maintenance. Please try again later.")
        return
    if user_id not in admin_ids:
        cur = conn.cursor(); cur.execute("SELECT blocked FROM users WHERE user_id=?", (user_id,))
        row = cur.fetchone()
        if row and row[0]:
            bot.send_message(message.chat.id, "🚫 <b>You are blocked by Admin.</b>\n\nYou cannot use this bot.")
            return
    if user_id not in admin_ids and _flag("lock_signups", "0"):
        with db_lock:
            _ex = conn.execute("SELECT 1 FROM users WHERE user_id=?", (user_id,)).fetchone()
        if not _ex:
            bot.send_message(message.chat.id, "🔒 <b>New registrations are closed right now.</b>\n\nPlease try again later.")
            return
    # Send the Admin alert before the INSERT so it fires only for a truly new user.
    ref_capture(message)
    _notify_new_user_to_admin(message)

    with db_lock:
        cur = conn.cursor()
        now = datetime.utcnow().isoformat()
        cur.execute(
            """INSERT INTO users (user_id,username,joined_at,last_seen)
               VALUES (?,?,?,?)
               ON CONFLICT(user_id) DO UPDATE SET
                   username=excluded.username,
                   last_seen=excluded.last_seen""",
            (user_id, user.username or "", now, now)
        )
        conn.commit()

    if not force_join_gate(message.chat.id, user_id):
        return
    ref_reward_user(user_id)
    file_count = len(list_user_files(user_id))
    max_projects = effective_user_max_files(user_id)
    premium_active = is_premium(user_id)
    # Admin should use the same rank display as a normal user on /start.
    # Admin permissions are unchanged; only the visible rank is normalized.
    rank_text = "⭐ Premium User" if (premium_active and user_id not in admin_ids) else "🆓 Free User"
    username_text = f"@{user.username}" if user.username else "@Not set"
    expiry = premium_until(user_id)
    if premium_active and expiry:
        try:
            exp_dt = datetime.fromisoformat(expiry)
            left_seconds = max(0, int((exp_dt - datetime.utcnow()).total_seconds()))
            left_days = (left_seconds + 86399) // 86400
            expiry_text = f"{exp_dt.strftime('%d %b %Y, %I:%M %p')} UTC ({left_days} days left)"
        except Exception:
            expiry_text = "Active"
    else:
        expiry_text = "Not Active"

    welcome_text = f"""
╔══════════════════════════════╗
🚀 🔥 <b>24x7 Danger Hosting Bot</b>
<i>All Credit by {html_lib.escape(CREDIT_HANDLE)}</i>
╚══════════════════════════════╝

👋 Hey <b>{html_lib.escape(user.first_name or 'User')}</b> !! 🤝, welcome back!

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🆔 <b>ID:</b> <code>{user_id}</code>
🟢 <b>Username:</b> {html_lib.escape(username_text)}
🏆 <b>Rank:</b> {rank_text}
⏳ <b>Subscription expires:</b> {html_lib.escape(expiry_text)}
📂 <b>Projects:</b> {file_count} / {max_projects}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⚡ <b>What can I do for you?</b>
› Upload <code>.py</code> / <code>.js</code> scripts or <code>.zip</code> archives
› Run & manage your bots 24/7
› Auto-install missing packages

{_welcome_banner()}👇 <b>Tap a button below to get started!</b>
    """

    # Same profile-photo/logo behavior used by ARYAN PREMIUM HOSYING.py:
    # if the Telegram user has a profile photo, show it above the Start menu.
    profile_photo_id = None
    try:
        photos = bot.get_user_profile_photos(user_id, limit=1)
        if photos.photos:
            profile_photo_id = photos.photos[0][-1].file_id
    except Exception as e:
        logger.debug(f"Could not load profile photo for {user_id}: {e}")

    try:
        if profile_photo_id:
            bot.send_photo(
                message.chat.id, profile_photo_id, caption=welcome_text,
                reply_markup=main_menu_kb(), parse_mode="HTML"
            )
        else:
            bot.send_message(message.chat.id, welcome_text, reply_markup=main_menu_kb())
    except Exception as e:
        logger.error(f"Welcome photo/message error for {user_id}: {e}")
        try:
            bot.send_message(message.chat.id, welcome_text, reply_markup=main_menu_kb())
        except Exception:
            logger.exception("Welcome fallback failed")

@bot.message_handler(commands=['admin'])
def admin_command(message):
    if message.from_user.id not in admin_ids:
        bot.reply_to(message, "⛔ Not authorized.")
        return
    msg = bot.reply_to(message, "🔐 Enter the admin password:")
    bot.register_next_step_handler(msg, check_admin_password)

def how_to_use_link():
    return str(get_setting('how_to_use_link', 'https://t.me/your_channel') or '').strip()


# ── Premium / FamPay Payment System ─────────────────────────
def premium_price():
    try: return max(0.01,float(get_setting("premium_price","99")))
    except Exception: return 99.0

def premium_days():
    try: return max(1,int(get_setting("premium_days","30")))
    except Exception: return 30

def premium_file_limit():
    try: return max(1,int(get_setting("premium_file_limit","10")))
    except Exception: return 10

def get_premium_plans():
    default = [{"name":"1 Month","price":99.0,"days":30}]
    try:
        raw=get_setting("premium_plans","")
        plans=json.loads(raw) if raw else default
        if not isinstance(plans,list): return default
        clean=[]
        for item in plans:
            if not isinstance(item,dict): continue
            name=str(item.get("name","")).strip()
            price=float(item.get("price",0)); days=int(item.get("days",0))
            if name and price>0 and days>0:
                clean.append({"name":name[:50],"price":price,"days":days})
        return clean or default
    except Exception:
        return default

def save_premium_plans(plans):
    set_setting("premium_plans",json.dumps(plans,ensure_ascii=False))

def premium_plan(index):
    try: return get_premium_plans()[int(index)]
    except Exception: return None

def premium_until(user_id):
    cur=conn.cursor(); cur.execute("SELECT premium_until FROM users WHERE user_id=?",(user_id,)); r=cur.fetchone()
    return r["premium_until"] if r and r["premium_until"] else None

def is_premium(user_id):
    if user_id==ADMIN_ID: return True
    u=premium_until(user_id)
    try: return bool(u and datetime.fromisoformat(u)>datetime.utcnow())
    except Exception: return False

def premium_status(user_id):
    u=premium_until(user_id)
    if not u: return "FREE USER"
    try:
        left=int((datetime.fromisoformat(u)-datetime.utcnow()).total_seconds())
        if left<=0: return "FREE USER"
        d,h=left//86400,(left%86400)//3600
        return f"PREMIUM • {d}d {h}h left" if d else f"PREMIUM • {h}h left"
    except Exception: return "FREE USER"

def grant_premium(user_id,days=None,_fwd=True):
    days=int(days or premium_days()); now=datetime.utcnow(); old=premium_until(user_id)
    try: base=datetime.fromisoformat(old) if old and datetime.fromisoformat(old)>now else now
    except Exception: base=now
    until=(base+timedelta(days=days)).isoformat()
    with db_lock: conn.execute("UPDATE users SET premium_until=? WHERE user_id=?",(until,user_id)); conn.commit()
    if _fwd:
        try: _v3_fwd_premium(user_id, days, until)
        except Exception: logger.exception("premium forward failed")
    return until

def remove_premium(user_id):
    with db_lock: conn.execute("UPDATE users SET premium_until=NULL WHERE user_id=?",(user_id,)); conn.commit()

def effective_user_max_files(user_id):
    try:
        cur=conn.cursor(); cur.execute("SELECT max_files FROM users WHERE user_id=?",(user_id,)); r=cur.fetchone()
        if r and r["max_files"] is not None: return max(1,int(r["max_files"]))
    except Exception: pass
    return premium_file_limit() if is_premium(user_id) else effective_max_files()

def admin_premium_menu(chat_id,message_id=None, approval_enabled=None):
    upi=get_setting("fampay_upi","") or get_setting("fampay_upi_id","") or "NOT SET"
    api=get_setting("fampay_api_key","") or ""
    zap=get_setting("zapupi_zap_key","") or ""
    api_show=(api[:8]+"••••••••") if api else "NOT SET"
    zap_show=(zap[:8]+"••••••••") if zap else "NOT SET"
    plans=get_premium_plans()
    plan_lines=[f"{i}. <b>{html_lib.escape(p['name'])}</b> — ₹{p['price']:g} / {p['days']} days" for i,p in enumerate(plans,1)]
    if approval_enabled is None: approval_enabled=premium_python_approval_enabled()
    auto_delete=premium_expire_auto_delete_enabled()
    qr_expiry_minutes=int(get_setting("premium_qr_expiry_minutes","5") or 5)
    fam_on=str(get_setting("fampay_enabled","0"))=="1"
    zap_on=str(get_setting("zapupi_enabled","0"))=="1"
    text=("💎 <b>PREMIUM CONTROL</b>\n\n"
          "📋 <b>Premium Plans</b>\n" + "\n".join(plan_lines) +
          f"\n\n📁 Premium File Limit: <b>{premium_file_limit()}</b>"
          f"\n💳 FamPay: <b>{'ON 🟢' if fam_on else 'OFF 🔴'}</b>"
          f"\n🏦 ZapUPI: <b>{'ON 🟢' if zap_on else 'OFF 🔴'}</b>"
          f"\n🏦 UPI ID: <code>{html_lib.escape(str(upi))}</code>"
          f"\n🔑 FamPay API: <code>{html_lib.escape(api_show)}</code>"
          f"\n🔐 ZapUPI Key: <code>{html_lib.escape(zap_show)}</code>"
          f"\n🗑️ Premium Expire Auto Delete: <b>{'ON 🟢' if auto_delete else 'OFF 🔴'}</b>"
          f"\n⏱️ QR Code Expiry: <b>{qr_expiry_minutes} minutes</b>"
          f"\n📸 Payment Proofs: <code>{html_lib.escape(premium_payment_proofs_url() or 'NOT SET')}</code>"
          f"\n🔘 Premium Button: <b>{premium_button_label()}</b>")
    kb=InlineKeyboardMarkup(row_width=2)
    kb.add(InlineKeyboardButton("➕ Add Plan",callback_data="admin_premium_add_plan"), InlineKeyboardButton("✏️ Edit Plan",callback_data="admin_premium_edit_plan"))
    kb.add(InlineKeyboardButton("🗑 Remove Plan",callback_data="admin_premium_remove_plan"))
    kb.add(InlineKeyboardButton("💰 Set Price",callback_data="admin_premium_price"), InlineKeyboardButton("⏳ Set Days",callback_data="admin_premium_days"))
    kb.add(InlineKeyboardButton("📁 Set Premium Files",callback_data="admin_premium_files"))
    kb.add(InlineKeyboardButton(f"💵 FamPay {'ON 🟢' if fam_on else 'OFF 🔴'}",callback_data="admin_fampay_toggle"), InlineKeyboardButton(f"🏦 ZapUPI {'ON 🟢' if zap_on else 'OFF 🔴'}",callback_data="admin_zapupi_toggle"))
    kb.add(InlineKeyboardButton("🏦 Set UPI ID",callback_data="admin_premium_upi"), InlineKeyboardButton("🔑 Set FamPay API",callback_data="admin_premium_api"))
    kb.add(InlineKeyboardButton("🔐 Set ZapUPI Key",callback_data="admin_zapupi_key"))
    kb.add(InlineKeyboardButton("🐍 Premium Python Approval: " + ("ON 🟢" if approval_enabled else "OFF 🔴"), callback_data="admin_premium_python_approval_off" if approval_enabled else "admin_premium_python_approval_on"))
    kb.add(InlineKeyboardButton("🗑️ Premium Expire Auto Delete: " + ("ON 🟢" if auto_delete else "OFF 🔴"), callback_data="admin_premium_expire_delete_off" if auto_delete else "admin_premium_expire_delete_on"))
    kb.add(InlineKeyboardButton(f"⚙️ Set QR Code Expire Time: {qr_expiry_minutes} min", callback_data="admin_premium_qr_expiry"))
    kb.add(InlineKeyboardButton("📸 Set Premium Payment Proofs URL", callback_data="admin_premium_payment_proofs"))
    kb.add(InlineKeyboardButton(
        "💎 Premium Button: " + premium_button_label(),
        callback_data="admin_premium_button_off" if premium_button_enabled() else "admin_premium_button_on"
    ))
    kb.add(InlineKeyboardButton("➕ Add Premium",callback_data="admin_premium_add"), InlineKeyboardButton("➖ Remove Premium",callback_data="admin_premium_remove"))
    kb.add(InlineKeyboardButton("👥 Premium Users",callback_data="admin_premium_users"), InlineKeyboardButton("📜 Payment Logs",callback_data="admin_premium_payments"))
    kb.add(InlineKeyboardButton("🔙 Admin Panel",callback_data="admin_back"))
    _edit_or_send(chat_id,message_id,text,kb)

def premium_payment_proofs_url():
    """Return the admin-controlled Premium Payment Proofs URL."""
    return str(get_setting("premium_payment_proofs_url", "") or "").strip()

def admin_set_premium_payment_proofs_receive(message):
    raw = (message.text or "").strip()
    if raw.lower() == "/cancel":
        bot.send_message(message.chat.id, "❌ Cancelled.", reply_markup=admin_panel_kb())
        return
    if raw.lower() in ("/remove", "remove", "delete", "off", "none"):
        set_setting("premium_payment_proofs_url", "")
        log_admin("premium_payment_proofs_url", "REMOVED")
        bot.send_message(message.chat.id, "✅ <b>Premium Payment Proofs URL removed.</b>\n\nThe button will no longer be shown to users.", reply_markup=admin_panel_kb())
        return
    if not (raw.startswith("https://") or raw.startswith("http://") or raw.startswith("tg://")):
        bot.send_message(message.chat.id, "❌ Invalid URL. Send a full URL, for example:\n<code>https://t.me/yourproofchannel</code>\n\nOr /cancel.")
        return
    set_setting("premium_payment_proofs_url", raw)
    log_admin("premium_payment_proofs_url", raw)
    bot.send_message(message.chat.id, f"✅ <b>Premium Payment Proofs URL updated.</b>\n\n🔗 <code>{html_lib.escape(raw)}</code>", reply_markup=admin_panel_kb())


def _premium_state(uid):
    raw=get_setting(f"premium_order_{uid}","") or ""
    try: return json.loads(raw) if raw else None
    except Exception: return None

def _save_premium_state(uid,state):
    set_setting(f"premium_order_{uid}",json.dumps(state) if state else "")

def _fampay_api(): return str(get_setting("fampay_api_key","") or "").strip()
def _fampay_upi(): return str(get_setting("fampay_upi","") or get_setting("fampay_upi_id","") or "").strip()
def _fam_on(): return str(get_setting("fampay_enabled","0"))=="1"
def _zap_key(): return str(get_setting("zapupi_zap_key","") or "").strip()
def _zap_on(): return str(get_setting("zapupi_enabled","0"))=="1"

def _generate_premium_order_id(): return f"PREM{int(time.time())}{int.from_bytes(os.urandom(2),'big')%900+100}"

def _create_payment(uid, username, plan_idx, plan, gateway):
    order=_generate_premium_order_id()
    with db_lock:
        cur=conn.cursor()
        cur.execute("INSERT INTO premium_payments(user_id,username,plan_index,plan_name,amount,order_id,gateway,payment_status,purchase_time) VALUES(?,?,?,?,?,?,?,?,?)",
                    (uid,username or "",plan_idx,plan["name"],float(plan["price"]),order,gateway,"pending",datetime.utcnow().isoformat()))
        conn.commit()
        return cur.lastrowid, order

def _payment_row(pay_id):
    cur=conn.cursor(); cur.execute("SELECT * FROM premium_payments WHERE id=?",(pay_id,)); return cur.fetchone()

def _payment_by_order(order):
    cur=conn.cursor(); cur.execute("SELECT * FROM premium_payments WHERE order_id=?",(order,)); return cur.fetchone()

def _update_payment(pay_id, **fields):
    if not fields: return
    with db_lock:
        cols=[]; vals=[]
        for k,v in fields.items(): cols.append(f"{k}=?"); vals.append(v)
        vals.append(pay_id); conn.execute(f"UPDATE premium_payments SET {', '.join(cols)} WHERE id=?",vals); conn.commit()

def _create_fampay(order_id,amount,uid):
    # FamGateway QR generation
    api=_fampay_api()
    if not api: return False,"FamGateway API Key set nahi hai.",None
    try:
        r=requests.get(
            "https://famgateway.in/api/qr.php",
            params={
                "api_key":api,
                "amount":f"{float(amount):.2f}",
                "customer_name":f"Telegram User {uid}",
            },
            timeout=20,
        )
        raw=r.text or ""
        data=r.json()
        set_setting("fampay_debug_last_create",raw[:1500])
        if r.status_code != 200:
            return False,data.get("message") or f"FamGateway HTTP {r.status_code}",None
        if str(data.get("status","")).lower()!="success":
            return False,data.get("message") or "FamGateway QR generate nahi hua.",None
        d=data.get("data") or {}
        qr_url=d.get("qr_url")
        gateway_order=d.get("order_id") or order_id
        if not qr_url:
            return False,"FamGateway ne QR URL return nahi kiya.",None
        if not gateway_order:
            return False,"FamGateway ne order_id return nahi kiya.",None
        return True,d,gateway_order
    except Exception as e:
        set_setting("fampay_debug_last_create",f"[REQUEST FAILED] {e}")
        return False,str(e),None

def _check_fampay(gateway_order):
    """Check FamGateway order status using the same query-auth flow as cord.py."""
    api = _fampay_api()
    gateway_order = str(gateway_order or "").strip()
    if not gateway_order or not api:
        set_setting("fampay_debug_last_check", "[VERIFY FAILED] order_id/API key missing")
        return None

    def _success(data):
        if not isinstance(data, dict):
            return False
        vals=[]
        for k in ("status","payment_status","transaction_status","order_status","state"):
            if k in data: vals.append(data.get(k))
        for obj in (data.get("data"), data.get("result"), data.get("payment")):
            if isinstance(obj, dict):
                for k in ("status","payment_status","transaction_status","order_status","state"):
                    if k in obj: vals.append(obj.get(k))
                if obj.get("paid") is True or obj.get("is_paid") is True: return True
        if data.get("paid") is True or data.get("is_paid") is True: return True
        good={"success","successful","paid","completed","complete","confirmed","approved","credited","1","true"}
        return any(str(v).strip().lower() in good for v in vals)

    def _payload(data):
        if not isinstance(data,dict): return None
        for k in ("data","result","payment"):
            if isinstance(data.get(k),dict): return data[k]
        return data

    # cord.py uses this exact query-string authentication form.
    for url, params in (
        ("https://famgateway.in/api/verify-order.php", {"order_id":gateway_order,"api_key":api}),
        ("https://famgateway.in/api/checkout-status.php", {"order_id":gateway_order}),
    ):
        try:
            r=requests.get(url, params={**params,"_":int(time.time()*1000)},
                           headers={"Accept":"application/json","User-Agent":"ARYAN-MODS-BOT/1.0"}, timeout=15)
            raw=r.text or ""
            set_setting("fampay_debug_last_check",raw[:5000])
            try: data=r.json()
            except Exception: data=None
            if r.status_code==200 and _success(data):
                pay=_payload(data)
                if pay is not None:
                    resp_order=str(pay.get("order_id") or data.get("order_id") or "").strip()
                    if not resp_order or resp_order==gateway_order:
                        return pay
        except Exception as e:
            logger.warning("FamGateway verification error (%s): %s",url,e)
    return None

def _create_zapupi(order_id,amount,uid):
    key=_zap_key()
    if not key: return False,"ZapUPI Zap Key set nahi hai.",None
    payload={"zap_key":key,"amount":str(amount),"order_id":order_id,"remark":f"Premium Plan | UID {uid}"}
    base=str(get_setting("webhook_base_url","") or "").strip()
    if base:
        payload.update({"success_url":base.rstrip('/')+"/zapupi/success","failed_url":base.rstrip('/')+"/zapupi/failed","timeout_url":base.rstrip('/')+"/zapupi/timeout","webhook_url":base.rstrip('/')+"/zapupi/webhook"})
    try:
        r=requests.post("https://pay.zapupi.com/api/create-order",json=payload,timeout=20); raw=r.text; data=r.json(); set_setting("zapupi_debug_last_create",raw[:1500])
        if str(data.get("status","")).lower()!="success": return False,data.get("message") or "ZapUPI error",None
        return True,data.get("payment_url"),data.get("txn_id") or order_id
    except Exception as e:
        set_setting("zapupi_debug_last_create",f"[REQUEST FAILED] {e}"); return False,str(e),None

def _check_zapupi(order_id):
    key=_zap_key()
    if not key or not order_id: return None
    try:
        r=requests.post("https://pay.zapupi.com/api/order-status",json={"zap_key":key,"order_id":order_id},timeout=15); raw=r.text; data=r.json(); set_setting("zapupi_debug_last_check",raw[:1500])
        if str(data.get("status","")).lower()!="success": return None
        d=data.get("data") or {}
        return d if str(d.get("status","")).lower() in ("success","paid","completed","successful") or d.get("paid") is True else None
    except Exception as e:
        set_setting("zapupi_debug_last_check",f"[REQUEST FAILED] {e}"); return None

def _delete_premium_payment_message(row):
    """Delete the saved QR/payment Telegram post after Premium activation."""
    try:
        chat_id = row["payment_chat_id"]
        message_id = row["payment_message_id"]
    except Exception:
        try:
            chat_id = row[-2]
            message_id = row[-1]
        except Exception:
            return False

    if not chat_id or not message_id:
        return False

    try:
        bot.delete_message(int(chat_id), int(message_id))
        return True
    except Exception as e:
        logger.warning(
            "Could not auto-delete premium payment message chat=%s message=%s: %s",
            chat_id, message_id, e
        )
        return False

def _credit_payment(pay_id):
    row=_payment_row(pay_id)
    if not row or row[9]=="success": return False
    uid=int(row[1]); plan_name=str(row[4]); amount=float(row[5]); plan_idx=int(row[3] or 0); order=str(row[6]); gateway=str(row[7])
    plan=premium_plan(plan_idx) or {"name":plan_name,"days":premium_days(),"price":amount}
    until=grant_premium(uid,int(plan.get("days",premium_days())))
    _update_payment(pay_id,payment_status="success",premium_start=datetime.utcnow().isoformat(),premium_expiry=until)
    _save_premium_state(uid,None)

    # IMPORTANT: delete the original QR/payment post automatically.
    # This runs from the common credit path, so both Verify and background
    # auto-verification remove the same payment message.
    _delete_premium_payment_message(row)

    try:
        bot.send_message(uid,"🎉 <b>PREMIUM ACTIVATED!</b>\n\n"+f"📦 Plan: <b>{html_lib.escape(plan_name)}</b>\n💰 Amount: <b>₹{amount:g}</b>\n⏳ Valid until: <code>{until[:19]} UTC</code>\n📁 Premium files: <b>{premium_file_limit()}</b>",reply_markup=main_menu_kb())
    except Exception: pass
    try:
        bot.send_message(ADMIN_ID,f"💎 <b>Premium Payment Verified</b>\n\n👤 User: <code>{uid}</code>\n📦 Plan: <b>{html_lib.escape(plan_name)}</b>\n💰 Amount: <b>₹{amount:g}</b>\n🧾 Order: <code>{html_lib.escape(order)}</code>\n💳 Gateway: <b>{gateway}</b>")
    except Exception: pass
    return True

def _start_premium_payment(chat_id,user,idx,plan,gateway):
    uid=int(getattr(user,'id',user))
    username=getattr(user,'username',None)
    if username is None:
        try:
            cur=conn.cursor(); cur.execute("SELECT username FROM users WHERE user_id=?",(uid,)); rr=cur.fetchone(); username=rr[0] if rr else ""
        except Exception: username=""
    pay_id,order=_create_payment(uid,username,idx,plan,gateway)
    if gateway=="fampay":
        ok,result,gorder=_create_fampay(order,float(plan["price"]),uid)
        if not ok: _update_payment(pay_id,payment_status="failed"); bot.send_message(chat_id,f"❌ FamPay QR generate nahi hua.\n\n<code>{html_lib.escape(str(result))}</code>"); return
        # Use the gateway-generated order ID, exactly like Cord.py.
        real_order = str(gorder or order)
        _update_payment(pay_id,gateway_order_id=real_order,order_id=real_order)
        qr=result.get("qr_url")
        # Admin-controlled QR expiry. If the gateway provides an earlier
        # expiry, respect the gateway's earlier deadline as a safety limit.
        qr_minutes=int(get_setting("premium_qr_expiry_minutes","5") or 5)
        expiry_dt=datetime.utcnow()+timedelta(minutes=max(1,qr_minutes))
        expiry_raw = result.get("expires_at") or result.get("expires_at_ist") or result.get("expiry")
        gateway_expiry=None
        for _fmt in ("%d-%m-%Y %H:%M:%S", "%Y-%m-%d %H:%M:%S"):
            if expiry_raw:
                try: gateway_expiry=datetime.strptime(str(expiry_raw),_fmt); break
                except Exception: pass
        if gateway_expiry is not None and gateway_expiry < expiry_dt:
            expiry_dt=gateway_expiry
        _update_payment(pay_id,payment_expires_at=expiry_dt.isoformat())
        cap=("💎 <b>PREMIUM PAYMENT</b>\n\n"
             f"📦 Plan: <b>{html_lib.escape(plan['name'])}</b>\n"
             f"📁 File Upload Limit: <b>{premium_file_limit()} files</b>\n"
             f"💰 Amount: <b>₹{float(plan['price']):.2f}</b>\n"
             f"⏳ Premium: <b>{plan['days']} days</b>\n"
             f"🧾 Order ID: <code>{html_lib.escape(real_order)}</code>\n"
             f"⏳ QR CODE EXPIRE IN: <b>{max(1, int(((expiry_dt - datetime.utcnow()).total_seconds() + 59) // 60))} minutes</b>\n\n"
             "Scan QR → Pay.\n\n⏳ Payment status auto-check ho raha hai; payment successful hote hi Premium automatically activate ho jayega.")
        kb=InlineKeyboardMarkup(row_width=1)
        kb.add(InlineKeyboardButton("❌ Cancel Payment",callback_data=f"paycancel_{pay_id}"))
        try:
            sent = bot.send_photo(chat_id,qr,caption=cap,reply_markup=kb)
            _update_payment(
                pay_id,
                payment_chat_id=int(chat_id),
                payment_message_id=int(sent.message_id)
            )
        except Exception:
            kb2=InlineKeyboardMarkup(row_width=1)
            kb2.add(InlineKeyboardButton("🔗 Open QR",url=qr))
            kb2.add(InlineKeyboardButton("❌ Cancel Payment",callback_data=f"paycancel_{pay_id}"))
            sent = bot.send_message(chat_id,cap,reply_markup=kb2)
            _update_payment(
                pay_id,
                payment_chat_id=int(chat_id),
                payment_message_id=int(sent.message_id)
            )
    else:
        ok,url,zorder=_create_zapupi(order,float(plan["price"]),uid)
        if not ok: _update_payment(pay_id,payment_status="failed"); bot.send_message(chat_id,f"❌ ZapUPI payment link generate nahi hua.\n\n<code>{html_lib.escape(str(url))}</code>"); return
        _update_payment(pay_id,gateway_order_id=zorder)
        text=("💎 <b>PREMIUM PAYMENT</b>\n\n"+f"📦 Plan: <b>{html_lib.escape(plan['name'])}</b>\n📁 File Upload Limit: <b>{premium_file_limit()} files</b>\n💰 Amount: <b>₹{float(plan['price']):.2f}</b>\n⏳ Premium: <b>{plan['days']} days</b>\n🧾 Order ID: <code>{order}</code>\n\nPay Now dabao aur payment complete karo.\n\n⏳ Payment status auto-check ho raha hai; payment successful hote hi Premium automatically activate ho jayega.")
        kb=InlineKeyboardMarkup(row_width=1)
        kb.add(
            InlineKeyboardButton("💸 Pay Now",url=url),
            InlineKeyboardButton("❌ Cancel Payment",callback_data=f"paycancel_{pay_id}")
        )
        sent = bot.send_message(chat_id,text,reply_markup=kb)
        _update_payment(
            pay_id,
            payment_chat_id=int(chat_id),
            payment_message_id=int(sent.message_id)
        )

def premium_payment_method_screen(chat_id,uid,idx):
    plan=premium_plan(idx)
    if not plan: bot.send_message(chat_id,"❌ Plan not found."); return
    fam,zap=_fam_on() and bool(_fampay_api()), _zap_on() and bool(_zap_key())
    if not fam and not zap:
        bot.send_message(chat_id,"⚠️ Admin ne abhi koi payment gateway configure/ON nahi kiya."); return
    if fam and zap:
        kb=InlineKeyboardMarkup(row_width=1); kb.add(InlineKeyboardButton("📷 FamPay (UPI QR)",callback_data=f"premium_gateway:{idx}:fampay"),InlineKeyboardButton("🏦 ZapUPI (UPI Link)",callback_data=f"premium_gateway:{idx}:zapupi")); bot.send_message(chat_id,"💳 <b>Payment Method Choose Karo</b>",reply_markup=kb); return
    _start_premium_payment(chat_id,uid,idx,plan,"fampay" if fam else "zapupi")

def premium_generate_qr(chat_id,uid,plan=None):
    if plan is None: plan=get_premium_plans()[0]
    idx=get_premium_plans().index(plan) if plan in get_premium_plans() else 0
    premium_payment_method_screen(chat_id,uid,idx)

def premium_cancel(chat_id,uid,order,cbid):
    row=_payment_by_order(order)
    if not row or int(row[1])!=int(uid): bot.answer_callback_query(cbid,"❌ Order not found.",show_alert=True); return
    if row[9]=="success": bot.answer_callback_query(cbid,"❌ Paid order cannot be cancelled.",show_alert=True); return
    # Mark cancelled first so the auto-verifier can no longer credit this order.
    _update_payment(row[0],payment_status="cancelled"); _save_premium_state(uid,None)
    # Remove the QR/payment message immediately. This is the important part
    # when the user presses Cancel Payment.
    _delete_premium_payment_message(row)
    bot.answer_callback_query(cbid,"❌ Payment cancelled.")
    # Direct Start-style screen after cancellation.
    bot.send_message(chat_id,"🏠 <b>Start</b>\n\nAap main Start screen par aa gaye ho. 👇",reply_markup=main_menu_kb())

def _auto_verify_pending_payments():
    """Automatically verify pending FamGateway/ZapUPI payments and expire old QR orders."""
    try:
        cur=conn.cursor()
        # Check ALL pending premium payments. The configured QR expiry can be
        # longer than 25 minutes (up to 24 hours), so a 25-minute query window
        # could otherwise leave old QR orders unexpired and still verifiable.
        cur.execute("SELECT * FROM premium_payments WHERE payment_status='pending'")
        rows=cur.fetchall()
        for row in rows:
            pay_id=int(row[0]); gateway=str(row[7] or ""); gateway_order=str(row[8] or row[6] or "")
            # QR/payment expiry: use the Admin Premium Control setting.
            try:
                exp_raw=row[15] if len(row)>15 else None
                configured_minutes=int(get_setting("premium_qr_expiry_minutes","5") or 5)
                expiry=datetime.fromisoformat(exp_raw) if exp_raw else datetime.fromisoformat(str(row[10]))+timedelta(minutes=max(1,configured_minutes))
            except Exception:
                expiry=datetime.utcnow()+timedelta(minutes=5)
            if datetime.utcnow() >= expiry:
                _update_payment(pay_id,payment_status="expired")
                _delete_premium_payment_message(row)
                try:
                    minutes_used=int(get_setting("premium_qr_expiry_minutes","5") or 5)
                    bot.send_message(int(row[1]),f"⏳ <b>QR Code Expired!</b>\n\n{minutes_used}-minute payment window has expired. Please generate a new Premium QR.",reply_markup=main_menu_kb())
                except Exception: pass
                continue
            pdata=_check_fampay(gateway_order) if gateway=="fampay" else _check_zapupi(gateway_order)
            if pdata:
                _credit_payment(pay_id)
    except Exception:
        logger.exception("Premium auto verification sweep failed")

def premium_auto_verify_loop():
    # Start immediately and poll about once per second so successful payments
    # activate Premium faster without requiring a Verify button.
    # The gateway response time/rate limit can still determine the final speed.
    while True:
        _auto_verify_pending_payments()
        _auto_verify_clone_orders()
        time.sleep(3.0)

threading.Thread(target=premium_auto_verify_loop,daemon=True,name="premium-auto-verify").start()

def admin_premium_qr_expiry_receive(message):
    raw=(message.text or "").strip()
    if raw.lower()=="/cancel":
        bot.send_message(message.chat.id,"❌ Cancelled.",reply_markup=admin_panel_kb()); return
    try:
        minutes=int(raw)
        if minutes<1 or minutes>1440: raise ValueError
        set_setting("premium_qr_expiry_minutes",str(minutes))
        bot.send_message(message.chat.id,f"✅ <b>QR Code Expiry</b> set to <b>{minutes} minutes</b>.\n\nNew Premium QR payments will use this expiry time.",reply_markup=admin_panel_kb())
    except Exception:
        bot.send_message(message.chat.id,"❌ Invalid expiry. Send a whole number from <code>1</code> to <code>1440</code> minutes, or /cancel.")

def admin_premium_value(message,key,label,lo,hi,flt=False):
    raw=(message.text or "").strip()
    if raw.lower()=="/cancel":
        bot.send_message(message.chat.id,"❌ Cancelled.",reply_markup=admin_panel_kb()); return
    try:
        # Price/Days editing can target ANY plan: Plan No | Value.
        if key in ("premium_price","premium_days") and "|" in raw:
            a,b=[x.strip() for x in raw.split("|",1)]
            idx=int(a)-1
            v=float(b) if flt else int(b)
            if v < lo or (hi is not None and v > hi): raise ValueError
            plans=get_premium_plans()
            if idx<0 or idx>=len(plans): raise ValueError
            if key=="premium_price": plans[idx]["price"]=float(v)
            else: plans[idx]["days"]=int(v)
            save_premium_plans(plans)
            set_setting(key,str(v))
            bot.send_message(message.chat.id,
                f"✅ {label} updated for <b>Plan {idx+1}</b> to <b>{v}</b>.\n\n"
                "The updated value is now shown in Premium Control and to users.",
                reply_markup=admin_panel_kb())
            return

        v=float(raw) if flt else int(raw)
        if v < lo or (hi is not None and v > hi): raise ValueError
        set_setting(key,str(v))
        # Backward-compatible shortcut: a plain value edits the first plan.
        if key in ("premium_price","premium_days"):
            plans=get_premium_plans()
            if plans:
                if key=="premium_price": plans[0]["price"]=float(v)
                else: plans[0]["days"]=int(v)
                save_premium_plans(plans)
        bot.send_message(message.chat.id,f"✅ {label} set to <b>{v}</b> for Plan 1.",reply_markup=admin_panel_kb())
    except Exception:
        bot.send_message(message.chat.id,"❌ Invalid value. Use <code>Plan No | Value</code> or /cancel.")

def admin_premium_text(message,key,label):
    raw=(message.text or "").strip()
    if raw.lower()=="/cancel": bot.send_message(message.chat.id,"❌ Cancelled.",reply_markup=admin_panel_kb()); return
    if not raw: bot.send_message(message.chat.id,"❌ Empty value. Try again."); return
    set_setting(key,raw)
    if key=="fampay_upi": set_setting("fampay_upi_id",raw)
    bot.send_message(message.chat.id,f"✅ {label} updated.",reply_markup=admin_panel_kb())

def admin_premium_add(message):
    raw=(message.text or "").strip()
    if raw.lower()=="/cancel":
        bot.send_message(message.chat.id,"❌ Cancelled.",reply_markup=admin_panel_kb()); return
    try:
        parts=[x.strip() for x in raw.split("|")]
        if len(parts)!=2: raise ValueError
        uid=int(parts[0]); days=int(parts[1])
        if uid<=0 or days<1 or days>3650: raise ValueError
        until=grant_premium(uid,days)
        bot.send_message(message.chat.id,
            f"✅ <b>Premium Added</b>\n\n"
            f"👤 User ID: <code>{uid}</code>\n"
            f"⏳ Added Days: <b>{days}</b>\n"
            f"📅 Until: <code>{until[:19]} UTC</code>",
            reply_markup=admin_panel_kb())
        try:
            bot.send_message(uid,
                f"🎉 <b>Premium added by Admin!</b>\n\n"
                f"⏳ Added: <b>{days} days</b>\n"
                f"📅 Valid until: <code>{until[:19]} UTC</code>")
        except Exception: pass
    except Exception:
        bot.send_message(message.chat.id,
            "❌ Invalid format.\n\n"
            "Send: <code>User ID | Days</code>\n"
            "Example: <code>123456789 | 30</code>\n\n"
            "Days: 1–3650\n/cancel to abort")

def admin_premium_remove(message):
    try:
        uid=int((message.text or "").strip()); remove_premium(uid); bot.send_message(message.chat.id,f"✅ Premium removed from <code>{uid}</code>.",reply_markup=admin_panel_kb())
        try: bot.send_message(uid,"⚠️ <b>Your Premium was removed by Admin.</b>")
        except Exception: pass
    except Exception: bot.send_message(message.chat.id,"❌ Invalid User ID.")

def admin_premium_add_plan_receive(message):
    raw=(message.text or "").strip()
    if raw.lower()=="/cancel":
        bot.send_message(message.chat.id,"❌ Cancelled.",reply_markup=admin_panel_kb()); return
    try:
        parts=[x.strip() for x in raw.split("|")]
        if len(parts)!=3: raise ValueError
        name=parts[0]; price=float(parts[1]); days=int(parts[2])
        if not name or len(name)>50 or price<=0 or days<1 or days>3650: raise ValueError
        plans=get_premium_plans(); plans.append({"name":name,"price":price,"days":days}); save_premium_plans(plans)
        log_admin("premium_plan_add",f"{name}|{price}|{days}")
        bot.send_message(message.chat.id,f"✅ <b>Premium Plan Added</b>\n\n📦 Plan: <b>{html_lib.escape(name)}</b>\n💰 Price: <b>₹{price:g}</b>\n⏳ Days: <b>{days}</b>",reply_markup=admin_panel_kb())
    except Exception:
        bot.send_message(message.chat.id,"❌ Invalid format.\n\nSend like: <code>7 Days | 29 | 7</code>\n\nFormat: <b>Plan Name | Price | Days</b>\n/cancel to abort")

def admin_premium_edit_price_receive(message, plan_idx):
    raw=(message.text or "").strip()
    if raw.lower()=="/cancel":
        bot.send_message(message.chat.id,"❌ Cancelled.",reply_markup=admin_panel_kb()); return
    try:
        price=float(raw)
        plans=get_premium_plans()
        if plan_idx<0 or plan_idx>=len(plans) or price<=0 or price>10000000: raise ValueError
        plans[plan_idx]["price"]=price
        save_premium_plans(plans)
        set_setting("premium_price",str(price))
        log_admin("premium_plan_price_edit",f"{plan_idx+1}|{price}")
        bot.send_message(
            message.chat.id,
            f"✅ <b>Price Updated</b>\n\n📦 Plan: <b>{html_lib.escape(str(plans[plan_idx]['name']))}</b>\n💰 New Price: <b>₹{price:g}</b>",
            reply_markup=admin_panel_kb()
        )
    except Exception:
        bot.send_message(message.chat.id,"❌ Invalid price. Send numbers only, e.g. <code>99</code>\n/cancel to abort")


def admin_premium_edit_days_receive(message, plan_idx):
    raw=(message.text or "").strip()
    if raw.lower()=="/cancel":
        bot.send_message(message.chat.id,"❌ Cancelled.",reply_markup=admin_panel_kb()); return
    try:
        days=int(raw)
        plans=get_premium_plans()
        if plan_idx<0 or plan_idx>=len(plans) or days<1 or days>3650: raise ValueError
        plans[plan_idx]["days"]=days
        save_premium_plans(plans)
        set_setting("premium_days",str(days))
        log_admin("premium_plan_days_edit",f"{plan_idx+1}|{days}")
        bot.send_message(
            message.chat.id,
            f"✅ <b>Days Updated</b>\n\n📦 Plan: <b>{html_lib.escape(str(plans[plan_idx]['name']))}</b>\n⏳ New Days: <b>{days}</b>",
            reply_markup=admin_panel_kb()
        )
    except Exception:
        bot.send_message(message.chat.id,"❌ Invalid days. Send a number from <code>1</code> to <code>3650</code>.\n/cancel to abort")


def admin_premium_edit_name_receive(message, plan_idx):
    raw=(message.text or "").strip()
    if raw.lower()=="/cancel":
        bot.send_message(message.chat.id,"❌ Cancelled.",reply_markup=admin_panel_kb()); return
    try:
        name=raw
        plans=get_premium_plans()
        if plan_idx<0 or plan_idx>=len(plans) or not name or len(name)>50: raise ValueError
        plans[plan_idx]["name"]=name
        save_premium_plans(plans)
        log_admin("premium_plan_name_edit",f"{plan_idx+1}|{name}")
        bot.send_message(
            message.chat.id,
            f"✅ <b>Plan Name Updated</b>\n\n📦 New Name: <b>{html_lib.escape(name)}</b>",
            reply_markup=admin_panel_kb()
        )
    except Exception:
        bot.send_message(message.chat.id,"❌ Invalid plan name. Maximum 50 characters.\n/cancel to abort")


def admin_premium_edit_plan_receive(message):
    raw=(message.text or "").strip()
    if raw.lower()=="/cancel":
        bot.send_message(message.chat.id,"❌ Cancelled.",reply_markup=admin_panel_kb()); return
    try:
        parts=[x.strip() for x in raw.split("|")]
        if len(parts)!=4: raise ValueError
        idx=int(parts[0])-1; name=parts[1]; price=float(parts[2]); days=int(parts[3])
        plans=get_premium_plans()
        if idx<0 or idx>=len(plans) or not name or len(name)>50 or price<=0 or days<1 or days>3650:
            raise ValueError
        plans[idx]={"name":name,"price":price,"days":days}
        save_premium_plans(plans)
        log_admin("premium_plan_edit",f"{idx+1}|{name}|{price}|{days}")
        bot.send_message(message.chat.id,
            f"✅ <b>Premium Plan Updated</b>\n\n"
            f"📦 Plan: <b>{html_lib.escape(name)}</b>\n"
            f"💰 Price: <b>₹{price:g}</b>\n"
            f"⏳ Days: <b>{days}</b>\n\n"
            "The updated plan will now appear for users.",
            reply_markup=admin_panel_kb())
    except Exception:
        bot.send_message(message.chat.id,
            "❌ Invalid format.\n\n"
            "Use: <code>Plan No | Plan Name | Price | Days</code>\n"
            "Example: <code>1 | 1 Month | 99 | 30</code>\n/cancel to abort")

def admin_premium_remove_plan_receive(message):
    raw=(message.text or "").strip()
    if raw.lower()=="/cancel":
        bot.send_message(message.chat.id,"❌ Cancelled.",reply_markup=admin_panel_kb()); return
    try:
        idx=int(raw)-1; plans=get_premium_plans()
        if idx<0 or idx>=len(plans) or len(plans)==1: raise ValueError
        removed=plans.pop(idx); save_premium_plans(plans)
        log_admin("premium_plan_remove",f"{removed['name']}|{removed['price']}|{removed['days']}")
        bot.send_message(message.chat.id,f"🗑 <b>Premium Plan Removed</b>\n\n📦 {html_lib.escape(removed['name'])}",reply_markup=admin_panel_kb())
    except Exception:
        bot.send_message(message.chat.id,"❌ Invalid plan number, or at least one plan must remain.\n/cancel to abort")

def admin_user_files_set_receive(message, uid):
    if (message.text or '').strip() == '/cancel':
        bot.send_message(message.chat.id, '❌ Cancelled.', reply_markup=admin_panel_kb())
        return
    raw = (message.text or '').strip()
    try:
        n = int(raw)
        if n < 1:
            raise ValueError
        set_user_max_files(uid, n)
        log_admin('user_max_files', f'user={uid},limit={n}')
        bot.send_message(
            message.chat.id,
            f'✅ <b>User Fills Set</b> updated.\n\n👤 User ID: <code>{uid}</code>\n📁 Upload limit: <b>{n} files</b>',
            reply_markup=admin_panel_kb()
        )
    except Exception:
        bot.send_message(message.chat.id, '❌ Invalid value. Enter a positive number (1 or more), or /cancel.')

def reset_user_max_files(uid):
    """Remove this user's custom upload limit and restore the normal limit."""
    with db_lock:
        conn.execute("UPDATE users SET max_files=NULL WHERE user_id=?", (uid,))
        conn.commit()

def admin_user_files_limit_menu(chat_id, uid, message_id=None):
    """Show set/reset controls for one user's custom file limit."""
    cur = conn.cursor()
    cur.execute("SELECT username,max_files FROM users WHERE user_id=?", (uid,))
    u = cur.fetchone()
    if not u:
        _edit_or_send(chat_id, message_id, "❌ User not found.", admin_panel_kb())
        return
    custom = u["max_files"]
    current = custom if custom is not None else effective_user_max_files(uid)
    source = "CUSTOM SET" if custom is not None else "DEFAULT / PREMIUM"
    text = (
        "💀 <b>User Fills Set</b>\n\n"
        f"👤 User: <b>{html_lib.escape(u['username'] or str(uid))}</b>\n"
        f"🆔 ID: <code>{uid}</code>\n"
        f"📁 Current limit: <b>{current}</b>\n"
        f"🏷️ Source: <b>{source}</b>\n\n"
        "Choose an action below:"
    )
    kb = InlineKeyboardMarkup(row_width=2)
    kb.add(
        InlineKeyboardButton("✏️ Set Limit", callback_data=f"admin_user_files_set:{uid}"),
        InlineKeyboardButton("🗑️ Remove Limit", callback_data=f"admin_user_files_reset:{uid}")
    )
    kb.add(InlineKeyboardButton("🔙 User Fills Set", callback_data="admin_user_files_set_menu"))
    _edit_or_send(chat_id, message_id, text, kb)

def admin_set_how_to_use_link_receive(message):
    if (message.text or '').strip() == '/cancel':
        bot.send_message(message.chat.id, '❌ Cancelled.', reply_markup=admin_panel_kb())
        return
    link = (message.text or '').strip()
    if not (link.startswith('https://') or link.startswith('http://') or link.startswith('tg://')):
        bot.send_message(message.chat.id, '❌ Invalid link. Send a full URL, for example: https://t.me/yourchannel')
        return
    set_setting('how_to_use_link', link)
    log_admin('how_to_use_link', link)
    bot.send_message(message.chat.id, f'✅ How To Use link updated:\n{html_lib.escape(link)}', reply_markup=admin_panel_kb())

def admin_set_max_files_receive(message):
    if (message.text or '').strip() == '/cancel': bot.send_message(message.chat.id,'❌ Cancelled.'); return
    try:
        n=int((message.text or '').strip())
        if n < 1: raise ValueError
        set_setting('max_files_per_user',n); log_admin('max_files_per_user',n)
        bot.send_message(message.chat.id,f'✅ Max files per user set to <b>{n}</b>.',reply_markup=admin_panel_kb())
    except Exception: bot.send_message(message.chat.id,'❌ Invalid value. Enter a positive number (1 or more).')

# ── Advanced Admin Helpers ─────────────────────────────────
def admin_dashboard_text():
    cur=conn.cursor()
    cur.execute("SELECT COUNT(*) FROM users"); total=cur.fetchone()[0] or 0
    cur.execute("SELECT COUNT(*) FROM users WHERE blocked=1"); blocked=cur.fetchone()[0] or 0
    cutoff=(datetime.utcnow()-timedelta(hours=24)).isoformat()
    cur.execute("SELECT COUNT(*) FROM users WHERE last_seen>=?",(cutoff,)); active=cur.fetchone()[0] or 0
    cur.execute("SELECT COUNT(*) FROM files"); files=cur.fetchone()[0] or 0
    cur.execute("SELECT COUNT(*) FROM files WHERE approval_status='pending'"); pending=cur.fetchone()[0] or 0
    running=sum(1 for fid in list_process_ids() if is_file_running(fid))
    cpu,mem,_=get_system_load(); up=datetime.utcnow()-START_TIME
    return (f"🚀 <b>ADVANCED ADMIN DASHBOARD</b>\n\n👥 Users: <b>{total}</b>\n🟢 Active 24h: <b>{active}</b>\n🚫 Blocked: <b>{blocked}</b>\n📁 Files: <b>{files}</b>\n🟢 Running: <b>{running}</b>\n⏳ Pending Python: <b>{pending}</b>\n⚡ CPU: <b>{cpu:.1f}%</b>\n💾 RAM: <b>{mem:.1f}%</b>\n⏱ Uptime: <b>{up.days}d {up.seconds//3600}h {(up.seconds%3600)//60}m</b>\n🛡 Maintenance: <b>{'ON' if maintenance_enabled() else 'OFF'}</b>" + dashboard_extra_lines())

def list_process_ids():
    with proc_lock: return list(processes.keys())

def admin_analytics_text():
    cur=conn.cursor(); now=datetime.utcnow()
    periods=[('24h',now-timedelta(hours=24)),('7d',now-timedelta(days=7)),('30d',now-timedelta(days=30))]
    out=['📈 <b>BOT ANALYTICS</b>','']
    for label,dt in periods:
        iso=dt.isoformat()
        cur.execute("SELECT COUNT(*) FROM users WHERE joined_at>=?",(iso,)); joins=cur.fetchone()[0] or 0
        cur.execute("SELECT COUNT(*) FROM activity_logs WHERE created_at>=?",(iso,)); acts=cur.fetchone()[0] or 0
        cur.execute("SELECT COUNT(*) FROM files WHERE uploaded_at>=?",(iso,)); uploads=cur.fetchone()[0] or 0
        out.append(f"📅 <b>{label}</b> — New Users: {joins} | Uploads: {uploads} | Actions: {acts}")
    cur.execute("SELECT action,COUNT(*) c FROM activity_logs GROUP BY action ORDER BY c DESC LIMIT 8")
    rows=cur.fetchall(); out += ['', '🔥 <b>Top Activities</b>']
    out += [f"• {html_lib.escape(r['action'])}: {r['c']}" for r in rows] or ['• No activity yet']
    return '\n'.join(out)

def admin_search_user_result(chat_id, query):
    q=(query or '').strip().lstrip('@')
    cur=conn.cursor()
    if q.isdigit(): cur.execute("SELECT * FROM users WHERE user_id=?",(int(q),))
    else: cur.execute("SELECT * FROM users WHERE username LIKE ? ORDER BY last_seen DESC LIMIT 10",('%'+q+'%',))
    rows=cur.fetchall()
    if not rows: bot.send_message(chat_id,'❌ User not found.'); return
    kb=InlineKeyboardMarkup(row_width=1)
    text='🔎 <b>SEARCH RESULTS</b>\n\n'
    for u in rows:
        name=html_lib.escape(u['username'] or str(u['user_id']))
        text+=f"👤 <b>{name}</b> — <code>{u['user_id']}</code> — {'🚫 Blocked' if u['blocked'] else '🟢 Active'}\n"
        kb.add(InlineKeyboardButton(f"👤 Open {name[:20]}",callback_data=f"admin_profile:{u['user_id']}"))
    kb.add(InlineKeyboardButton('🔙 Back',callback_data='admin_back'))
    bot.send_message(chat_id,text,reply_markup=kb)

def admin_user_files_set_menu(chat_id, page=0, message_id=None):
    """Dedicated admin menu for setting an individual user's upload limit."""
    cur = conn.cursor()
    cur.execute("SELECT user_id,username,max_files FROM users ORDER BY user_id")
    users = cur.fetchall()
    per_page = 20
    total_pages = max(1, (len(users) + per_page - 1) // per_page)
    page = max(0, min(page, total_pages - 1))
    page_users = users[page * per_page:(page + 1) * per_page]

    text = f"👑 <b>User Fills Set</b> — Page {page + 1}/{total_pages}\\n\\n"
    text += "Select a user to set their maximum upload files (1-500).\\n"
    kb = InlineKeyboardMarkup(row_width=1)
    for u in page_users:
        uid = u["user_id"]
        name = html_lib.escape(u["username"] or str(uid))
        current = u["max_files"] if u["max_files"] is not None else effective_max_files()
        text += f"👤 <b>{name}</b> — Limit: <b>{current}</b>\\n"
        kb.add(InlineKeyboardButton(
            f"👑 MANAGE • {name[:20]}",
            callback_data=f"admin_user_files_manage:{uid}"
        ))
    if page > 0:
        kb.add(InlineKeyboardButton("⬅️ Prev", callback_data=f"admin_user_files_set_page:{page-1}"))
    if page < total_pages - 1:
        kb.add(InlineKeyboardButton("Next ➡️", callback_data=f"admin_user_files_set_page:{page+1}"))
    kb.add(InlineKeyboardButton("🔙 Back", callback_data="admin_back"))
    _edit_or_send(chat_id, message_id, text, kb)

def parse_duration(text):
    """Parse e.g. '30 minutes', '2 hours', '1 day'. Returns seconds."""
    raw = (text or '').strip().lower()
    if raw == '/cancel':
        return None
    import re
    m = re.fullmatch(r'(\d+(?:\.\d+)?)\s*(m|min|mins|minute|minutes|h|hr|hrs|hour|hours|d|day|days)', raw)
    if not m:
        raise ValueError("Use e.g. 30 minutes, 2 hours, or 1 day.")
    value = float(m.group(1)); unit = m.group(2)
    if value <= 0: raise ValueError("Duration must be greater than 0.")
    if unit.startswith('m'): seconds = value * 60
    elif unit.startswith('h'): seconds = value * 3600
    else: seconds = value * 86400
    if seconds > 365 * 86400: raise ValueError("Maximum duration is 365 days.")
    return int(seconds)

def format_deadline(iso_value):
    try:
        dt = datetime.fromisoformat(str(iso_value))
        now = datetime.utcnow()
        remaining = max(0, int((dt - now).total_seconds()))
        if remaining <= 0: return 'Expired'
        d, rem = divmod(remaining, 86400); h, rem = divmod(rem, 3600); m, _ = divmod(rem, 60)
        parts=[]
        if d: parts.append(f'{d}d')
        if h: parts.append(f'{h}h')
        if m and not d: parts.append(f'{m}m')
        return f"{', '.join(parts) or '<1m'} left • {dt.strftime('%Y-%m-%d %H:%M UTC')}"
    except Exception:
        return 'OFF'

def set_user_auto_stop(uid, seconds):
    deadline = (datetime.utcnow() + timedelta(seconds=seconds)).isoformat()
    with db_lock:
        conn.execute("UPDATE users SET auto_stop_at=? WHERE user_id=?", (deadline, uid)); conn.commit()
    return deadline

def clear_user_auto_stop(uid):
    with db_lock:
        conn.execute("UPDATE users SET auto_stop_at=NULL WHERE user_id=?", (uid,)); conn.commit()

def set_user_files_auto_stop(uid, seconds):
    """Set the same one-time auto-stop deadline on every file belonging to a user."""
    deadline = (datetime.utcnow() + timedelta(seconds=seconds)).isoformat()
    with db_lock:
        conn.execute("UPDATE files SET auto_stop_at=? WHERE user_id=?", (deadline, uid))
        conn.commit()
    return deadline

def clear_user_files_auto_stop(uid):
    with db_lock:
        conn.execute("UPDATE files SET auto_stop_at=NULL WHERE user_id=?", (uid,))
        conn.commit()

def set_file_auto_stop(file_id, seconds):
    deadline = (datetime.utcnow() + timedelta(seconds=seconds)).isoformat()
    with db_lock:
        conn.execute("UPDATE files SET auto_stop_at=? WHERE id=?", (deadline, file_id))
        conn.commit()
    return deadline

def clear_file_auto_stop(file_id):
    with db_lock:
        conn.execute("UPDATE files SET auto_stop_at=NULL WHERE id=?", (file_id,))
        conn.commit()

def set_global_auto_stop(seconds):
    deadline = (datetime.utcnow() + timedelta(seconds=seconds)).isoformat()
    set_setting('global_auto_stop_at', deadline)
    return deadline

def clear_global_auto_stop():
    set_setting('global_auto_stop_at', '')

def auto_stop_all_running(reason='Global auto-stop'):
    cur=conn.cursor(); cur.execute("SELECT id FROM files")
    stopped=0
    for row in cur.fetchall():
        fid=row['id']
        if is_file_running(fid):
            try: stop_file_process(fid); stopped += 1
            except Exception: logger.exception('Auto-stop failed for file %s', fid)
    return stopped

def auto_stop_user_running(uid):
    cur=conn.cursor(); cur.execute("SELECT id FROM files WHERE user_id=?", (uid,))
    stopped=0
    for row in cur.fetchall():
        if is_file_running(row['id']):
            try: stop_file_process(row['id']); stopped += 1
            except Exception: logger.exception('User auto-stop failed for file %s', row['id'])
    return stopped

def auto_stop_worker():
    """Background one-shot scheduler for global and per-user auto-stop deadlines."""
    while True:
        try:
            now = datetime.utcnow()
            global_at = get_setting('global_auto_stop_at', '')
            if global_at:
                try:
                    if datetime.fromisoformat(global_at) <= now:
                        stopped = auto_stop_all_running()
                        clear_global_auto_stop()
                        log_admin('global_auto_stop', f'stopped={stopped}')
                        try: bot.send_message(ADMIN_ID, f'⏰ <b>Global Auto Stop completed.</b>\n\n🛑 Files stopped: <b>{stopped}</b>\n\nUsers can start their files again manually.')
                        except Exception: pass
                except Exception: clear_global_auto_stop()
            cur=conn.cursor(); cur.execute("SELECT user_id,auto_stop_at FROM users WHERE auto_stop_at IS NOT NULL AND auto_stop_at!=''")
            expired=[]
            for r in cur.fetchall():
                try:
                    if datetime.fromisoformat(r['auto_stop_at']) <= now: expired.append(r['user_id'])
                except Exception:
                    expired.append(r['user_id'])
            for uid in expired:
                stopped=auto_stop_user_running(uid)
                clear_user_auto_stop(uid)
                log_admin('user_auto_stop', f'user={uid},stopped={stopped}')
                try: bot.send_message(uid, f'⏰ <b>Auto Stop completed.</b>\n\n🛑 Your running files were stopped automatically.\n\n▶️ You can start your files again from 📁 My Files.')
                except Exception: pass
            # Per-file deadlines: every file can have its own timer.
            cur=conn.cursor()
            cur.execute("SELECT id,user_id,orig_name,auto_stop_at FROM files WHERE auto_stop_at IS NOT NULL AND auto_stop_at!=''")
            expired_files=[]
            for r in cur.fetchall():
                try:
                    if datetime.fromisoformat(r['auto_stop_at']) <= now:
                        expired_files.append(r)
                except Exception:
                    expired_files.append(r)
            for r in expired_files:
                fid = r['id']
                uid = r['user_id']
                stopped = 0
                if is_file_running(fid):
                    try:
                        stop_file_process(fid)
                        stopped = 1
                    except Exception:
                        logger.exception('File auto-stop failed for file %s', fid)
                clear_file_auto_stop(fid)
                log_admin('file_auto_stop', f'file={fid},user={uid},stopped={stopped}')
                try:
                    bot.send_message(
                        uid,
                        f'⏰ <b>File Auto Stop completed.</b>\n\n'
                        f'📄 File: <b>{html_lib.escape(r["orig_name"] or str(fid))}</b>\n'
                        f'🛑 The file was stopped automatically.'
                    )
                except Exception:
                    pass
        except Exception:
            logger.exception('Auto-stop worker error')
        time.sleep(5)

def admin_auto_stop_users_menu(chat_id, page=0, message_id=None):
    """Select one user and apply one timer to all of that user's files."""
    cur = conn.cursor()
    cur.execute("SELECT user_id,username FROM users ORDER BY user_id")
    users = cur.fetchall()
    per_page = 20
    total_pages = max(1, (len(users) + per_page - 1) // per_page)
    page = max(0, min(page, total_pages - 1))
    page_users = users[page * per_page:(page + 1) * per_page]

    text = f"📂 <b>USER FILES AUTO STOP</b> — Page {page + 1}/{total_pages}\n\n"
    text += "Select a user. The timer will be applied to <b>ALL files</b> currently belonging to that user.\n"
    kb = InlineKeyboardMarkup(row_width=1)
    for u in page_users:
        uid = u["user_id"]
        name = html_lib.escape(u["username"] or str(uid))
        cur.execute("SELECT COUNT(*) FROM files WHERE user_id=?", (uid,))
        count = cur.fetchone()[0] or 0
        text += f"👤 <b>{name}</b> — 📁 {count} files\n"
        kb.add(InlineKeyboardButton(
            f"⏰ SET ALL • {name[:20]}",
            callback_data=f"admin_user_files_autostop:{uid}"
        ))
    if page > 0:
        kb.add(InlineKeyboardButton("⬅️ Prev", callback_data=f"admin_auto_stop_users_page:{page-1}"))
    if page < total_pages - 1:
        kb.add(InlineKeyboardButton("Next ➡️", callback_data=f"admin_auto_stop_users_page:{page+1}"))
    kb.add(InlineKeyboardButton("🔙 Auto Stop", callback_data="admin_auto_stop_menu"))
    _edit_or_send(chat_id, message_id, text, kb)


def admin_user_files_autostop_receive(message, uid):
    if (message.text or '').strip().lower() == '/cancel':
        bot.send_message(message.chat.id, '❌ Cancelled.', reply_markup=admin_panel_kb())
        return
    try:
        seconds = parse_duration(message.text)
        deadline = set_user_files_auto_stop(uid, seconds)
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM files WHERE user_id=?", (uid,))
        count = cur.fetchone()[0] or 0
        log_admin('user_files_auto_stop_set', f'user={uid},files={count},deadline={deadline}')
        bot.send_message(
            message.chat.id,
            f'✅ <b>All User Files Auto Stop set</b>\n\n'
            f'👤 User ID: <code>{uid}</code>\n'
            f'📁 Files updated: <b>{count}</b>\n'
            f'⏰ Duration: <b>{html_lib.escape(message.text.strip())}</b>\n'
            f'🕒 Deadline: <code>{deadline[:19]} UTC</code>\n\n'
            f'Every file of this user now has the same auto-stop deadline.',
            reply_markup=admin_panel_kb()
        )
    except ValueError as e:
        bot.send_message(
            message.chat.id,
            f'❌ {html_lib.escape(str(e))}\n\nExample: <code>30 minutes</code>, <code>2 hours</code>, <code>1 day</code>.'
        )
        msg = bot.send_message(message.chat.id, '⏰ Send duration again, or /cancel.')
        bot.register_next_step_handler(msg, admin_user_files_autostop_receive, uid)


def admin_file_autostop_receive(message, fid):
    if (message.text or '').strip().lower() == '/cancel':
        bot.send_message(message.chat.id, '❌ Cancelled.', reply_markup=admin_panel_kb())
        return
    try:
        seconds = parse_duration(message.text)
        deadline = set_file_auto_stop(fid, seconds)
        rec = get_file_record(fid)
        log_admin('file_auto_stop_set', f'file={fid},deadline={deadline}')
        bot.send_message(
            message.chat.id,
            f'✅ <b>File Auto Stop set</b>\n\n'
            f'📄 File: <b>{html_lib.escape(rec["orig_name"] if rec else str(fid))}</b>\n'
            f'⏰ Duration: <b>{html_lib.escape(message.text.strip())}</b>\n'
            f'🕒 Deadline: <code>{deadline[:19]} UTC</code>',
            reply_markup=admin_panel_kb()
        )
    except ValueError as e:
        bot.send_message(message.chat.id, f'❌ {html_lib.escape(str(e))}\n\nExample: <code>30 minutes</code>, <code>2 hours</code>, <code>1 day</code>.')
        msg = bot.send_message(message.chat.id, '⏰ Send duration again, or /cancel.')
        bot.register_next_step_handler(msg, admin_file_autostop_receive, fid)


def admin_auto_stop_menu(chat_id, message_id=None):
    g = get_setting('global_auto_stop_at', '')
    text = "⏰ <b>AUTO STOP CONTROL</b>\n\n"
    text += f"🌐 Global timer: <b>{html_lib.escape(format_deadline(g) if g else 'OFF')}</b>\n\n"
    text += "Set a one-time timer. When it expires, every currently running hosted file is stopped. Users can start their files again manually."
    kb=InlineKeyboardMarkup(row_width=2)
    kb.add(InlineKeyboardButton('🌐 Set Global Timer', callback_data='admin_global_autostop_set'))
    kb.add(InlineKeyboardButton('📂 User Files Timer', callback_data='admin_auto_stop_users'))
    if g: kb.add(InlineKeyboardButton('❌ Cancel Global Timer', callback_data='admin_global_autostop_clear'))
    kb.add(InlineKeyboardButton('🔙 Back', callback_data='admin_back'))
    _edit_or_send(chat_id, message_id, text, kb)

def admin_global_autostop_receive(message):
    if (message.text or '').strip().lower() == '/cancel':
        bot.send_message(message.chat.id, '❌ Cancelled.', reply_markup=admin_panel_kb()); return
    try:
        seconds=parse_duration(message.text)
        deadline=set_global_auto_stop(seconds)
        log_admin('global_auto_stop_set', deadline)
        bot.send_message(message.chat.id, f'✅ <b>Global Auto Stop ON</b>\n\n⏰ Files will automatically stop after <b>{html_lib.escape(message.text.strip())}</b>.\n🕒 Deadline: <code>{deadline[:19]} UTC</code>\n\nUsers can start their files again after they are stopped.', reply_markup=admin_panel_kb())
    except ValueError as e:
        bot.send_message(message.chat.id, f'❌ {html_lib.escape(str(e))}\n\nExample: <code>30 minutes</code>, <code>2 hours</code>, <code>1 day</code>.')
        msg=bot.send_message(message.chat.id, '⏰ Send duration again, or /cancel.')
        bot.register_next_step_handler(msg, admin_global_autostop_receive)

def admin_user_autostop_receive(message, uid):
    if (message.text or '').strip().lower() == '/cancel':
        bot.send_message(message.chat.id, '❌ Cancelled.', reply_markup=admin_panel_kb()); return
    try:
        seconds=parse_duration(message.text)
        deadline=set_user_auto_stop(uid, seconds)
        log_admin('user_auto_stop_set', f'user={uid},deadline={deadline}')
        bot.send_message(message.chat.id, f'✅ <b>User Auto Stop set</b>\n\n👤 User ID: <code>{uid}</code>\n⏰ Duration: <b>{html_lib.escape(message.text.strip())}</b>\n🕒 Deadline: <code>{deadline[:19]} UTC</code>\n\nAll files currently running for this user will stop at the deadline. The user can start them again manually.', reply_markup=admin_panel_kb())
    except ValueError as e:
        bot.send_message(message.chat.id, f'❌ {html_lib.escape(str(e))}\n\nExample: <code>30 minutes</code>, <code>2 hours</code>, <code>1 day</code>.')
        msg=bot.send_message(message.chat.id, '⏰ Send duration again, or /cancel.')
        bot.register_next_step_handler(msg, admin_user_autostop_receive, uid)

def admin_user_autostop_menu(chat_id, uid, message_id=None):
    cur=conn.cursor(); cur.execute('SELECT username,auto_stop_at FROM users WHERE user_id=?',(uid,)); u=cur.fetchone()
    if not u: _edit_or_send(chat_id,message_id,'❌ User not found.',admin_panel_kb()); return
    current=format_deadline(u['auto_stop_at']) if u['auto_stop_at'] else 'OFF'
    text=f"⏰ <b>USER AUTO STOP</b>\n\n👤 User: <b>{html_lib.escape(u['username'] or str(uid))}</b>\n🆔 ID: <code>{uid}</code>\n⏰ Current: <b>{html_lib.escape(current)}</b>\n\nSet a one-time timer for this user. At expiry, all their currently running files will be stopped. They can start them again manually."
    kb=InlineKeyboardMarkup(row_width=2)
    kb.add(InlineKeyboardButton('⏰ Set Timer',callback_data=f'admin_user_autostop_set:{uid}'))
    if u['auto_stop_at']: kb.add(InlineKeyboardButton('❌ Cancel Timer',callback_data=f'admin_user_autostop_clear:{uid}'))
    kb.add(InlineKeyboardButton('🔙 Profile',callback_data=f'admin_profile:{uid}'))
    _edit_or_send(chat_id,message_id,text,kb)

def admin_profile(chat_id, uid, message_id=None):
    cur=conn.cursor(); cur.execute("SELECT * FROM users WHERE user_id=?",(uid,)); u=cur.fetchone()
    if not u: _edit_or_send(chat_id,message_id,'❌ User not found.',admin_panel_kb()); return
    cur.execute("SELECT COUNT(*) FROM files WHERE user_id=?",(uid,)); fc=cur.fetchone()[0] or 0
    cur.execute("SELECT COUNT(*) FROM files WHERE user_id=? AND status='Running'",(uid,)); rc=cur.fetchone()[0] or 0
    custom_limit = u['max_files'] if 'max_files' in u.keys() else None
    limit_text = str(custom_limit) if custom_limit is not None else f"{effective_max_files()} (Global)"
    auto_stop_at = u['auto_stop_at'] if 'auto_stop_at' in u.keys() else None
    auto_text = format_deadline(auto_stop_at) if auto_stop_at else 'OFF'
    text=f"👤 <b>USER PROFILE</b>\n\n🆔 ID: <code>{uid}</code>\n👤 Username: <b>{html_lib.escape(u['username'] or 'None')}</b>\n📅 Joined: <code>{html_lib.escape(u['joined_at'] or '-')}</code>\n👀 Last Seen: <code>{html_lib.escape(u['last_seen'] or '-')}</code>\n📁 Files: <b>{fc}</b>\n📌 Upload Limit: <b>{limit_text}</b>\n🟢 Running: <b>{rc}</b>\n⏰ Auto Stop: <b>{html_lib.escape(auto_text)}</b>\n🔐 Status: <b>{'BLOCKED' if u['blocked'] else 'ACTIVE'}</b>"
    kb=InlineKeyboardMarkup(row_width=2)
    if uid!=ADMIN_ID: kb.add(InlineKeyboardButton('🔓 Unblock' if u['blocked'] else '🚫 Block',callback_data=f"admin_unblock_user:{uid}" if u['blocked'] else f"admin_block_user:{uid}"))
    kb.add(InlineKeyboardButton('💀 User Fills Set',callback_data=f'admin_user_files_set:{uid}'))
    if uid != ADMIN_ID:
        kb.add(InlineKeyboardButton('⏰ Set User Auto Stop', callback_data=f'admin_user_autostop:{uid}'))
    kb.add(InlineKeyboardButton('📂 Files',callback_data=f'admin_user_files:{uid}'),InlineKeyboardButton('🔙 Back',callback_data='admin_back'))
    _edit_or_send(chat_id,message_id,text,kb)

def admin_process_on(chat_id, message_id=None):
    """Show stopped, approved files and provide Start All."""
    cur = conn.cursor()
    cur.execute("SELECT id,orig_name,user_id,approval_status FROM files ORDER BY id DESC")

    stopped = []
    for r in cur.fetchall():
        if r['approval_status'] == 'approved' and not is_file_running(r['id']):
            stopped.append(r)

    text = (
        "⚡ <b>PROCESS ON</b>\n\n"
        f"🔴 Stopped Files: <b>{len(stopped)}</b>\n\n"
        + (
            "\n".join(
                f"🔴 <b>{html_lib.escape(r['orig_name'])}</b> — User <code>{r['user_id']}</code>"
                for r in stopped
            )
            or "✅ No stopped approved files."
        )
    )

    kb = InlineKeyboardMarkup(row_width=1)
    for r in stopped:
        kb.add(InlineKeyboardButton(
            f"▶️ START • {r['orig_name'][:25]}",
            callback_data=f"admin_start_file:{r['id']}"
        ))

    if stopped:
        kb.add(InlineKeyboardButton("🚀 START ALL", callback_data="admin_start_all"))

    kb.add(InlineKeyboardButton("🔙 Back", callback_data="admin_back"))
    _edit_or_send(chat_id, message_id, text, kb)


def admin_start_all(chat_id, message_id=None):
    """Start every stopped approved file."""
    cur = conn.cursor()
    cur.execute("SELECT id,approval_status FROM files ORDER BY id DESC")

    started = 0
    for r in cur.fetchall():
        if r['approval_status'] != 'approved' or is_file_running(r['id']):
            continue
        try:
            start_file_process(r['id'], chat_id)
            time.sleep(0.5)
            if is_file_running(r['id']):
                started += 1
        except Exception as e:
            logger.error(f"Start All error for file {r['id']}: {e}")

    log_admin("start_all", started)
    admin_process_on(chat_id, message_id)


def admin_processes(chat_id,message_id=None):
    cur=conn.cursor(); cur.execute("SELECT id,orig_name,user_id FROM files ORDER BY id DESC")
    rows=[]
    for r in cur.fetchall():
        if is_file_running(r['id']): rows.append(r)
    text=f"🖥️ <b>PROCESS MONITOR</b>\n\nRunning: <b>{len(rows)}</b>\n\n" + ('\n'.join(f"🟢 <b>{html_lib.escape(r['orig_name'])}</b> — User <code>{r['user_id']}</code>" for r in rows) or 'No running processes.')
    kb=InlineKeyboardMarkup(row_width=1)
    for r in rows: kb.add(InlineKeyboardButton(f"⏹ STOP • {r['orig_name'][:25]}",callback_data=f"admin_stop_file:{r['id']}"))
    if rows: kb.add(InlineKeyboardButton('🛑 STOP ALL',callback_data='admin_stop_all_confirm'))
    kb.add(InlineKeyboardButton('🔄 Refresh',callback_data='admin_processes'),InlineKeyboardButton('🔙 Back',callback_data='admin_back'))
    _edit_or_send(chat_id,message_id,text,kb)

def admin_system_text():
    cpu,mem,cnt=get_system_load(); du=shutil.disk_usage(BASE_DIR); up=datetime.utcnow()-START_TIME
    return f"🖥️ <b>SYSTEM STATUS</b>\n\n⚡ CPU: <b>{cpu:.1f}%</b>\n💾 RAM: <b>{mem:.1f}%</b>\n🧵 Managed Processes: <b>{cnt}</b>\n💽 Disk: <b>{du.used/du.total*100:.1f}%</b> used\n📦 Disk Free: <b>{du.free/(1024**3):.2f} GB</b>\n⏱ Uptime: <b>{up.days}d {up.seconds//3600}h {(up.seconds%3600)//60}m</b>\n🐍 Python: <code>{sys.version.split()[0]}</code>"

def admin_file_messages_menu(chat_id, message_id=None):
    premium_on = file_message_label("premium_file_message")
    free_on = file_message_label("free_file_message")
    text = (
        "📨 <b>FILE MESSAGE CONTROL</b>\n\n"
        "Yahan se decide karo kis user type ki uploaded file Admin ko milegi.\n\n"
        f"⭐ Premium User File Message: <b>{premium_on}</b>\n"
        f"🆓 Free User File Message: <b>{free_on}</b>\n\n"
        "🟢 ON = uploaded file Admin ko send hogi\n"
        "🔴 OFF = normal upload par Admin ko file nahi milegi"
    )
    kb = InlineKeyboardMarkup(row_width=1)
    kb.add(InlineKeyboardButton(f"⭐ Premium User File Message: {premium_on}", callback_data="admin_premium_file_message_toggle"))
    kb.add(InlineKeyboardButton(f"🆓 Free User File Message: {free_on}", callback_data="admin_free_file_message_toggle"))
    kb.add(InlineKeyboardButton("🔙 Admin Panel", callback_data="admin_back"))
    _edit_or_send(chat_id, message_id, text, kb)

def admin_settings_menu(chat_id,message_id=None):
    maxf=effective_max_files(); maint=maintenance_enabled(); appr=python_approval_enabled()
    new_user_msg=new_user_start_message_label()
    text=(f"⚙️ <b>BOT SETTINGS</b>\n\n"
          f"📁 Max files/user: <b>{maxf}</b>\n"
          f"🛡 Maintenance: <b>{'ON' if maint else 'OFF'}</b>\n"
          f"🐍 Python approval: <b>{'ON' if appr else 'OFF'}</b>\n"
          f"👤 New User Start Message: <b>{new_user_msg}</b>")
    kb=InlineKeyboardMarkup(row_width=2)
    kb.add(InlineKeyboardButton('📁 Set Max Files',callback_data='admin_set_max_files'),InlineKeyboardButton('🛡 Toggle Maintenance',callback_data='admin_toggle_maintenance'))
    kb.add(InlineKeyboardButton('🐍 Toggle Python Approval',callback_data='admin_toggle_python'))
    kb.add(InlineKeyboardButton(f'👤 User Start Message: {new_user_msg}',callback_data='admin_toggle_new_user_start'))
    kb.add(InlineKeyboardButton('🔙 Back',callback_data='admin_back'))
    _edit_or_send(chat_id,message_id,text,kb)

def admin_broadcast_menu(chat_id,message_id=None):
    kb=InlineKeyboardMarkup(row_width=1)
    kb.add(InlineKeyboardButton('📢 All Users',callback_data='admin_broadcast:all'))
    kb.add(InlineKeyboardButton('🟢 Active 24h',callback_data='admin_broadcast:active'))
    kb.add(InlineKeyboardButton('👤 Unblocked Only',callback_data='admin_broadcast:unblocked'))
    kb.add(InlineKeyboardButton('🔙 Back',callback_data='admin_back'))
    _edit_or_send(chat_id,message_id,'📢 <b>ADVANCED BROADCAST</b>\n\nSelect audience:',kb)

def broadcast_advanced_receive(message, mode):
    if message.content_type=='text' and (message.text or '').strip()=='/cancel': bot.send_message(message.chat.id,'❌ Cancelled.'); return
    cur=conn.cursor(); cutoff=(datetime.utcnow()-timedelta(hours=24)).isoformat()
    if mode=='active': cur.execute("SELECT user_id FROM users WHERE last_seen>=? AND blocked=0",(cutoff,))
    elif mode=='unblocked': cur.execute("SELECT user_id FROM users WHERE blocked=0")
    else: cur.execute("SELECT user_id FROM users")
    users=cur.fetchall(); ok=fail=0
    status=bot.send_message(message.chat.id,f'📢 Sending to <b>{len(users)}</b> users...')
    for r in users:
        try: bot.copy_message(r['user_id'],message.chat.id,message.message_id); ok+=1
        except Exception: fail+=1
        time.sleep(0.04)
    log_admin('broadcast',mode)
    bot.send_message(message.chat.id,f'✅ <b>Broadcast Done</b>\n\nAudience: {mode}\nSuccess: {ok}\nFailed: {fail}')

def admin_backup(chat_id):
    os.makedirs(os.path.join(DATA_DIR,'backups'),exist_ok=True)
    name=f"bot_backup_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.db"; path=os.path.join(DATA_DIR,'backups',name)
    with db_lock:
        src=sqlite3.connect(DB_PATH); dst=sqlite3.connect(path); src.backup(dst); dst.close(); src.close()
    with open(path,'rb') as f: bot.send_document(chat_id,f,caption=f'💾 Database backup: {name}')
    log_admin('database_backup',name)

def admin_logs_view(chat_id,message_id=None):
    cur=conn.cursor(); cur.execute("SELECT action,target,created_at FROM admin_logs ORDER BY id DESC LIMIT 15"); rows=cur.fetchall()
    text='📜 <b>ADMIN ACTIVITY LOG</b>\n\n' + ('\n'.join(f"• <b>{html_lib.escape(r['action'])}</b> | {html_lib.escape(r['target'] or '-')}\n  <code>{r['created_at'][:19]}</code>" for r in rows) or 'No logs yet.')
    kb=InlineKeyboardMarkup(); kb.add(InlineKeyboardButton('🧹 Clear Logs',callback_data='admin_clear_logs_confirm'),InlineKeyboardButton('🔙 Back',callback_data='admin_back'))
    _edit_or_send(chat_id,message_id,text,kb)

# ── Extra Advanced Admin Tools ─────────────────────────────
def admin_export_users(chat_id):
    path=os.path.join(TEMP_DIR,f"users_export_{int(time.time())}.csv")
    try:
        cur=conn.cursor(); cur.execute("SELECT user_id,username,joined_at,last_seen,blocked,joined_channel FROM users ORDER BY joined_at DESC"); rows=cur.fetchall()
        with open(path,"w",newline="",encoding="utf-8") as f:
            w=csv.writer(f); w.writerow(["user_id","username","joined_at","last_seen","blocked","joined_channel"])
            for r in rows: w.writerow([r["user_id"],r["username"] or "",r["joined_at"] or "",r["last_seen"] or "",r["blocked"] or 0,r["joined_channel"] or 0])
        with open(path,"rb") as f: bot.send_document(chat_id,f,caption=f"📦 Users Export • {len(rows)} users")
        log_admin("export_users",len(rows))
    finally:
        try: os.remove(path)
        except Exception: pass

def admin_message_user_receive(message):
    if (message.text or '').strip()=='/cancel': bot.send_message(message.chat.id,'❌ Cancelled.',reply_markup=admin_panel_kb()); return
    q=(message.text or '').strip().lstrip('@'); cur=conn.cursor()
    if q.isdigit(): cur.execute("SELECT user_id,username FROM users WHERE user_id=?",(int(q),))
    else: cur.execute("SELECT user_id,username FROM users WHERE username LIKE ? LIMIT 1",('%'+q+'%',))
    u=cur.fetchone()
    if not u: bot.send_message(message.chat.id,'❌ User not found.',reply_markup=admin_panel_kb()); return
    prompt=bot.send_message(message.chat.id,f"💬 Send message for <b>{html_lib.escape(u['username'] or str(u['user_id']))}</b>.\n/cancel to abort")
    bot.register_next_step_handler(prompt,lambda m: admin_message_user_send(m,int(u['user_id'])))

def admin_message_user_send(message,uid):
    if message.content_type=='text' and (message.text or '').strip()=='/cancel': bot.send_message(message.chat.id,'❌ Cancelled.',reply_markup=admin_panel_kb()); return
    try:
        bot.copy_message(uid,message.chat.id,message.message_id); log_admin('message_user',uid)
        bot.send_message(message.chat.id,f'✅ Message sent to <code>{uid}</code>.',reply_markup=admin_panel_kb())
    except Exception as e: bot.send_message(message.chat.id,f'❌ Failed: {html_lib.escape(str(e))}',reply_markup=admin_panel_kb())

def admin_restart_all_confirm(chat_id,message_id):
    kb=InlineKeyboardMarkup(row_width=2); kb.add(InlineKeyboardButton('⚠️ YES, RESTART ALL',callback_data='admin_restart_all'),InlineKeyboardButton('❌ Cancel',callback_data='admin_back'))
    _edit_or_send(chat_id,message_id,'⚠️ <b>Restart All Hosted Bots?</b>\n\nEvery currently running hosted process will be restarted.',kb)

def admin_restart_all(chat_id,message_id):
    ids=list_process_ids(); stopped=started=0
    for fid in ids:
        try: stop_file_process(fid); stopped+=1
        except Exception: pass
    time.sleep(1)
    for fid in ids:
        try:
            rec=get_file_record(fid)
            if rec and rec['approval_status']=='approved': start_file_process(fid,chat_id); started+=1
        except Exception: pass
    log_admin('restart_all',f'stopped={stopped},started={started}')
    _edit_or_send(chat_id,message_id,f'🔄 <b>Restart All Complete</b>\n\nStopped: <b>{stopped}</b>\nRestart requested: <b>{started}</b>',admin_panel_kb())

def admin_cleanup_dead_runs(chat_id):
    cutoff=(datetime.utcnow()-timedelta(days=30)).isoformat()
    with db_lock:
        deleted=conn.execute('DELETE FROM runs WHERE finished_at IS NOT NULL AND finished_at<?',(cutoff,)).rowcount; conn.commit()
    log_admin('cleanup_runs',deleted); bot.send_message(chat_id,f'🧹 Removed <b>{deleted}</b> old run records.',reply_markup=admin_panel_kb())

# ── Automatic Premium Expiry Cleanup ───────────────────────
def cleanup_expired_premium_files():
    """Handle expired Premium according to the Admin's Auto Delete setting."""
    now = datetime.utcnow().isoformat()
    try:
        with db_lock:
            rows = conn.execute(
                "SELECT user_id FROM users WHERE user_id != ? AND premium_until IS NOT NULL AND premium_until <= ?",
                (ADMIN_ID, now)
            ).fetchall()

        auto_delete = premium_expire_auto_delete_enabled()

        for row in rows:
            uid = int(row["user_id"])
            files = conn.execute(
                "SELECT id,path,orig_name FROM files WHERE user_id=? ORDER BY id", (uid,)
            ).fetchall()

            deleted = 0
            stopped = 0

            for rec in files:
                fid = int(rec["id"])
                try:
                    if is_file_running(fid):
                        stop_file_process(fid)
                        stopped += 1
                except Exception:
                    logger.exception("Premium expiry stop failed for %s", fid)

                if auto_delete:
                    try:
                        path = rec["path"]
                        if path and os.path.isdir(path):
                            shutil.rmtree(path, ignore_errors=True)
                        elif path and os.path.isfile(path):
                            os.remove(path)
                    except Exception:
                        logger.exception("Premium expiry disk delete failed for %s", fid)

                    with db_lock:
                        conn.execute("DELETE FROM runs WHERE file_id=?", (fid,))
                        conn.execute("DELETE FROM files WHERE id=?", (fid,))
                        conn.commit()
                    deleted += 1

            # Clear expiry flag so the watcher does not process the same user again.
            with db_lock:
                conn.execute(
                    "UPDATE users SET premium_until=NULL WHERE user_id=? AND premium_until IS NOT NULL AND premium_until<=?",
                    (uid, now)
                )
                conn.commit()

            log_activity(
                uid,
                "premium_expired_auto_cleanup" if auto_delete else "premium_expired_auto_delete_off",
                f"deleted={deleted}, stopped={stopped}, files={len(files)}"
            )

            try:
                if auto_delete:
                    bot.send_message(
                        uid,
                        "⚠️ <b>Premium Expired</b>\n\n"
                        f"🗑️ <b>{deleted}</b> hosted file(s) were automatically deleted by Admin setting."
                    )
                else:
                    bot.send_message(
                        uid,
                        "⚠️ <b>Premium Expired</b>\n\n"
                        f"🛑 <b>{stopped}</b> running file(s) were stopped.\n"
                        "📁 Your files were kept because <b>Premium Expire Auto Delete is OFF</b>."
                    )
            except Exception:
                pass

            try:
                bot.send_message(
                    ADMIN_ID,
                    "🚨 <b>PREMIUM EXPIRED</b>\n\n"
                    f"👤 User ID: <code>{uid}</code>\n"
                    f"📁 Files: <b>{len(files)}</b>\n"
                    f"🛑 Processes stopped: <b>{stopped}</b>\n"
                    f"🗑️ Auto Delete: <b>{'ON 🟢' if auto_delete else 'OFF 🔴'}</b>\n"
                    f"📌 Deleted now: <b>{deleted}</b>"
                )
            except Exception:
                logger.exception("Admin premium expiry notification failed for %s", uid)
    except Exception:
        logger.exception("Premium expiry cleanup failed")


def premium_expiry_cleanup_loop():
    time.sleep(10)
    while True:
        cleanup_expired_premium_files()
        time.sleep(60)


# Premium expiry watcher: checks every minute and waits for Admin to delete expired files.
premium_expiry_cleanup_started = True
threading.Thread(target=premium_expiry_cleanup_loop, daemon=True, name="premium-expiry-cleanup").start()


# ── Safe Telegram callback helper ───────────────────────────
def _safe_answer_callback(call_or_id, text="", show_alert=False):
    """Answer a Telegram callback without crashing if it was already answered/expired."""
    try:
        callback_id = call_or_id.id if hasattr(call_or_id, "id") else call_or_id
        bot.answer_callback_query(callback_id, text=text or "", show_alert=show_alert)
        return True
    except Exception as e:
        logger.warning("Callback answer skipped: %s", e)
        return False

# ── Premium User Callbacks ─────────────────────────────────
@bot.callback_query_handler(func=lambda c: c.data.startswith("premium_"))
def premium_callback(call):
    uid=call.from_user.id; chat_id=call.message.chat.id; data=call.data
    try:
        if data == "premium_proofs_unset":
            bot.answer_callback_query(call.id, "📸 Payment proofs link is not configured yet.", show_alert=True)
            return
        if data=="premium_back": bot.answer_callback_query(call.id); bot.delete_message(chat_id,call.message.message_id); return
        if data=="premium_buy":
            plans=get_premium_plans(); premium_payment_method_screen(chat_id,uid,0); bot.answer_callback_query(call.id); return
        if data.startswith("premium_plan:"):
            idx=int(data.split(":",1)[1]); premium_payment_method_screen(chat_id,uid,idx); bot.answer_callback_query(call.id); return
        if data.startswith("premium_gateway:"):
            _,idx,gateway=data.split(":",2); plan=premium_plan(int(idx))
            if not plan: bot.answer_callback_query(call.id,"❌ Plan not found.",show_alert=True); return
            if gateway=="fampay" and not (_fam_on() and _fampay_api()): bot.answer_callback_query(call.id,"❌ FamPay unavailable.",show_alert=True); return
            if gateway=="zapupi" and not (_zap_on() and _zap_key()): bot.answer_callback_query(call.id,"❌ ZapUPI unavailable.",show_alert=True); return
            bot.answer_callback_query(call.id,"⏳ Creating payment..."); _start_premium_payment(chat_id,call.from_user,int(idx),plan,gateway); return
        bot.answer_callback_query(call.id,"Unknown action")
    except Exception:
        logger.exception("Premium callback error"); bot.answer_callback_query(call.id,"❌ Error",show_alert=True)

@bot.callback_query_handler(func=lambda c: bool(c.data) and c.data.startswith("paycancel_"))
def premium_payment_callback(call):
    # Cancel is intentionally handled by its own callback before the generic
    # callback handler. Database cancellation MUST succeed even if Telegram
    # cannot delete the old QR message.
    try:
        pay_id = int(str(call.data).split("_", 1)[1])
        row = _payment_row(pay_id)
        if not row:
            _safe_answer_callback(call, "❌ Payment order not found.", show_alert=True)
            return
        if int(row[1]) != int(call.from_user.id):
            _safe_answer_callback(call, "❌ This payment is not yours.", show_alert=True)
            return
        if str(row[9] or "") == "success":
            _safe_answer_callback(call, "❌ Payment already completed.", show_alert=True)
            return

        # 1) CANCEL IN DATABASE FIRST. This prevents the 3-second auto
        # verifier from ever crediting this order after the user cancels.
        _update_payment(pay_id, payment_status="cancelled")
        _save_premium_state(int(call.from_user.id), None)

        # 2) Acknowledge the button immediately. Telegram message deletion is
        # separate and must never prevent the cancellation above.
        _safe_answer_callback(call, "❌ Payment cancelled.")

        # 3) Delete the exact message containing the Cancel button.
        try:
            bot.delete_message(int(call.message.chat.id), int(call.message.message_id))
        except Exception as e:
            logger.warning("Cancel: QR message delete failed: %s", e)

        # 4) Also try the stored payment message as a fallback.
        try:
            stored_chat = row[13] if len(row) > 13 else None
            stored_msg = row[14] if len(row) > 14 else None
            if stored_chat and stored_msg and (int(stored_chat) != int(call.message.chat.id) or int(stored_msg) != int(call.message.message_id)):
                bot.delete_message(int(stored_chat), int(stored_msg))
        except Exception as e:
            logger.warning("Cancel: stored QR message delete failed: %s", e)

        # 5) Return directly to Start.
        bot.send_message(
            int(call.message.chat.id),
            "🏠 <b>Start</b>\n\n❌ <b>Payment cancelled successfully.</b>\n\nAapka Premium payment order cancel kar diya gaya hai.",
            reply_markup=main_menu_kb()
        )
    except Exception:
        logger.exception("Payment cancellation callback error")
        _safe_answer_callback(call, "❌ Cancellation error", show_alert=True)

# ── Admin Management / Exit Cleanup ───────────────────────
def add_admin_db(admin_id):
    """Persistently promote a user to Admin. OWNER_ID cannot be duplicated."""
    admin_id = int(admin_id)
    if admin_id <= 0:
        return False
    with db_lock:
        conn.execute("INSERT OR IGNORE INTO admins (user_id) VALUES (?)", (admin_id,))
        conn.commit()
    admin_ids.add(admin_id)
    return True


def remove_admin_db(admin_id):
    """Remove a non-owner Admin from persistent storage and memory."""
    admin_id = int(admin_id)
    if admin_id == OWNER_ID:
        return False
    with db_lock:
        cur = conn.cursor()
        cur.execute("DELETE FROM admins WHERE user_id=?", (admin_id,))
        conn.commit()
    admin_ids.discard(admin_id)
    return True


def _delete_all_admin_files_on_exit(admin_id):
    """Permanently delete every hosted project owned by this admin when Exit Admin is pressed."""
    cur = conn.cursor()
    cur.execute("SELECT id, path, orig_name, db_path FROM files WHERE user_id=?", (admin_id,))
    rows = cur.fetchall()
    deleted = 0
    stopped = 0
    disk_removed = 0

    for row in rows:
        fid = int(row["id"])
        path = row["path"]
        db_path = row["db_path"] if "db_path" in row.keys() else None
        try:
            if is_file_running(fid):
                stop_file_process(fid)
                stopped += 1
        except Exception:
            logger.exception("Failed stopping admin file %s during Exit Admin", fid)
        try:
            if db_path and os.path.isfile(str(db_path)):
                os.remove(str(db_path))
            if path and os.path.isdir(path):
                shutil.rmtree(path, ignore_errors=True)
                if not os.path.exists(path):
                    disk_removed += 1
            elif path and os.path.isfile(path):
                os.remove(path)
                disk_removed += 1
        except Exception:
            logger.exception("Failed deleting admin file path %s", path)
        with db_lock:
            conn.execute("DELETE FROM runs WHERE file_id=?", (fid,))
            conn.execute("DELETE FROM files WHERE id=?", (fid,))
            conn.commit()
        deleted += 1

    # Also remove any orphaned upload folder for this admin, without touching DB/other users.
    admin_upload_dir = os.path.join(UPLOADS_DIR, str(admin_id))
    if os.path.isdir(admin_upload_dir):
        try:
            shutil.rmtree(admin_upload_dir, ignore_errors=True)
        except Exception:
            logger.exception("Failed removing admin upload directory %s", admin_upload_dir)

    log_admin("admin_exit_cleanup", f"admin={admin_id},files={deleted},stopped={stopped},disk_removed={disk_removed}")
    return deleted, stopped, disk_removed


def _show_admins(chat_id, message_id=None):
    lines = []
    for aid in sorted(admin_ids):
        role = "👑 Owner" if aid == OWNER_ID else "🛡️ Admin"
        lines.append(f"• <code>{aid}</code> — {role}")
    text = "👑 <b>Admin List</b>\n\n" + ("\n".join(lines) if lines else "No admins configured.")
    _edit_or_send(chat_id, message_id, text, admin_panel_kb())


def _add_admin_receive(message):
    if message.from_user.id != OWNER_ID:
        bot.reply_to(message, "⚠️ Owner only.")
        return
    raw = (message.text or "").strip()
    if raw.lower() == "/cancel":
        bot.send_message(message.chat.id, "❌ Add Admin cancelled.", reply_markup=admin_panel_kb())
        return
    try:
        new_admin_id = int(raw)
        if new_admin_id <= 0:
            raise ValueError
        if new_admin_id == OWNER_ID:
            bot.reply_to(message, "⚠️ Owner is already the main Owner.")
            return
        if new_admin_id in admin_ids:
            bot.reply_to(message, f"⚠️ <code>{new_admin_id}</code> is already an Admin.", parse_mode="HTML")
            return
        add_admin_db(new_admin_id)
        bot.reply_to(message, f"✅ <b>Admin Added</b>\n\n🆔 <code>{new_admin_id}</code>", parse_mode="HTML", reply_markup=admin_panel_kb())
        try:
            bot.send_message(new_admin_id, "🎉 <b>You are now an Admin.</b>\n\nUse /admin to open the Admin Panel.", parse_mode="HTML")
        except Exception:
            pass
    except ValueError:
        msg = bot.reply_to(message, "⚠️ Invalid User ID. Send only the numeric ID, or /cancel.")
        bot.register_next_step_handler(msg, _add_admin_receive)


def _remove_admin_receive(message):
    if message.from_user.id != OWNER_ID:
        bot.reply_to(message, "⚠️ Owner only.")
        return
    raw = (message.text or "").strip()
    if raw.lower() == "/cancel":
        bot.send_message(message.chat.id, "❌ Remove Admin cancelled.", reply_markup=admin_panel_kb())
        return
    try:
        remove_id = int(raw)
        if remove_id <= 0:
            raise ValueError
        if remove_id == OWNER_ID:
            bot.reply_to(message, "⚠️ Owner ko remove nahi kiya ja sakta.")
            return
        if remove_id not in admin_ids:
            bot.reply_to(message, f"⚠️ <code>{remove_id}</code> Admin nahi hai.", parse_mode="HTML")
            return
        remove_admin_db(remove_id)
        bot.reply_to(message, f"✅ <b>Admin Removed</b>\n\n🆔 <code>{remove_id}</code>", parse_mode="HTML", reply_markup=admin_panel_kb())
        try:
            bot.send_message(remove_id, "ℹ️ Your Admin access has been removed.", parse_mode="HTML")
        except Exception:
            pass
    except ValueError:
        msg = bot.reply_to(message, "⚠️ Invalid User ID. Send only the numeric ID, or /cancel.")
        bot.register_next_step_handler(msg, _remove_admin_receive)

# ── Admin Callbacks ───────────────────────────────────────
@bot.callback_query_handler(func=lambda c: c.data.startswith("admin_"))
def admin_panel_callback(call):
    if call.from_user.id not in admin_ids:
        bot.answer_callback_query(call.id, "Not authorized.")
        return
    data    = call.data
    chat_id = call.message.chat.id

    if data == "admin_clone_price":
        bot.answer_callback_query(call.id)
        msg = bot.send_message(chat_id, f"🧬 Current Clone Bot price: ₹{clone_price():g}\nNew price bhejein (₹1–₹100000), ya /cancel:")
        bot.register_next_step_handler(msg, admin_clone_price_receive)
        return
    if data == "admin_clone_orders":
        admin_clone_orders_screen(chat_id, call.message.message_id)
        bot.answer_callback_query(call.id)
        return

    if data == "admin_add_admin":
        if call.from_user.id != OWNER_ID:
            bot.answer_callback_query(call.id, "⚠️ Owner only.", show_alert=True)
            return
        bot.answer_callback_query(call.id)
        msg = bot.send_message(chat_id, "➕ <b>Add Admin</b>\n\nSend User ID to promote to Admin.\n/cancel to abort", parse_mode="HTML")
        bot.register_next_step_handler(msg, _add_admin_receive)
        return
    if data == "admin_remove_admin":
        if call.from_user.id != OWNER_ID:
            bot.answer_callback_query(call.id, "⚠️ Owner only.", show_alert=True)
            return
        bot.answer_callback_query(call.id)
        msg = bot.send_message(chat_id, "➖ <b>Remove Admin</b>\n\nSend Admin User ID to remove.\n/cancel to abort", parse_mode="HTML")
        bot.register_next_step_handler(msg, _remove_admin_receive)
        return
    if data == "admin_list_admins":
        _show_admins(chat_id, call.message.message_id)
        bot.answer_callback_query(call.id)
        return
    if data == "admin_dashboard":
        _edit_or_send(chat_id, call.message.message_id, admin_dashboard_text(), admin_panel_kb()); bot.answer_callback_query(call.id); return
    if data == "admin_analytics":
        kb=InlineKeyboardMarkup(); kb.add(InlineKeyboardButton("🔄 Refresh",callback_data="admin_analytics"),InlineKeyboardButton("🔙 Back",callback_data="admin_back"))
        _edit_or_send(chat_id,call.message.message_id,admin_analytics_text(),kb); bot.answer_callback_query(call.id); return
    if data == "admin_search_user":
        msg=bot.send_message(chat_id,"🔎 Send user ID or @username:\n\n/cancel to abort")
        bot.register_next_step_handler(msg, lambda m: admin_search_user_result(m.chat.id,m.text) if (m.text or '').strip()!='/cancel' else bot.send_message(m.chat.id,'❌ Cancelled.'))
        bot.answer_callback_query(call.id); return
    if data == "admin_export_users":
        try: admin_export_users(chat_id); bot.answer_callback_query(call.id,"Export sent")
        except Exception as e: bot.answer_callback_query(call.id,"Export failed"); bot.send_message(chat_id,f"❌ Export failed: {html_lib.escape(str(e))}")
        return
    if data == "admin_message_user":
        msg=bot.send_message(chat_id,"💬 Send user ID or @username:\n\n/cancel to abort"); bot.register_next_step_handler(msg,admin_message_user_receive); bot.answer_callback_query(call.id); return
    if data == "admin_restart_all_confirm":
        admin_restart_all_confirm(chat_id,call.message.message_id); bot.answer_callback_query(call.id); return
    if data == "admin_restart_all":
        bot.answer_callback_query(call.id,"Restarting..."); admin_restart_all(chat_id,call.message.message_id); return
    if data == "admin_user_files_set_menu":
        admin_user_files_set_menu(chat_id, 0, call.message.message_id)
        bot.answer_callback_query(call.id)
        return
    if data.startswith("admin_user_files_set_page:"):
        page = int(data.split(':')[1])
        admin_user_files_set_menu(chat_id, page, call.message.message_id)
        bot.answer_callback_query(call.id)
        return
    if data == "admin_auto_stop_menu":
        admin_auto_stop_menu(chat_id, call.message.message_id); bot.answer_callback_query(call.id); return
    if data == "admin_auto_stop_users":
        admin_auto_stop_users_menu(chat_id, 0, call.message.message_id)
        bot.answer_callback_query(call.id)
        return
    if data.startswith("admin_auto_stop_users_page:"):
        admin_auto_stop_users_menu(chat_id, int(data.split(':')[1]), call.message.message_id)
        bot.answer_callback_query(call.id)
        return
    if data.startswith("admin_user_files_autostop:"):
        uid = int(data.split(':')[1])
        msg = bot.send_message(
            chat_id,
            f"📂 <b>User Files Auto Stop</b>\n\n👤 User ID: <code>{uid}</code>\n"
            "This will set the SAME timer on every file of this user.\n\n"
            "Send duration: <code>30 minutes</code>, <code>2 hours</code>, or <code>1 day</code>.\n"
            "/cancel to abort"
        )
        bot.register_next_step_handler(msg, admin_user_files_autostop_receive, uid)
        bot.answer_callback_query(call.id)
        return
    if data == "admin_global_autostop_set":
        msg=bot.send_message(chat_id, "⏰ <b>Global Auto Stop</b>\n\nSend duration, e.g. <code>30 minutes</code>, <code>2 hours</code>, <code>1 day</code>.\n/cancel to abort")
        bot.register_next_step_handler(msg, admin_global_autostop_receive); bot.answer_callback_query(call.id); return
    if data == "admin_global_autostop_clear":
        clear_global_auto_stop(); log_admin('global_auto_stop_clear'); admin_auto_stop_menu(chat_id, call.message.message_id); bot.answer_callback_query(call.id, 'Timer cancelled.'); return
    if data.startswith("admin_user_autostop:"):
        uid=int(data.split(':')[1]); admin_user_autostop_menu(chat_id, uid, call.message.message_id); bot.answer_callback_query(call.id); return
    if data.startswith("admin_user_autostop_set:"):
        uid=int(data.split(':')[1]); msg=bot.send_message(chat_id, f"⏰ <b>User Auto Stop</b>\n\n👤 User ID: <code>{uid}</code>\nSend duration: <code>30 minutes</code>, <code>2 hours</code>, or <code>1 day</code>.\n/cancel to abort")
        bot.register_next_step_handler(msg, admin_user_autostop_receive, uid); bot.answer_callback_query(call.id); return
    if data.startswith("admin_user_autostop_clear:"):
        uid=int(data.split(':')[1]); clear_user_auto_stop(uid); log_admin('user_auto_stop_clear',uid); admin_user_autostop_menu(chat_id, uid, call.message.message_id); bot.answer_callback_query(call.id, 'Timer cancelled.'); return
    if data.startswith("admin_user_files_manage:"):
        uid = int(data.split(':')[1])
        admin_user_files_limit_menu(chat_id, uid, call.message.message_id)
        bot.answer_callback_query(call.id)
        return
    if data.startswith("admin_user_files_set:"):
        uid = int(data.split(':')[1])
        cur = conn.cursor()
        cur.execute("SELECT username,max_files FROM users WHERE user_id=?", (uid,))
        u = cur.fetchone()
        if not u:
            bot.answer_callback_query(call.id, "❌ User not found.")
            return
        current = u["max_files"] if u["max_files"] is not None else effective_user_max_files(uid)
        msg = bot.send_message(
            chat_id,
            f"💀 <b>User Fills Set</b>\n\n"
            f"👤 User: <b>{html_lib.escape(u['username'] or str(uid))}</b>\n"
            f"🆔 ID: <code>{uid}</code>\n"
            f"📁 Current limit: <b>{current}</b>\n\n"
            "Send the maximum number of files this user can upload (1+). No fixed maximum.\n"
            "This changes only this user's limit. No fixed maximum — enter any positive number.\n/cancel to abort"
        )
        bot.register_next_step_handler(msg, admin_user_files_set_receive, uid)
        bot.answer_callback_query(call.id)
        return
    if data.startswith("admin_user_files_reset:"):
        uid = int(data.split(':')[1])
        cur = conn.cursor()
        cur.execute("SELECT username,max_files FROM users WHERE user_id=?", (uid,))
        u = cur.fetchone()
        if not u:
            bot.answer_callback_query(call.id, "❌ User not found.", show_alert=True)
            return
        reset_user_max_files(uid)
        limit = effective_user_max_files(uid)
        log_admin('user_max_files_reset', f'user={uid},limit={limit}')
        admin_user_files_limit_menu(chat_id, uid, call.message.message_id)
        bot.answer_callback_query(call.id, "✅ Custom limit removed. Default/Premium limit restored.")
        return
    if data.startswith("admin_profile:"):
        admin_profile(chat_id,int(data.split(':')[1]),call.message.message_id); bot.answer_callback_query(call.id); return
    if data == "admin_processes":
        admin_processes(chat_id,call.message.message_id); bot.answer_callback_query(call.id); return
    if data == "admin_process_on":
        admin_process_on(chat_id,call.message.message_id); bot.answer_callback_query(call.id); return
    if data == "admin_start_all":
        bot.answer_callback_query(call.id, "🚀 Starting all stopped files...")
        admin_start_all(chat_id, call.message.message_id)
        return
    if data == "admin_stop_all_confirm":
        kb=InlineKeyboardMarkup(); kb.add(InlineKeyboardButton('⚠️ YES, STOP ALL',callback_data='admin_stop_all'),InlineKeyboardButton('❌ Cancel',callback_data='admin_processes'))
        _edit_or_send(chat_id,call.message.message_id,'⚠️ <b>Confirm STOP ALL</b>\n\nThis will stop every currently running hosted process.',kb); bot.answer_callback_query(call.id); return
    if data == "admin_stop_all":
        count=0
        for fid in list_process_ids(): stop_file_process(fid); count+=1
        log_admin('stop_all',count); admin_processes(chat_id,call.message.message_id); bot.answer_callback_query(call.id,f'Stopped {count}'); return
    if data == "admin_system":
        kb=InlineKeyboardMarkup(); kb.add(InlineKeyboardButton('🔄 Refresh',callback_data='admin_system'),InlineKeyboardButton('🔙 Back',callback_data='admin_back'))
        _edit_or_send(chat_id,call.message.message_id,admin_system_text(),kb); bot.answer_callback_query(call.id); return
    if data == "admin_settings":
        admin_settings_menu(chat_id,call.message.message_id); bot.answer_callback_query(call.id); return
    if data == "admin_toggle_maintenance":
        val=not maintenance_enabled(); set_setting('maintenance','1' if val else '0'); log_admin('maintenance',val); admin_settings_menu(chat_id,call.message.message_id); bot.answer_callback_query(call.id); return
    if data == "admin_toggle_python":
        val=not python_approval_enabled(); set_python_approval(val); log_admin('python_approval',val); admin_settings_menu(chat_id,call.message.message_id); bot.answer_callback_query(call.id); return
    if data == "admin_toggle_new_user_start":
        val = not new_user_start_message_enabled()
        set_setting("new_user_start_message", "1" if val else "0")
        log_admin("new_user_start_message", "ON" if val else "OFF")
        admin_settings_menu(chat_id, call.message.message_id)
        bot.answer_callback_query(call.id, "👤 User Start Message " + ("ON 🟢" if val else "OFF 🔴"))
        return
    if data in ("admin_premium_expire_delete_on", "admin_premium_expire_delete_off"):
        enabled = (data == "admin_premium_expire_delete_on")
        set_premium_expire_auto_delete(enabled)
        log_admin("premium_expire_auto_delete", "ON" if enabled else "OFF")
        bot.answer_callback_query(
            call.id,
            "🗑️ Premium Expire Auto Delete " + ("ON 🟢" if enabled else "OFF 🔴")
        )
        admin_premium_menu(chat_id, call.message.message_id)
        return

    if data in ("admin_premium_python_approval_on", "admin_premium_python_approval_off"):
        # Acknowledge Telegram immediately so the button never looks stuck.
        enabled = (data == "admin_premium_python_approval_on")
        bot.answer_callback_query(
            call.id,
            "⚡ Premium Python Approval " + ("ON 🟢" if enabled else "OFF 🔴")
        )

        # Then persist and refresh the menu. The setting itself is local SQLite,
        # so this part is very fast; the callback spinner is already cleared.
        if not set_premium_python_approval(enabled):
            bot.send_message(chat_id, "❌ Premium Python Approval save failed.")
            return

        log_admin("premium_python_approval", "ON" if enabled else "OFF")

        try:
            admin_premium_menu(
                chat_id,
                call.message.message_id,
                approval_enabled=enabled
            )
        except Exception:
            logger.exception("Premium approval menu refresh failed")
            bot.send_message(chat_id, "⚠️ Setting saved, but Premium Control refresh failed.")
        return

    if data in ("admin_premium_button_on", "admin_premium_button_off"):
        enabled = (data == "admin_premium_button_on")
        set_premium_button_enabled(enabled)
        log_admin("premium_button", "ON" if enabled else "OFF")
        bot.answer_callback_query(call.id, "💎 Premium Button " + ("ON 🟢" if enabled else "OFF 🔴"))
        admin_premium_menu(chat_id, call.message.message_id)
        return

    if data == "admin_fampay_toggle":
        new="0" if _fam_on() else "1"
        if new=="1" and (not _fampay_api() or not _fampay_upi()): bot.answer_callback_query(call.id,"⚠️ Pehle FamPay API aur UPI ID set karo.",show_alert=True); return
        set_setting("fampay_enabled",new); bot.answer_callback_query(call.id,"FamPay updated"); admin_premium_menu(chat_id,call.message.message_id); return
    if data == "admin_zapupi_toggle":
        new="0" if _zap_on() else "1"
        if new=="1" and not _zap_key(): bot.answer_callback_query(call.id,"⚠️ Pehle ZapUPI Key set karo.",show_alert=True); return
        set_setting("zapupi_enabled",new); bot.answer_callback_query(call.id,"ZapUPI updated"); admin_premium_menu(chat_id,call.message.message_id); return
    if data == "admin_premium_upi":
        msg=bot.send_message(chat_id,"🏦 <b>FamPay UPI ID</b> bhejo:\nExample: <code>name@upi</code>\n/cancel to abort")
        bot.register_next_step_handler(msg,lambda m: admin_premium_text(m,"fampay_upi","FamPay UPI ID")); bot.answer_callback_query(call.id); return
    if data == "admin_premium_api":
        msg=bot.send_message(chat_id,"🔑 <b>FamPay API Key</b> bhejo:\n/cancel to abort")
        bot.register_next_step_handler(msg,lambda m: admin_premium_text(m,"fampay_api_key","FamPay API Key")); bot.answer_callback_query(call.id); return
    if data == "admin_zapupi_key":
        msg=bot.send_message(chat_id,"🔐 <b>ZapUPI Zap Key</b> bhejo:\n/cancel to abort")
        bot.register_next_step_handler(msg,lambda m: admin_premium_text(m,"zapupi_zap_key","ZapUPI Zap Key")); bot.answer_callback_query(call.id); return
    if data == "admin_premium_users":
        cur=conn.cursor(); cur.execute("SELECT user_id,username,premium_until FROM users WHERE premium_until IS NOT NULL ORDER BY premium_until DESC")
        rows=cur.fetchall(); lines=["👥 <b>Premium Users</b>\n"]
        for r in rows:
            try:
                if datetime.fromisoformat(r[2])>datetime.utcnow(): lines.append(f"• <code>{r[0]}</code> @{html_lib.escape(r[1] or 'N/A')} — <code>{r[2][:19]} UTC</code>")
            except Exception: pass
        bot.send_message(chat_id,"\n".join(lines) if len(lines)>1 else "ℹ️ No active Premium users."); bot.answer_callback_query(call.id); return
    if data == "admin_premium_payments":
        cur=conn.cursor(); cur.execute("SELECT user_id,plan_name,amount,order_id,gateway,payment_status,purchase_time FROM premium_payments ORDER BY id DESC LIMIT 20"); rows=cur.fetchall()
        text="📜 <b>Recent Premium Payments</b>\n\n"+"\n".join(f"• <code>{r[0]}</code> | {html_lib.escape(r[1])} | ₹{r[2]:g} | {r[4]} | <b>{r[5]}</b>\n  <code>{r[3]}</code>" for r in rows)
        bot.send_message(chat_id,text if rows else "ℹ️ No payment logs."); bot.answer_callback_query(call.id); return
    if data == "admin_premium_menu":
        admin_premium_menu(chat_id,call.message.message_id); bot.answer_callback_query(call.id); return
    if data == "admin_premium_price":
        msg=bot.send_message(chat_id,"💰 <b>Edit Plan Price</b>\n\nSend: <code>Plan No | New Price</code>\nExample: <code>2 | 149</code>\n/cancel to abort"); bot.register_next_step_handler(msg,admin_premium_value,"premium_price","Premium price",0.01,100000,True); bot.answer_callback_query(call.id); return
    if data == "admin_premium_days":
        msg=bot.send_message(chat_id,"⏳ <b>Edit Plan Days</b>\n\nSend: <code>Plan No | New Days</code>\nExample: <code>2 | 30</code>\n/cancel to abort"); bot.register_next_step_handler(msg,admin_premium_value,"premium_days","Premium days",1,3650,False); bot.answer_callback_query(call.id); return
    if data == "admin_premium_payment_proofs":
        current = premium_payment_proofs_url()
        msg = bot.send_message(
            chat_id,
            "📸 <b>Premium Payment Proofs URL</b>\n\n"
            f"Current: <code>{html_lib.escape(current or 'NOT SET')}</code>\n\n"
            "Send the full URL that users should open to see Premium payment proofs.\n"
            "Example: <code>https://t.me/yourproofchannel</code>\n\n"
            "Send /remove to hide the button, or /cancel to abort."
        )
        bot.register_next_step_handler(msg, admin_set_premium_payment_proofs_receive)
        bot.answer_callback_query(call.id)
        return
    if data == "admin_premium_qr_expiry":
        current=int(get_setting("premium_qr_expiry_minutes","5") or 5)
        options=[
            ("1 Min",1),
            ("5 Mins",5),
            ("30 Mins",30),
            ("1 Hour",60),
            ("2 Hours",120),
            ("1 Day",1440),
        ]
        def _expiry_label(minutes):
            if minutes == 1440: return "1 Day"
            if minutes == 60: return "1 Hour"
            if minutes == 120: return "2 Hours"
            return f"{minutes} Min" if minutes == 1 else f"{minutes} Mins"
        kb=InlineKeyboardMarkup(row_width=1)
        for label,minutes in options:
            mark="🔘" if current == minutes else "⚪"
            kb.add(InlineKeyboardButton(
                f"{label}  {mark}",
                callback_data=f"admin_premium_qr_expiry_set:{minutes}"
            ))
        kb.add(InlineKeyboardButton("🔙 Back",callback_data="admin_premium_menu"))
        _edit_or_send(
            chat_id,
            call.message.message_id,
            "⚙️ <b>Set QR Code Expire Time</b>\n\nSelect how long a new Premium QR/payment link should remain active:",
            kb
        )
        bot.answer_callback_query(call.id)
        return
    if data.startswith("admin_premium_qr_expiry_set:"):
        try:
            minutes=int(data.split(":",1)[1])
            allowed={1,5,30,60,120,1440}
            if minutes not in allowed:
                raise ValueError
            set_setting("premium_qr_expiry_minutes",str(minutes))
            if minutes == 1:
                label="1 Min"
            elif minutes == 5:
                label="5 Mins"
            elif minutes == 30:
                label="30 Mins"
            elif minutes == 60:
                label="1 Hour"
            elif minutes == 120:
                label="2 Hours"
            else:
                label="1 Day"
            bot.answer_callback_query(call.id,f"✅ QR expiry set to {label}")
            admin_premium_menu(chat_id,call.message.message_id)
        except Exception:
            bot.answer_callback_query(call.id,"❌ Invalid QR expiry option.",show_alert=True)
        return
    if data == "admin_premium_add_plan":
        msg=bot.send_message(chat_id,"➕ <b>Add Premium Plan</b>\n\nSend:\n<code>Plan Name | Price | Days</code>\n\nExample: <code>7 Days | 29 | 7</code>\nExample: <code>3 Months | 249 | 90</code>\n\n/cancel to abort")
        bot.register_next_step_handler(msg,admin_premium_add_plan_receive); bot.answer_callback_query(call.id); return
    if data == "admin_premium_edit_plan":
        plans=get_premium_plans()
        if not plans:
            bot.answer_callback_query(call.id,"❌ No plans available.",show_alert=True); return
        kb=InlineKeyboardMarkup(row_width=1)
        for i,p in enumerate(plans):
            kb.add(InlineKeyboardButton(
                f"✏️ Plan {i+1}: {p['name']} • ₹{p['price']:g} • {p['days']}d",
                callback_data=f"admin_premium_edit_select:{i}"
            ))
        kb.add(InlineKeyboardButton("🔙 Back",callback_data="admin_premium_menu"))
        _edit_or_send(chat_id,call.message.message_id,"✏️ <b>Edit Premium Plan</b>\n\nSelect the plan:",kb)
        bot.answer_callback_query(call.id); return

    if data.startswith("admin_premium_edit_select:"):
        try:
            idx=int(data.split(":",1)[1]); plans=get_premium_plans()
            if idx<0 or idx>=len(plans): raise ValueError
            p=plans[idx]
            kb=InlineKeyboardMarkup(row_width=2)
            kb.add(
                InlineKeyboardButton(f"💰 Edit Price (₹{p['price']:g})",callback_data=f"admin_premium_edit_price:{idx}"),
                InlineKeyboardButton(f"⏳ Edit Days ({p['days']})",callback_data=f"admin_premium_edit_days:{idx}")
            )
            kb.add(InlineKeyboardButton("📝 Edit Name",callback_data=f"admin_premium_edit_name:{idx}"))
            kb.add(InlineKeyboardButton("🔙 Back",callback_data="admin_premium_edit_plan"))
            _edit_or_send(
                chat_id,call.message.message_id,
                f"✏️ <b>Plan {idx+1}</b>\n\n"
                f"📦 Name: <b>{html_lib.escape(str(p['name']))}</b>\n"
                f"💰 Price: <b>₹{p['price']:g}</b>\n"
                f"⏳ Days: <b>{p['days']}</b>\n\nChoose what to edit:",
                kb
            )
            bot.answer_callback_query(call.id); return
        except Exception:
            bot.answer_callback_query(call.id,"❌ Invalid plan.",show_alert=True); return

    if data.startswith("admin_premium_edit_price:"):
        try:
            idx=int(data.split(":",1)[1]); plans=get_premium_plans()
            if idx<0 or idx>=len(plans): raise ValueError
            msg=bot.send_message(
                chat_id,
                f"💰 <b>Edit Price — Plan {idx+1}</b>\n\n"
                f"Current Price: <b>₹{plans[idx]['price']:g}</b>\n\n"
                "Send the new price only. Example: <code>99</code>\n/cancel to abort"
            )
            bot.register_next_step_handler(msg,admin_premium_edit_price_receive,idx)
            bot.answer_callback_query(call.id); return
        except Exception:
            bot.answer_callback_query(call.id,"❌ Invalid plan.",show_alert=True); return

    if data.startswith("admin_premium_edit_days:"):
        try:
            idx=int(data.split(":",1)[1]); plans=get_premium_plans()
            if idx<0 or idx>=len(plans): raise ValueError
            msg=bot.send_message(
                chat_id,
                f"⏳ <b>Edit Days — Plan {idx+1}</b>\n\n"
                f"Current Days: <b>{plans[idx]['days']}</b>\n\n"
                "Send the new days only. Example: <code>30</code>\n/cancel to abort"
            )
            bot.register_next_step_handler(msg,admin_premium_edit_days_receive,idx)
            bot.answer_callback_query(call.id); return
        except Exception:
            bot.answer_callback_query(call.id,"❌ Invalid plan.",show_alert=True); return

    if data.startswith("admin_premium_edit_name:"):
        try:
            idx=int(data.split(":",1)[1]); plans=get_premium_plans()
            if idx<0 or idx>=len(plans): raise ValueError
            msg=bot.send_message(
                chat_id,
                f"📝 <b>Edit Name — Plan {idx+1}</b>\n\n"
                f"Current Name: <b>{html_lib.escape(str(plans[idx]['name']))}</b>\n\n"
                "Send the new name only.\n/cancel to abort"
            )
            bot.register_next_step_handler(msg,admin_premium_edit_name_receive,idx)
            bot.answer_callback_query(call.id); return
        except Exception:
            bot.answer_callback_query(call.id,"❌ Invalid plan.",show_alert=True); return

    if data == "admin_premium_remove_plan":
        plans=get_premium_plans()
        listing="\n".join(f"{i+1}. {html_lib.escape(p['name'])} — ₹{p['price']:g} / {p['days']} days" for i,p in enumerate(plans))
        msg=bot.send_message(chat_id,"🗑 <b>Remove Premium Plan</b>\n\n"+listing+"\n\nSend plan number to remove.\n/cancel to abort")
        bot.register_next_step_handler(msg,admin_premium_remove_plan_receive); bot.answer_callback_query(call.id); return
    if data == "admin_premium_files":
        msg=bot.send_message(chat_id,"📁 Send Premium file limit (1+).\nNo fixed maximum — e.g. 500, 1000, 5000, 10000.\n/cancel to abort"); bot.register_next_step_handler(msg,admin_premium_value,"premium_file_limit","Premium file limit",1,None,False); bot.answer_callback_query(call.id); return
    if data == "admin_premium_upi":
        msg=bot.send_message(chat_id,"💳 Send FamPay UPI ID.\n/cancel to abort"); bot.register_next_step_handler(msg,admin_premium_text,"fampay_upi","FamPay UPI ID"); bot.answer_callback_query(call.id); return
    if data == "admin_premium_api":
        msg=bot.send_message(chat_id,"🔑 Send FamPay API Key.\n/cancel to abort"); bot.register_next_step_handler(msg,admin_premium_text,"fampay_api_key","FamPay API Key"); bot.answer_callback_query(call.id); return
    if data == "admin_premium_add":
        msg=bot.send_message(chat_id,"➕ <b>Add Premium to User</b>\n\nSend: <code>User ID | Days</code>\nExample: <code>123456789 | 30</code>\n\n⏳ Days: 1–3650\n/cancel to abort")
        bot.register_next_step_handler(msg,admin_premium_add); bot.answer_callback_query(call.id); return
    if data == "admin_premium_remove":
        msg=bot.send_message(chat_id,"➖ Send User ID to remove Premium.\n/cancel to abort"); bot.register_next_step_handler(msg,admin_premium_remove); bot.answer_callback_query(call.id); return
    if data == "admin_set_max_files":
        msg=bot.send_message(chat_id,'📁 Send new max files per user (1+; no fixed maximum):\n\n/cancel to abort')
        bot.register_next_step_handler(msg, admin_set_max_files_receive); bot.answer_callback_query(call.id); return
    if data == "admin_broadcast_menu":
        admin_broadcast_menu(chat_id,call.message.message_id); bot.answer_callback_query(call.id); return
    if data.startswith('admin_broadcast:'):
        mode=data.split(':',1)[1]; msg=bot.send_message(chat_id,f'📢 <b>{mode.upper()}</b> broadcast selected.\nSend the message/media now.\n/cancel to abort')
        bot.register_next_step_handler(msg,broadcast_advanced_receive,mode); bot.answer_callback_query(call.id); return
    if data == "admin_how_to_use_toggle":
        enabled = how_to_use_button_enabled()
        set_how_to_use_button_enabled(not enabled)
        log_admin("how_to_use_button", "OFF" if enabled else "ON")
        bot.answer_callback_query(call.id, "How To Use Bot " + ("OFF 🔴" if enabled else "ON 🟢"))
        try:
            bot.edit_message_reply_markup(chat_id, call.message.message_id, reply_markup=admin_panel_kb())
        except Exception:
            pass
        return
    if data == "admin_set_how_to_use":
        msg = bot.send_message(chat_id, f"📖 <b>Set How To Use Bot Link</b>\n\nCurrent: <code>{html_lib.escape(how_to_use_link())}</code>\n\nSend the new full URL.\n/cancel to abort")
        bot.register_next_step_handler(msg, admin_set_how_to_use_link_receive)
        bot.answer_callback_query(call.id)
        return
    if data == "admin_file_messages":
        admin_file_messages_menu(chat_id, call.message.message_id)
        bot.answer_callback_query(call.id)
        return
    if data == "admin_premium_file_message_toggle":
        enabled = str(get_setting("premium_file_message", "0")) == "1"
        set_setting("premium_file_message", "0" if enabled else "1")
        log_admin("premium_file_message", "OFF" if enabled else "ON")
        admin_file_messages_menu(chat_id, call.message.message_id)
        bot.answer_callback_query(call.id, "Premium file message updated")
        return
    if data == "admin_free_file_message_toggle":
        enabled = str(get_setting("free_file_message", "0")) == "1"
        set_setting("free_file_message", "0" if enabled else "1")
        log_admin("free_file_message", "OFF" if enabled else "ON")
        admin_file_messages_menu(chat_id, call.message.message_id)
        bot.answer_callback_query(call.id, "Free file message updated")
        return
    if data == "admin_backup":
        try: admin_backup(chat_id); bot.answer_callback_query(call.id,'Backup sent')
        except Exception as e: bot.answer_callback_query(call.id,'Backup failed'); bot.send_message(chat_id,f'❌ Backup failed: {html_lib.escape(str(e))}')
        return
    if data == "admin_logs":
        admin_logs_view(chat_id,call.message.message_id); bot.answer_callback_query(call.id); return
    if data == "admin_clear_logs_confirm":
        kb=InlineKeyboardMarkup(); kb.add(InlineKeyboardButton('⚠️ CLEAR',callback_data='admin_clear_logs'),InlineKeyboardButton('❌ Cancel',callback_data='admin_logs'))
        _edit_or_send(chat_id,call.message.message_id,'⚠️ Clear admin logs?',kb); bot.answer_callback_query(call.id); return
    if data == "admin_clear_logs":
        with db_lock: conn.execute('DELETE FROM admin_logs'); conn.commit()
        bot.answer_callback_query(call.id,'Logs cleared'); admin_logs_view(chat_id,call.message.message_id); return
    if data == "admin_cleanup":
        kb=InlineKeyboardMarkup(); kb.add(InlineKeyboardButton('🧹 Cleanup Old Logs',callback_data='admin_cleanup_logs'),InlineKeyboardButton('🗃 Cleanup Old Runs',callback_data='admin_cleanup_runs'))
        kb.add(InlineKeyboardButton('🔙 Back',callback_data='admin_back'))
        _edit_or_send(chat_id,call.message.message_id,'🧹 <b>CLEANUP TOOLS</b>\n\nRemoves admin/activity logs older than 30 days. Hosted files are not deleted.',kb); bot.answer_callback_query(call.id); return
    if data == "admin_cleanup_runs":
        admin_cleanup_dead_runs(chat_id); bot.answer_callback_query(call.id,"Cleanup complete"); return
    if data == "admin_cleanup_logs":
        cutoff=(datetime.utcnow()-timedelta(days=30)).isoformat()
        with db_lock:
            a=conn.execute('DELETE FROM admin_logs WHERE created_at<?',(cutoff,)).rowcount
            b=conn.execute('DELETE FROM activity_logs WHERE created_at<?',(cutoff,)).rowcount
            conn.commit()
        log_admin('cleanup_logs', f'admin={a},activity={b}')
        bot.answer_callback_query(call.id,'Cleanup complete'); admin_settings_menu(chat_id,call.message.message_id); return

    if data == "admin_dashboard":
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM users"); total_users = cur.fetchone()[0] or 0
        cur.execute("SELECT COUNT(*) FROM users WHERE blocked=1"); blocked = cur.fetchone()[0] or 0
        cur.execute("SELECT COUNT(*) FROM files"); total_files = cur.fetchone()[0] or 0
        with proc_lock:
            running = sum(1 for e in processes.values() if e.get('process') and e['process'].poll() is None)
        cpu, mem, _ = get_system_load()
        uptime = datetime.utcnow() - START_TIME
        bot.send_message(chat_id,
            f"📊 <b>Advanced Dashboard</b>\n\n"
            f"👥 Users: <b>{total_users}</b>\n"
            f"🚫 Blocked: <b>{blocked}</b>\n"
            f"📁 Files: <b>{total_files}</b>\n"
            f"🟢 Running: <b>{running}</b>/{MAX_RUNNING_PROCESSES}\n"
            f"⚡ CPU: <b>{cpu:.1f}%</b>\n"
            f"💾 RAM: <b>{mem:.1f}%</b>\n"
            f"⏱ Uptime: <b>{uptime.days}d {uptime.seconds//3600}h {(uptime.seconds%3600)//60}m</b>")
        bot.answer_callback_query(call.id)

    elif data == "admin_analytics":
        cur = conn.cursor()
        now = datetime.utcnow()
        def count_since(days):
            since = (now - __import__('datetime').timedelta(days=days)).isoformat()
            cur.execute("SELECT COUNT(*) FROM users WHERE joined_at>=?", (since,))
            return cur.fetchone()[0] or 0
        bot.send_message(chat_id,
            "📈 <b>Analytics</b>\n\n"
            f"🆕 New users (24h): <b>{count_since(1)}</b>\n"
            f"🆕 New users (7d): <b>{count_since(7)}</b>\n"
            f"🆕 New users (30d): <b>{count_since(30)}</b>")
        bot.answer_callback_query(call.id)

    elif data == "admin_total_users":
        cur = conn.cursor(); cur.execute("SELECT COUNT(*) FROM users")
        bot.answer_callback_query(call.id)
        bot.send_message(chat_id, f"👥 Total users: {cur.fetchone()[0] or 0}")

    elif data == "admin_total_files":
        cur = conn.cursor(); cur.execute("SELECT COUNT(*) FROM files")
        bot.answer_callback_query(call.id)
        bot.send_message(chat_id, f"📁 Total files: {cur.fetchone()[0] or 0}")

    elif data == "admin_view_users":
        admin_view_users(chat_id, 0, call.message.message_id)
        bot.answer_callback_query(call.id)

    elif data == "admin_manage_users":
        admin_manage_users(chat_id, 0, call.message.message_id)
        bot.answer_callback_query(call.id)

    elif data == "admin_db_manager":
        admin_db_manager(chat_id, 0, call.message.message_id)
        bot.answer_callback_query(call.id)

    elif data.startswith("admin_db_user:"):
        admin_view_user_files(chat_id, int(data.split(":")[1]), 0, call.message.message_id)
        bot.answer_callback_query(call.id)

    elif data == "admin_manage_files":
        admin_manage_files_list(chat_id, 0, call.message.message_id)
        bot.answer_callback_query(call.id)

    elif data == "admin_premium_file_delete_menu":
        _admin_file_delete_type_menu(chat_id, "premium", call.message.message_id)
        bot.answer_callback_query(call.id)
        return

    elif data == "admin_free_file_delete_menu":
        _admin_file_delete_type_menu(chat_id, "free", call.message.message_id)
        bot.answer_callback_query(call.id)
        return

    elif data == "admin_premium_delete_all_confirm":
        _admin_delete_all_type_confirm(chat_id, "premium", call.message.message_id)
        bot.answer_callback_query(call.id)
        return

    elif data == "admin_free_delete_all_confirm":
        _admin_delete_all_type_confirm(chat_id, "free", call.message.message_id)
        bot.answer_callback_query(call.id)
        return

    elif data == "admin_premium_delete_all":
        bot.answer_callback_query(call.id, "🗑️ Deleting all Premium user files...")
        _admin_delete_all_type_files(chat_id, "premium", call.message.message_id)
        return

    elif data == "admin_free_delete_all":
        bot.answer_callback_query(call.id, "🗑️ Deleting all Free user files...")
        _admin_delete_all_type_files(chat_id, "free", call.message.message_id)
        return

    elif data == "admin_stop_process":
        admin_manage_files_list(chat_id, 0, call.message.message_id)
        bot.answer_callback_query(call.id)

    elif data == "admin_broadcast":
        msg = bot.send_message(
            chat_id,
            "📢 <b>Broadcast Mode</b>\n\nSend <b>any one</b> of these:\n💬 Message / Text\n🎙️ Voice\n🎨 Sticker\n🖼️ Photo\n🎬 Video\n🎵 Audio\n📄 Document\n\n/cancel to abort"
        )
        bot.register_next_step_handler(msg, broadcast_send)
        bot.answer_callback_query(call.id)

    elif data in ("admin_python_approval_on", "admin_python_approval_off"):
        enabled = data == "admin_python_approval_on"
        set_python_approval(enabled)
        bot.answer_callback_query(call.id, "Python Approval " + ("ON 🟢" if enabled else "OFF 🔴"))
        try: bot.edit_message_reply_markup(chat_id, call.message.message_id, reply_markup=admin_panel_kb())
        except Exception: pass

    elif data == "admin_exit":
        bot.answer_callback_query(call.id, "🗑️ Admin panel delete ho raha hai...")
        try:
            deleted, stopped, disk_removed = _delete_all_admin_files_on_exit(call.from_user.id)

            # Exit Admin par current Admin Panel message ko bhi Telegram se delete karo.
            try:
                bot.delete_message(chat_id, call.message.message_id)
            except Exception:
                # Message already deleted / Telegram restriction ho to bot crash na ho.
                logger.exception("Failed deleting Admin Panel message on exit")

            bot.send_message(
                chat_id,
                "👋 <b>Exited Admin Panel</b>\n\n"
                f"🗑️ Your Admin files deleted: <b>{deleted}</b>\n"
                f"🛑 Running files stopped: <b>{stopped}</b>\n"
                f"💾 Disk items removed: <b>{disk_removed}</b>\n\n"
                "✅ Admin panel closed.",
                reply_markup=main_menu_kb()
            )
        except Exception as e:
            logger.exception("Admin exit cleanup failed")
            try:
                bot.delete_message(chat_id, call.message.message_id)
            except Exception:
                pass
            bot.send_message(
                chat_id,
                "👋 <b>Exited Admin Panel</b>\n\n⚠️ Cleanup error: "
                + html_lib.escape(str(e)),
                reply_markup=main_menu_kb()
            )

    elif data.startswith("admin_users_page:"):
        page = int(data.split(":")[1])
        admin_view_users(chat_id, page, call.message.message_id)
        bot.answer_callback_query(call.id)

    elif data.startswith("admin_db_manager_page:"):
        page = int(data.split(":")[1])
        admin_db_manager(chat_id, page, call.message.message_id)
        bot.answer_callback_query(call.id)

    elif data.startswith("admin_block_user:"):
        uid = int(data.split(":")[1])
        if uid == ADMIN_ID:
            bot.answer_callback_query(call.id, "❌ Cannot block Admin.")
        else:
            with db_lock:
                cur = conn.cursor()
                cur.execute("SELECT blocked FROM users WHERE user_id=?", (uid,))
                row = cur.fetchone()
                was_blocked = bool(row["blocked"]) if row else False
                conn.execute("UPDATE users SET blocked=1 WHERE user_id=?", (uid,))
                conn.commit()

            # Notify the affected user immediately after the status changes.
            if not was_blocked:
                try:
                    bot.send_message(
                        uid,
                        "🚫 <b>You have been blocked by the Admin.</b>\n\n"
                        "You can no longer use this bot.\n"
                        "If you think this was a mistake, please contact the Admin."
                    )
                except Exception:
                    logging.exception("Block notification failed for user %s", uid)

            bot.answer_callback_query(call.id, "🚫 User blocked.")
            _v3_fwd_block(uid, True)
            admin_manage_users(chat_id, 0, call.message.message_id)

    elif data.startswith("admin_unblock_user:"):
        uid = int(data.split(":")[1])
        with db_lock:
            cur = conn.cursor()
            cur.execute("SELECT blocked FROM users WHERE user_id=?", (uid,))
            row = cur.fetchone()
            was_blocked = bool(row["blocked"]) if row else False
            conn.execute("UPDATE users SET blocked=0 WHERE user_id=?", (uid,))
            conn.commit()

        # Notify the affected user immediately after the status changes.
        if was_blocked:
            try:
                bot.send_message(
                    uid,
                    "✅ <b>You have been unblocked by the Admin.</b>\n\n"
                    "You can use the bot again. Welcome back! 🤗"
                )
            except Exception:
                logging.exception("Unblock notification failed for user %s", uid)

        bot.answer_callback_query(call.id, "✅ User unblocked.")
        _v3_fwd_block(uid, False)
        admin_manage_users(chat_id, 0, call.message.message_id)

    elif data.startswith("admin_users_manage_page:"):
        page = int(data.split(":")[1])
        admin_manage_users(chat_id, page, call.message.message_id)
        bot.answer_callback_query(call.id)

    elif data.startswith("admin_user_files:"):
        admin_view_user_files(chat_id, int(data.split(":")[1]), 0, call.message.message_id)
        bot.answer_callback_query(call.id)

    elif data.startswith("admin_user_files_page:"):
        _, uid, pg = data.split(":")
        admin_view_user_files(chat_id, int(uid), int(pg), call.message.message_id)
        bot.answer_callback_query(call.id)

    elif data.startswith("admin_files_page:"):
        page = int(data.split(":")[1])
        admin_manage_files_list(chat_id, page, call.message.message_id)
        bot.answer_callback_query(call.id)

    elif data.startswith("admin_download_file:"):
        admin_download_file(chat_id, int(data.split(":")[1]), call.id)

    elif data.startswith("admin_download_db:"):
        admin_download_db(chat_id, int(data.split(":")[1]), call.id)

    elif data.startswith("admin_upload_db:"):
        bot.answer_callback_query(call.id, "📤 Send .db file")
        admin_upload_db_prompt(chat_id, int(data.split(":")[1]))

    elif data.startswith("admin_premium_expired_delete:"):
        fid = int(data.split(":", 1)[1])
        rec = get_file_record(fid)
        if not rec:
            bot.answer_callback_query(call.id, "❌ File already deleted.", show_alert=True)
            return
        # Protect files if the user renewed Premium after the old notification.
        if is_premium(int(rec["user_id"])):
            bot.answer_callback_query(call.id, "⚠️ User has active Premium again. Deletion cancelled.", show_alert=True)
            return
        bot.answer_callback_query(call.id, "🗑️ Deleting file...")
        try:
            admin_delete_file(chat_id, fid, call.message.message_id)
        except Exception:
            logger.exception("Premium expiry admin deletion failed for %s", fid)
            bot.send_message(chat_id, "❌ Could not delete the expired user's file.")

    elif data.startswith("admin_delete_file_confirm:"):
        fid = int(data.split(":")[1])
        bot.answer_callback_query(call.id, "🗑️ Deleting...")
        admin_delete_file(chat_id, fid, call.message.message_id)

    elif data.startswith("admin_delete_file:"):
        fid = int(data.split(":")[1])
        admin_delete_file_confirm(chat_id, fid, call.message.message_id)
        bot.answer_callback_query(call.id)

    elif data.startswith("admin_file_autostop:"):
        fid = int(data.split(":")[1])
        rec = get_file_record(fid)
        if not rec:
            bot.answer_callback_query(call.id, "❌ File not found.")
        else:
            msg = bot.send_message(
                chat_id,
                f"⏰ <b>File Auto Stop</b>\n\n"
                f"📄 File: <b>{html_lib.escape(rec['orig_name'])}</b>\n"
                "Send duration: <code>30 minutes</code>, <code>2 hours</code>, or <code>1 day</code>.\n"
                "/cancel to abort"
            )
            bot.register_next_step_handler(msg, admin_file_autostop_receive, fid)
            bot.answer_callback_query(call.id)
        return

    elif data.startswith("admin_stop_file:"):
        fid = int(data.split(":")[1])
        stop_file_process(fid)
        bot.answer_callback_query(call.id, "✅ Stopped.")
        admin_manage_files_list(chat_id, 0, call.message.message_id)

    elif data.startswith("admin_start_file:"):
        fid = int(data.split(":")[1])
        rec = get_file_record(fid)
        if not rec:
            bot.answer_callback_query(call.id, "❌ File not found.")
        else:
            bot.answer_callback_query(call.id, "▶️ Starting...")
            start_file_process(fid, chat_id)
            time.sleep(1)
            admin_process_on(chat_id, call.message.message_id)

    elif data == "admin_back":
        bot.edit_message_reply_markup(chat_id, call.message.message_id, reply_markup=admin_panel_kb())
        bot.answer_callback_query(call.id)

    else:
        bot.answer_callback_query(call.id, "Unknown action")

# ── Admin Helpers ─────────────────────────────────────────
def admin_manage_users(chat_id, page=0, message_id=None):
    cur = conn.cursor(); cur.execute("SELECT user_id,username,blocked FROM users ORDER BY user_id")
    users = cur.fetchall(); per_page = 20
    total_pages = max(1, (len(users) + per_page - 1) // per_page)
    page = max(0, min(page, total_pages - 1))
    page_users = users[page*per_page:(page+1)*per_page]
    text = f"👥 <b>Manage Users (Page {page+1}/{total_pages})</b>\n\n"
    kb = InlineKeyboardMarkup(row_width=1)
    for u in page_users:
        name = html_lib.escape(u['username'] or str(u['user_id']))
        state = "🚫 BLOCKED" if u['blocked'] else "🟢 ACTIVE"
        text += f"👤 <b>{name}</b> | ID: <code>{u['user_id']}</code> | {state}\n"
        if u['user_id'] != ADMIN_ID:
            if u['blocked']:
                kb.add(InlineKeyboardButton(f"✅ UNBLOCK • {name[:20]}", callback_data=f"admin_unblock_user:{u['user_id']}"))
            else:
                kb.add(InlineKeyboardButton(f"🚫 BLOCK • {name[:20]}", callback_data=f"admin_block_user:{u['user_id']}"))
            kb.add(InlineKeyboardButton(f"👤 PROFILE / TIMER • {name[:18]}", callback_data=f"admin_profile:{u['user_id']}"))
        else:
            text += "🔐 Admin account cannot be blocked.\n"
    if page > 0: kb.add(InlineKeyboardButton("⬅️ Prev", callback_data=f"admin_users_manage_page:{page-1}"))
    if page < total_pages-1: kb.add(InlineKeyboardButton("Next ➡️", callback_data=f"admin_users_manage_page:{page+1}"))
    kb.add(InlineKeyboardButton("🔙 Back", callback_data="admin_back"))
    _edit_or_send(chat_id, message_id, text, kb)

def admin_db_manager(chat_id, page=0, message_id=None):
    """Dedicated admin DB manager: select a user, then manage that user's project DB files."""
    cur = conn.cursor()
    cur.execute("SELECT user_id, username FROM users ORDER BY user_id")
    users = cur.fetchall()

    # DB Manager is intentionally a single page (1/1).
    total_pages = 1
    page = 0
    page_users = users

    text = "🗄️ <b>DB Manager</b> — Page 1/1\n\n"
    text += "Select a user to view their projects and manage .db files.\n"

    kb = InlineKeyboardMarkup(row_width=1)
    for u in page_users:
        uid = u["user_id"]
        name = html_lib.escape(u["username"] or str(uid))
        cur.execute("SELECT COUNT(*) FROM files WHERE user_id=?", (uid,))
        file_count = cur.fetchone()[0] or 0
        text += f"\n👤 <b>{name}</b> | ID: <code>{uid}</code> | 📁 {file_count} projects"
        kb.add(InlineKeyboardButton(
            f"🗄️ {name[:24]}",
            callback_data=f"admin_db_user:{uid}"
        ))

    # No Prev/Next buttons: DB Manager always stays on Page 1/1.
    kb.add(InlineKeyboardButton("🔙 Admin Panel", callback_data="admin_back"))

    _edit_or_send(chat_id, message_id, text, kb)


def admin_view_users(chat_id, page=0, message_id=None):
    cur = conn.cursor(); cur.execute("SELECT user_id,username,joined_at FROM users ORDER BY user_id")
    users = cur.fetchall(); per_page = 20
    total_pages = max(1, (len(users) + per_page - 1) // per_page)
    page_users  = users[page*per_page:(page+1)*per_page]
    text = f"👥 <b>Users (Page {page+1}/{total_pages})</b>\n\n"
    for u in page_users:
        text += f"👤 <b>{html_lib.escape(u['username'] or 'None')}</b> (ID: <code>{u['user_id']}</code>)\n"
    kb = InlineKeyboardMarkup()
    for u in page_users:
        kb.add(InlineKeyboardButton(f"📂 {html_lib.escape(u['username'] or str(u['user_id']))}",
                                    callback_data=f"admin_user_files:{u['user_id']}"))
    if page > 0:              kb.add(InlineKeyboardButton("⬅️ Prev", callback_data=f"admin_users_page:{page-1}"))
    if page < total_pages-1:  kb.add(InlineKeyboardButton("Next ➡️", callback_data=f"admin_users_page:{page+1}"))
    kb.add(InlineKeyboardButton("🔙 Back", callback_data="admin_back"))
    _edit_or_send(chat_id, message_id, text, kb)

def admin_view_user_files(chat_id, user_id, page=0, message_id=None):
    cur = conn.cursor()
    cur.execute("SELECT id,orig_name,file_type,status FROM files WHERE user_id=? ORDER BY id DESC", (user_id,))
    files = cur.fetchall(); per_page = 500
    total_pages = max(1, (len(files) + per_page - 1) // per_page)
    page_files  = files[page*per_page:(page+1)*per_page]
    cur.execute("SELECT username FROM users WHERE user_id=?", (user_id,))
    row = cur.fetchone(); username = row["username"] if row else "Unknown"
    text = f"📂 <b>{html_lib.escape(username)} (ID {user_id})</b> — Page {page+1}/{total_pages}\n\n"
    for f in page_files:
        running = is_file_running(f['id'])
        live_status = "🟢 START / Running" if running else "🔴 STOP / Stopped"
        text += f"📄 <b>{html_lib.escape(f['orig_name'])}</b> | {f['file_type']} | {live_status}\n"
    kb = InlineKeyboardMarkup()
    for f in page_files:
        kb.add(InlineKeyboardButton(f"⬇️ {html_lib.escape(f['orig_name'])}", callback_data=f"admin_download_file:{f['id']}"))
        kb.row(
            InlineKeyboardButton("🗄️ GET .db", callback_data=f"admin_download_db:{f['id']}"),
            InlineKeyboardButton("📤 UPLOAD .db", callback_data=f"admin_upload_db:{f['id']}")
        )
        kb.add(InlineKeyboardButton("⏰ Set File Auto Stop", callback_data=f"admin_file_autostop:{f['id']}"))
        kb.add(InlineKeyboardButton("🗑️ DELETE FILE", callback_data=f"admin_delete_file:{f['id']}"))
    if page > 0:              kb.add(InlineKeyboardButton("⬅️ Prev", callback_data=f"admin_user_files_page:{user_id}:{page-1}"))
    if page < total_pages-1:  kb.add(InlineKeyboardButton("Next ➡️", callback_data=f"admin_user_files_page:{user_id}:{page+1}"))
    kb.add(InlineKeyboardButton("🔙 Users", callback_data="admin_view_users"))
    _edit_or_send(chat_id, message_id, text, kb)

def admin_delete_file_confirm(chat_id, file_id, message_id=None):
    """Show a confirmation before permanently deleting a user's hosted file."""
    rec = get_file_record(file_id)
    if not rec:
        _edit_or_send(chat_id, message_id, "❌ File not found.", admin_panel_kb())
        return
    running = is_file_running(file_id)
    kb = InlineKeyboardMarkup(row_width=2)
    kb.add(
        InlineKeyboardButton("⚠️ YES, DELETE", callback_data=f"admin_delete_file_confirm:{file_id}"),
        InlineKeyboardButton("❌ CANCEL", callback_data="admin_manage_files")
    )
    text = (
        "⚠️ <b>DELETE FILE?</b>\n\n"
        f"📄 File: <b>{html_lib.escape(rec['orig_name'] or str(file_id))}</b>\n"
        f"👤 User ID: <code>{rec['user_id']}</code>\n"
        f"📊 Status: <b>{'🟢 Running' if running else '🔴 Stopped'}</b>\n\n"
        "This permanently removes the hosted file/project and its database record.\n"
        "<b>This action cannot be undone.</b>"
    )
    _edit_or_send(chat_id, message_id, text, kb)


def admin_delete_file(chat_id, file_id, message_id=None):
    """Stop, remove files from disk, and delete the file DB record."""
    rec = get_file_record(file_id)
    if not rec:
        bot.answer_callback_query(message_id, "❌ File already deleted.") if message_id else None
        return

    # Stop a live hosted process first so it cannot recreate/use the deleted file.
    try:
        if is_file_running(file_id):
            stop_file_process(file_id)
    except Exception:
        logger.exception("Failed stopping file before admin deletion: %s", file_id)

    removed_disk, removed_db = _delete_project_storage(rec)
    db_removed = removed_db > 0

    # Remove associated run history and the hosted-file record.
    with db_lock:
        conn.execute("DELETE FROM runs WHERE file_id=?", (file_id,))
        conn.execute("DELETE FROM files WHERE id=?", (file_id,))
        conn.commit()

    log_admin("delete_file", f"file={file_id},user={rec['user_id']},disk_removed={removed_disk}")
    try:
        bot.send_message(
            rec["user_id"],
            f"🗑️ <b>File Deleted by Admin</b>\n\n"
            f"📄 File: <b>{html_lib.escape(rec['orig_name'] or str(file_id))}</b>\n"
            "Your hosted file has been permanently removed by the Admin."
        )
    except Exception:
        pass

    bot.send_message(
        chat_id,
        f"✅ <b>File deleted successfully.</b>\n\n"
        f"📄 {html_lib.escape(rec['orig_name'] or str(file_id))}\n"
        f"👤 User ID: <code>{rec['user_id']}</code>\n"
        f"💾 Project removed: <b>{'YES' if removed_disk else 'NO / already missing'}</b>\n"
        f"🗄️ Database removed: <b>{'YES' if db_removed else 'NO / already missing'}</b>",
        reply_markup=admin_panel_kb()
    )


def admin_download_file(chat_id, file_id, callback_id=None):
    rec = get_file_record(file_id)
    if not rec:
        if callback_id: bot.answer_callback_query(callback_id, "File not found.")
        return
    if callback_id: bot.answer_callback_query(callback_id, "Sending...")
    fp = rec["path"]
    if os.path.isdir(fp):
        zp = os.path.join(TEMP_DIR, f"adl_{file_id}.zip")
        shutil.make_archive(zp.replace('.zip',''), 'zip', fp)
        with open(zp,'rb') as f: bot.send_document(chat_id, f, caption=f"📦 {rec['orig_name']}")
        os.remove(zp)
    elif os.path.exists(fp):
        with open(fp,'rb') as f: bot.send_document(chat_id, f, caption=f"📄 {rec['orig_name']}")
    else:
        bot.send_message(chat_id, "❌ File not found on disk.")

def _resolve_legacy_db_for_record(rec):
    """Resolve only the database belonging to this exact project.

    New projects are isolated in their own folder. For older projects that
    still live directly under the user's upload folder, a DB is accepted only
    when the association is deterministic (saved path, source-code reference,
    or exactly one DB in that project's own folder). Never pick an arbitrary
    DB from the user's shared root.
    """
    saved = rec["db_path"] if "db_path" in rec.keys() else None
    fp = str(rec["path"] or "")
    target_dir = fp if os.path.isdir(fp) else os.path.dirname(fp)
    target_dir = os.path.abspath(target_dir) if target_dir else ""

    if not target_dir or not os.path.isdir(target_dir):
        return None

    user_root = os.path.abspath(os.path.join(UPLOADS_DIR, str(rec["user_id"])))

    # 1) A saved DB is authoritative when it is inside this project's own
    # folder. For legacy projects that still share the user root, validate the
    # saved filename before trusting it; a stale path to another project's DB
    # must never be returned.
    if saved and str(saved).lower().endswith((".db", ".sqlite", ".sqlite3")):
        saved_abs = os.path.abspath(str(saved))
        if os.path.isfile(saved_abs):
            try:
                common = os.path.commonpath([saved_abs, target_dir])
            except ValueError:
                common = ""
            base = os.path.basename(saved_abs).lower()
            if common == target_dir and target_dir != user_root:
                return saved_abs
            if base.startswith(f"db_{rec['id']}_"):
                return saved_abs

    # Collect DBs only from this project's directory. Do not recursively scan
    # the whole user's shared upload root for legacy plain-file projects.
    candidates = []
    try:
        for name in os.listdir(target_dir):
            full = os.path.join(target_dir, name)
            if os.path.isfile(full) and name.lower().endswith((".db", ".sqlite", ".sqlite3")):
                candidates.append(os.path.abspath(full))
    except OSError:
        return None
    if not candidates:
        return None

    import re
    source_files = []
    if os.path.isfile(fp) and fp.lower().endswith((".py", ".js")):
        source_files.append(fp)
    elif os.path.isdir(fp):
        for root, _, files in os.walk(fp):
            for name in files:
                if name.lower().endswith((".py", ".js")):
                    source_files.append(os.path.join(root, name))

    # 2) Prefer a DB filename explicitly referenced by this project's source.
    db_refs = set()
    for src in source_files:
        try:
            with open(src, "r", encoding="utf-8", errors="ignore") as f:
                text_src = f.read()
            for m in re.finditer(r"[\\\"']([^\\\"']+?\\.(?:db|sqlite3?|sqlite))[\\\"']", text_src, re.I):
                db_refs.add(os.path.basename(m.group(1).strip()).lower())
        except Exception:
            pass
    if db_refs:
        referenced = [p for p in candidates if os.path.basename(p).lower() in db_refs]
        if len(referenced) == 1:
            return referenced[0]
        # If the source names one DB but it is not present, do not substitute
        # another project's DB with a similar name.
        return None

    # 3) A project-specific directory with exactly one DB is deterministic.
    if os.path.abspath(target_dir) != os.path.abspath(os.path.join(UPLOADS_DIR, str(rec["user_id"]))):
        if len(candidates) == 1:
            return candidates[0]

    # 4) Legacy shared user-root: never guess between multiple DBs.
    if len(candidates) == 1:
        return candidates[0]
    return None

def _attach_resolved_db(rec, db_path):
    """Persist a recovered legacy DB so future downloads are exact."""
    if not db_path or not os.path.isfile(db_path):
        return False
    try:
        with db_lock:
            conn.execute("UPDATE files SET db_path=? WHERE id=?", (db_path, rec["id"]))
            conn.commit()
        return True
    except Exception:
        logger.exception("Could not save recovered db_path for file %s", rec["id"])
        return False


def _find_db_files_for_record(rec):
    db_path = _resolve_legacy_db_for_record(rec)
    if db_path:
        _attach_resolved_db(rec, db_path)
        return [db_path]
    return []


def admin_download_db(chat_id, file_id, callback_id=None):
    rec = get_file_record(file_id)
    if not rec:
        if callback_id: bot.answer_callback_query(callback_id, "❌ File not found.")
        return
    db_files = _find_db_files_for_record(rec)
    if not db_files:
        if callback_id: bot.answer_callback_query(callback_id, "No .db found.")
        bot.send_message(chat_id, f"❌ No <b>.db</b> file found for <b>{html_lib.escape(rec['orig_name'])}</b>.")
        return
    if callback_id: bot.answer_callback_query(callback_id, "🗄️ Sending .db...")
    sent = 0
    for db_path in db_files:
        try:
            with open(db_path, "rb") as df:
                bot.send_document(
                    chat_id, df,
                    caption=(
                        f"🗄️ <b>Database</b>\n"
                        f"📄 Project: <b>{html_lib.escape(rec['orig_name'])}</b>\n"
                        f"👤 User ID: <code>{rec['user_id']}</code>\n"
                        f"📁 File: <code>{html_lib.escape(os.path.basename(db_path))}</code>"
                    )
                )
            sent += 1
        except Exception as e:
            logger.error(f"Admin DB download error: {e}")
    log_admin("admin_download_db", f"user={rec['user_id']},file={file_id},count={sent}")


def admin_upload_db_received(message, file_id):
    if message.from_user.id != ADMIN_ID:
        bot.reply_to(message, "❌ Not authorized.")
        return
    rec = get_file_record(file_id)
    if not rec:
        bot.reply_to(message, "❌ File not found.")
        return
    if message.content_type == "text" and (message.text or "").strip() == "/cancel":
        bot.send_message(message.chat.id, "❌ DB upload cancelled.", reply_markup=admin_panel_kb())
        return
    if not message.document or not (message.document.file_name or "").lower().endswith(".db"):
        bot.reply_to(message, "❌ Sirf <b>.db</b> file upload karo.\n\n/cancel to abort.")
        bot.register_next_step_handler(message, admin_upload_db_received, file_id)
        return
    try:
        info = bot.get_file(message.document.file_id)
        data = bot.download_file(info.file_path)
        fp = rec["path"]
        target_dir = fp if os.path.isdir(fp) else os.path.dirname(fp)
        os.makedirs(target_dir, exist_ok=True)
        db_name = os.path.basename(message.document.file_name)
        old_db = rec["db_path"] if "db_path" in rec.keys() else None
        db_path = os.path.join(target_dir, db_name)
        if os.path.exists(db_path) and os.path.abspath(db_path) != os.path.abspath(old_db or ""):
            stem, ext = os.path.splitext(db_name)
            db_path = os.path.join(target_dir, f"db_{file_id}_{stem}{ext}")
        with open(db_path, "wb") as f:
            f.write(data)
        with db_lock:
            conn.execute("UPDATE files SET db_path=? WHERE id=?", (db_path, file_id))
            conn.commit()

        was_running = is_file_running(file_id)
        if was_running:
            stop_file_process(file_id)
            time.sleep(1)
            start_file_process(file_id, rec["user_id"])

        log_admin("admin_upload_db", f"user={rec['user_id']},file={file_id},db={db_name}")
        bot.send_message(
            message.chat.id,
            f"✅ <b>.db uploaded successfully!</b>\n\n"
            f"👤 User ID: <code>{rec['user_id']}</code>\n"
            f"📄 Project: <b>{html_lib.escape(rec['orig_name'])}</b>\n"
            f"🗄️ Database: <b>{html_lib.escape(db_name)}</b>\n"
            f"{'🔄 Project restarted automatically.' if was_running else '▶️ Start/Restart the project to use it.'}",
            reply_markup=admin_panel_kb()
        )
        try:
            bot.send_message(
                rec["user_id"],
                f"🗄️ <b>Admin uploaded a .db file</b>\n\n"
                f"📄 Project: <b>{html_lib.escape(rec['orig_name'])}</b>\n"
                f"🗄️ Database: <b>{html_lib.escape(db_name)}</b>"
            )
        except Exception:
            pass
    except Exception as e:
        logger.error(f"Admin DB upload error for file {file_id}: {e}")
        bot.reply_to(message, f"❌ .db upload failed: {html_lib.escape(str(e))}")


def admin_upload_db_prompt(chat_id, file_id):
    rec = get_file_record(file_id)
    if not rec:
        bot.send_message(chat_id, "❌ File not found.")
        return
    msg = bot.send_message(
        chat_id,
        "📤 <b>Admin — Upload .db</b>\n\n"
        f"👤 User ID: <code>{rec['user_id']}</code>\n"
        f"📄 Project: <b>{html_lib.escape(rec['orig_name'])}</b>\n\n"
        "Ab is project ke liye <b>.db</b> file bhejo.\n"
        "Existing same-name .db replace ho jayegi.\n\n"
        "/cancel to abort."
    )
    bot.register_next_step_handler(msg, admin_upload_db_received, file_id)


def _admin_file_delete_type_menu(chat_id, user_type, message_id=None):
    """Show only Premium or Free users' hosted files with individual + Delete All controls."""
    is_prem = (user_type == "premium")
    title = "⭐ PREMIUM USER FILE DELETE" if is_prem else "🆓 FREE USER FILE DELETE"
    condition = "premium_until IS NOT NULL" if is_prem else "premium_until IS NULL"

    cur = conn.cursor()
    # Admin itself is excluded even though is_premium(ADMIN_ID) returns True.
    if is_prem:
        cur.execute(
            """SELECT f.id,f.orig_name,f.user_id,f.status,f.approval_status
               FROM files f
               LEFT JOIN users u ON u.user_id=f.user_id
               WHERE f.user_id != ? AND u.premium_until IS NOT NULL
                 AND u.premium_until > ?
               ORDER BY f.id DESC""",
            (ADMIN_ID, datetime.utcnow().isoformat())
        )
    else:
        cur.execute(
            """SELECT f.id,f.orig_name,f.user_id,f.status,f.approval_status
               FROM files f
               LEFT JOIN users u ON u.user_id=f.user_id
               WHERE f.user_id != ? AND
                     (u.premium_until IS NULL OR u.premium_until <= ? OR u.user_id IS NULL)
               ORDER BY f.id DESC""",
            (ADMIN_ID, datetime.utcnow().isoformat())
        )
    rows = cur.fetchall()

    text = f"🗑️ <b>{title}</b>\n\n"
    text += f"📁 Total matching files: <b>{len(rows)}</b>\n"
    text += "\nSelect a file to delete. <b>Delete All</b> removes every matching file.\n\n"

    kb = InlineKeyboardMarkup(row_width=1)
    if rows:
        for f in rows:
            running = is_file_running(f["id"])
            status = "🟢 ON" if running else "🔴 OFF"
            kb.add(InlineKeyboardButton(
                f"🗑️ DELETE • {str(f['orig_name'])[:25]} • {f['user_id']}",
                callback_data=f"admin_delete_file:{f['id']}"
            ))
            text += (
                f"📄 <b>{html_lib.escape(f['orig_name'] or str(f['id']))}</b> "
                f"— 👤 <code>{f['user_id']}</code> — {status}\n"
            )
    else:
        text += "No matching files found.\n"

    # Delete All is immediately below the individual delete list.
    kb.add(InlineKeyboardButton(
        "💥 DELETE ALL PREMIUM USER FILES" if is_prem else "💥 DELETE ALL FREE USER FILES",
        callback_data="admin_premium_delete_all_confirm" if is_prem else "admin_free_delete_all_confirm"
    ))
    kb.add(InlineKeyboardButton(
        "🔄 Refresh",
        callback_data="admin_premium_file_delete_menu" if is_prem else "admin_free_file_delete_menu"
    ))
    kb.add(InlineKeyboardButton("🔙 Admin Panel", callback_data="admin_back"))
    _edit_or_send(chat_id, message_id, text, kb)


def _admin_delete_all_type_confirm(chat_id, user_type, message_id=None):
    is_prem = (user_type == "premium")
    title = "Premium User" if is_prem else "Free User"
    callback_yes = "admin_premium_delete_all" if is_prem else "admin_free_delete_all"
    kb = InlineKeyboardMarkup(row_width=2)
    kb.add(
        InlineKeyboardButton("⚠️ YES, DELETE ALL", callback_data=callback_yes),
        InlineKeyboardButton(
            "❌ CANCEL",
            callback_data="admin_premium_file_delete_menu" if is_prem else "admin_free_file_delete_menu"
        )
    )
    text = (
        f"⚠️ <b>DELETE ALL {title.upper()} FILES?</b>\n\n"
        f"This will permanently delete <b>ALL hosted files</b> belonging to {title} users.\n"
        "Running files will be stopped first.\n"
        "<b>This action cannot be undone.</b>"
    )
    _edit_or_send(chat_id, message_id, text, kb)


def _admin_delete_all_type_files(chat_id, user_type, message_id=None):
    """Delete all hosted files for the selected user type, including disk + DB records."""
    is_prem = (user_type == "premium")
    now = datetime.utcnow().isoformat()
    cur = conn.cursor()

    if is_prem:
        cur.execute(
            """SELECT f.id,f.user_id,f.orig_name,f.path
               FROM files f
               LEFT JOIN users u ON u.user_id=f.user_id
               WHERE f.user_id != ? AND u.premium_until IS NOT NULL
                 AND u.premium_until > ?
               ORDER BY f.id""",
            (ADMIN_ID, now)
        )
    else:
        cur.execute(
            """SELECT f.id,f.user_id,f.orig_name,f.path
               FROM files f
               LEFT JOIN users u ON u.user_id=f.user_id
               WHERE f.user_id != ? AND
                     (u.premium_until IS NULL OR u.premium_until <= ? OR u.user_id IS NULL)
               ORDER BY f.id""",
            (ADMIN_ID, now)
        )
    rows = cur.fetchall()

    deleted = 0
    disk_removed = 0
    affected_users = {}

    for rec in rows:
        fid = int(rec["id"])
        try:
            if is_file_running(fid):
                stop_file_process(fid)
        except Exception:
            logger.exception("Bulk delete stop failed for file %s", fid)

        path = rec["path"]
        try:
            if path and os.path.isdir(path):
                shutil.rmtree(path, ignore_errors=True)
                if not os.path.exists(path):
                    disk_removed += 1
            elif path and os.path.isfile(path):
                os.remove(path)
                disk_removed += 1
        except Exception:
            logger.exception("Bulk delete disk removal failed for file %s", fid)

        with db_lock:
            conn.execute("DELETE FROM runs WHERE file_id=?", (fid,))
            conn.execute("DELETE FROM files WHERE id=?", (fid,))
            conn.commit()

        deleted += 1
        affected_users.setdefault(int(rec["user_id"]), []).append(str(rec["orig_name"] or fid))

    log_admin(
        "delete_all_files",
        f"type={'premium' if is_prem else 'free'},deleted={deleted},disk_removed={disk_removed}"
    )

    # One notification per affected user instead of one message per file.
    for uid, names in affected_users.items():
        try:
            bot.send_message(
                uid,
                f"🗑️ <b>Files Deleted by Admin</b>\n\n"
                f"Your {('Premium' if is_prem else 'Free')} user hosted files have been "
                f"permanently deleted by the Admin.\n"
                f"📁 Deleted: <b>{len(names)}</b>"
            )
        except Exception:
            pass

    label = "Premium User" if is_prem else "Free User"
    bot.send_message(
        chat_id,
        f"✅ <b>{label} Files Delete All Complete</b>\n\n"
        f"🗑️ Deleted files: <b>{deleted}</b>\n"
        f"💾 Disk removed: <b>{disk_removed}</b>",
        reply_markup=admin_panel_kb()
    )


def admin_manage_files_list(chat_id, page=0, message_id=None):
    cur = conn.cursor()
    cur.execute("SELECT id,orig_name,user_id,status,approval_status FROM files ORDER BY id DESC")
    files = cur.fetchall()
    per_page = 50
    total_pages = max(1, (len(files) + per_page - 1) // per_page)
    page = max(0, min(page, total_pages - 1))
    page_files = files[page*per_page:(page+1)*per_page]

    text = f"📁 <b>Manage Files (Page {page+1}/{total_pages})</b>\n\n"
    kb = InlineKeyboardMarkup(row_width=1)

    if not page_files:
        text += "No files uploaded yet."
    else:
        for f in page_files:
            # IMPORTANT: status is based on the actual live process, not the DB flag.
            running = is_file_running(f['id'])
            # Short status display; the action button below shows START/STOP.
            status = "🟢 ON" if running else "🔴 OFF"
            if f['approval_status'] == 'pending':
                status += " | ⏳ Pending Approval"
            elif f['approval_status'] == 'rejected':
                status += " | ❌ Rejected"
            text += (f"📄 <b>{html_lib.escape(f['orig_name'])}</b>\n"
                     f"👤 User ID: <code>{f['user_id']}</code>\n"
                     f"📊 Status: {status}\n\n")
            if running:
                kb.add(InlineKeyboardButton(
                    f"🔴 STOP • {f['orig_name'][:25]}",
                    callback_data=f"admin_stop_file:{f['id']}"))
            elif f['approval_status'] == 'approved':
                kb.add(InlineKeyboardButton(
                    f"🟢 START • {f['orig_name'][:25]}",
                    callback_data=f"admin_start_file:{f['id']}"))
            # Admin can permanently remove any user's hosted file.
            kb.add(InlineKeyboardButton(
                f"🗑️ DELETE • {f['orig_name'][:25]}",
                callback_data=f"admin_delete_file:{f['id']}"))

    if page > 0:
        kb.add(InlineKeyboardButton("⬅️ Prev", callback_data=f"admin_files_page:{page-1}"))
    if page < total_pages - 1:
        kb.add(InlineKeyboardButton("Next ➡️", callback_data=f"admin_files_page:{page+1}"))
    kb.add(InlineKeyboardButton("🔙 Back", callback_data="admin_back"))
    _edit_or_send(chat_id, message_id, text, kb)


def admin_stop_process_list(chat_id, message_id=None):
    cur = conn.cursor()
    cur.execute("SELECT id,orig_name,user_id FROM files WHERE status='Running'")
    running = cur.fetchall()
    if not running:
        _edit_or_send(chat_id, message_id, "✅ No running processes.", None)
        return
    text = "🛑 <b>Running Processes</b>\n\nSelect to stop:\n"
    kb   = InlineKeyboardMarkup()
    for f in running:
        kb.add(InlineKeyboardButton(f"🛑 {html_lib.escape(f['orig_name'])} (User {f['user_id']})",
                                    callback_data=f"admin_stop_file:{f['id']}"))
    kb.add(InlineKeyboardButton("🔙 Back", callback_data="admin_back"))
    _edit_or_send(chat_id, message_id, text, kb)

def broadcast_send(message):
    # Broadcast accepts any single Telegram message type (text, voice, sticker, photo, video, audio, document, etc.).
    if message.content_type == "text" and (message.text or "").strip() == "/cancel":
        bot.send_message(message.chat.id, "❌ Cancelled."); return

    cur = conn.cursor(); cur.execute("SELECT user_id FROM users")
    users = cur.fetchall()
    bot.send_message(message.chat.id, f"📢 Broadcasting to {len(users)} users...")
    ok = fail = 0
    for row in users:
        try:
            # Copy the original message so Telegram preserves its media/type and caption.
            bot.copy_message(row[0], message.chat.id, message.message_id)
            ok += 1
        except Exception as e:
            fail += 1
        time.sleep(0.05)
    bot.send_message(message.chat.id, f"✅ Broadcast complete. Success: {ok} | Failed: {fail}")

def _edit_or_send(chat_id, message_id, text, kb):
    if message_id:
        try:
            bot.edit_message_text(text, chat_id, message_id, reply_markup=kb); return
        except: pass
    bot.send_message(chat_id, text, reply_markup=kb)

# ── Python Approval Callbacks ─────────────────────────────
@bot.callback_query_handler(func=lambda c: c.data.startswith(("approve_py:", "reject_py:")))
def python_approval_callback(call):
    if call.from_user.id != ADMIN_ID:
        bot.answer_callback_query(call.id, "Not authorized.")
        return

    try:
        action, fid_text = call.data.split(":", 1)
        file_id = int(fid_text)
        rec = get_file_record(file_id)
        if not rec:
            bot.answer_callback_query(call.id, "File not found.")
            return

        if rec["approval_status"] != "pending":
            bot.answer_callback_query(call.id, f"Already {rec['approval_status']}.")
            return

        if action == "approve_py":
            with db_lock:
                conn.execute("UPDATE files SET approval_status='approved' WHERE id=?", (file_id,))
                conn.commit()
            bot.answer_callback_query(call.id, "✅ Applied")
            fwd_event("approval", f"✅ <b>FILE APPROVED</b>\n\n📄 {html_lib.escape(rec['orig_name'])}\n👤 User: <code>{rec['user_id']}</code>\n🤖 Bot: @{html_lib.escape(_bot_username() or '')}")
            try:
                bot.edit_message_caption(
                    "🐍 <b>Python File APPROVED</b>\n\n"
                    f"📄 File: <b>{html_lib.escape(rec['orig_name'])}</b>\n"
                    f"👤 User ID: <code>{rec['user_id']}</code>\n"
                    f"🔖 File ID: <code>{file_id}</code>\n\n"
                    "✅ Status: Applied / Starting",
                    call.message.chat.id, call.message.message_id
                )
            except Exception:
                pass
            bot.send_message(rec["user_id"], f"✅ Admin approved your .py file: <b>{html_lib.escape(rec['orig_name'])}</b>\n\n⏳ Starting now...")
            start_file_process(file_id, rec["user_id"])
        else:
            # REJECT: remove the project from My Files and clean its stored data.
            rejected_name = rec["orig_name"]
            rejected_user_id = int(rec["user_id"])
            rejected_path = rec["path"]
            rejected_db_path = rec["db_path"] if "db_path" in rec.keys() else None

            try:
                if is_file_running(file_id):
                    stop_file_process(file_id)
            except Exception:
                logger.exception("Failed stopping rejected file %s", file_id)

            try:
                if rejected_db_path and os.path.isfile(str(rejected_db_path)):
                    os.remove(str(rejected_db_path))
                if rejected_path:
                    if os.path.isdir(str(rejected_path)):
                        shutil.rmtree(str(rejected_path), ignore_errors=True)
                    elif os.path.isfile(str(rejected_path)):
                        os.remove(str(rejected_path))
            except Exception:
                logger.exception("Failed deleting rejected file data for %s", file_id)

            with db_lock:
                conn.execute("DELETE FROM runs WHERE file_id=?", (file_id,))
                conn.execute("DELETE FROM files WHERE id=?", (file_id,))
                conn.commit()

            bot.answer_callback_query(call.id, "❌ Rejected & removed from My Files")
            fwd_event("approval", f"❌ <b>FILE REJECTED</b>\n\n📄 {html_lib.escape(rejected_name)}\n👤 User: <code>{rejected_user_id}</code>\n🤖 Bot: @{html_lib.escape(_bot_username() or '')}")
            try:
                bot.edit_message_caption(
                    "🐍 <b>Python File REJECTED & REMOVED</b>\n\n"
                    f"📄 File: <b>{html_lib.escape(rejected_name)}</b>\n"
                    f"👤 User ID: <code>{rejected_user_id}</code>\n"
                    f"🔖 File ID: <code>{file_id}</code>\n\n"
                    "❌ Status: Rejected\n"
                    "🗑 Project removed from user's My Files.",
                    call.message.chat.id, call.message.message_id
                )
            except Exception:
                pass
            try:
                bot.send_message(
                    rejected_user_id,
                    f"❌ <b>Admin rejected your .py file.</b>\n\n"
                    f"📄 File: <b>{html_lib.escape(rejected_name)}</b>\n"
                    "🗑️ Project has been removed from 📁 My Files."
                )
            except Exception:
                pass
    except Exception as e:
        logger.error(f"Python approval callback error: {e}")
        bot.answer_callback_query(call.id, "Error processing approval")

# ╔══════════════════════════════════════════════════════════════════╗
# ║  ✨ EXTENSIONS v2 — Token Flow • Security Scan • Force Channels ║
# ║  💎 Direct Clone Deploy • Premium Emoji • Admin/User Panels     ║
# ╚══════════════════════════════════════════════════════════════════╝

CLONES_DIR = os.path.join(DATA_DIR, "clones")
os.makedirs(CLONES_DIR, exist_ok=True)

# ── DB migration for the new features ────────────────────────────────
def _ext_init_db():
    with db_lock:
        cur = conn.cursor()
        for stmt in (
            "ALTER TABLE files ADD COLUMN bot_token TEXT DEFAULT NULL",
            "ALTER TABLE files ADD COLUMN scan_status TEXT DEFAULT NULL",
            "ALTER TABLE files ADD COLUMN scan_report TEXT DEFAULT NULL",
            "ALTER TABLE files ADD COLUMN sha256 TEXT DEFAULT NULL",
            "ALTER TABLE clone_orders ADD COLUMN cfg_json TEXT DEFAULT NULL",
            "ALTER TABLE users ADD COLUMN coins INTEGER DEFAULT 0",
        ):
            try:
                cur.execute(stmt)
            except sqlite3.OperationalError:
                pass
        cur.execute("""CREATE TABLE IF NOT EXISTS force_channels (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chat_ref TEXT UNIQUE NOT NULL, title TEXT, url TEXT, added_at TEXT)""")
        cur.execute("""CREATE TABLE IF NOT EXISTS scan_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER, file_name TEXT, verdict TEXT, score INTEGER,
            findings TEXT, created_at TEXT)""")
        cur.execute("""CREATE TABLE IF NOT EXISTS clones (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            owner_id INTEGER NOT NULL, order_id TEXT, folder TEXT,
            bot_username TEXT, bot_token TEXT NOT NULL, admin_id INTEGER,
            channel_link TEXT, channel_url TEXT, admin_password TEXT,
            status TEXT DEFAULT 'Stopped', pid INTEGER,
            want_running INTEGER DEFAULT 0, created_at TEXT)""")
        cur.execute("""CREATE TABLE IF NOT EXISTS referrals (
            referred_id INTEGER PRIMARY KEY, referrer_id INTEGER NOT NULL,
            created_at TEXT, rewarded INTEGER DEFAULT 0)""")
        cur.execute("""CREATE TABLE IF NOT EXISTS coin_ledger (
            id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, delta INTEGER,
            reason TEXT, created_at TEXT)""")
        cur.execute("""CREATE TABLE IF NOT EXISTS premium_emoji (
            base TEXT PRIMARY KEY, emoji_id TEXT NOT NULL)""")
        for k, v in (("security_scan", "1"), ("scan_strict", "0"),
                     ("force_join", "1"), ("premium_emoji", "1"),
                     ("referral_enabled", "1"), ("referral_reward", "5"), ("clone_coin_price", "50")):
            cur.execute("INSERT OR IGNORE INTO bot_settings (key,value) VALUES (?,?)", (k, v))
        conn.commit()

_ext_init_db()

# ── Small helpers ────────────────────────────────────────────────────
def _flag(key, default="0"):
    return str(get_setting(key, default)).strip().lower() in ("1", "true", "on", "yes")

def _toggle(key, default="0"):
    new = not _flag(key, default)
    set_setting(key, "1" if new else "0")
    return new

def _onoff(v):
    return "ON 🟢" if v else "OFF 🔴"

def _esc(x):
    return html_lib.escape(str(x if x is not None else ""))

def _notify_admins(text, **kw):
    for aid in set(admin_ids) | {ADMIN_ID}:
        try:
            bot.send_message(aid, text, **kw)
        except Exception:
            pass

def free_auto_approve():
    return not python_approval_enabled()

def premium_auto_approve():
    return not premium_python_approval_enabled()

def approval_required_for(user_id):
    """True when this user's upload must wait for admin APPLY."""
    if user_id in admin_ids:
        return False
    return premium_python_approval_enabled() if is_premium(user_id) else python_approval_enabled()

def security_scan_enabled():
    return _flag("security_scan", "1")

def scan_strict_enabled():
    return _flag("scan_strict", "0")

# ── Bot token helpers ────────────────────────────────────────────────
_TOKEN_FMT = re.compile(r"^\d{6,12}:[A-Za-z0-9_-]{30,50}$")

def valid_token_format(tok):
    return bool(tok and _TOKEN_FMT.match(tok))

def mask_token(tok):
    try:
        a, b = tok.split(":", 1)
        return f"{a}:{b[:4]}••••{b[-3:]}"
    except Exception:
        return "••••"

def verify_token_live(tok):
    """(True, username) valid | (False, reason) rejected | (None, reason) could not check."""
    try:
        r = requests.get(f"https://api.telegram.org/bot{tok}/getMe", timeout=10)
        if r.status_code == 200 and r.json().get("ok"):
            return True, (r.json().get("result") or {}).get("username") or ""
        if r.status_code in (401, 404):
            return False, "Telegram ne ye token reject kar diya (galat ya revoke ho chuka hai)."
        return None, f"HTTP {r.status_code}"
    except Exception as e:
        return None, str(e)

def token_in_use(tok, exclude_file=None, exclude_clone=None):
    """Return None if free, else a short label of who uses it."""
    if tok == BOT_TOKEN:
        return "host"
    with db_lock:
        r = conn.execute("SELECT id FROM files WHERE bot_token=? AND id IS NOT ?", (tok, exclude_file)).fetchone()
        if r:
            return "file"
        r = conn.execute("SELECT id FROM clones WHERE bot_token=? AND id IS NOT ?", (tok, exclude_clone)).fetchone()
        if r:
            return "clone"
    return None

def _token_error_text(tok, exclude_file=None, exclude_clone=None):
    """Full validation. Returns (error_text_or_None, bot_username)."""
    if not valid_token_format(tok):
        return ("❌ <b>Token ka format galat hai.</b>\n\nSahi format: <code>123456789:AAExxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx</code>\n"
                "@BotFather se copy karke bhejo."), ""
    used = token_in_use(tok, exclude_file, exclude_clone)
    if used == "host":
        return ("🚫 <b>Ye is hosting bot ka hi token hai!</b>\n\nApna alag bot @BotFather se banao aur uska token do."), ""
    if used:
        return ("🚫 <b>Ye token pehle se kisi aur bot me use ho raha hai.</b>\n\nApna khud ka token do."), ""
    ok, info = verify_token_live(tok)
    if ok is False:
        return f"❌ {_esc(info)}", ""
    return None, (info if ok else "")

# ── Token injection into hosted projects ─────────────────────────────
_TOKEN_LITERAL_RE = re.compile(r"\b\d{6,12}:[A-Za-z0-9_-]{30,50}\b")
_TOKEN_ASSIGN_RE = re.compile(
    r"""(?P<pre>\b[A-Za-z0-9_]*(?i:token)[A-Za-z0-9_]*["']?\s*[:=]\s*)(?P<q>["'])(?P<val>[^"'\n]{0,160})(?P=q)""")
_PLACEHOLDER_RE = re.compile(r"(?i)(your|here|paste|enter|put|botfather|xxx|<|>|insert|replace|changeme|token)")
_ENV_LINE_RE = re.compile(r"(?im)^(?P<pre>[ \t]*(?:export[ \t]+)?[A-Za-z_0-9]*TOKEN[A-Za-z_0-9]*[ \t]*=[ \t]*)(?P<val>.*)$")
_TOKEN_ENV_NAMES = ("BOT_TOKEN", "TOKEN", "TELEGRAM_BOT_TOKEN", "TELEGRAM_TOKEN",
                    "API_TOKEN", "BOT_API_TOKEN", "TG_BOT_TOKEN", "TELEGRAM_API_TOKEN")

def patch_token_in_text(text, token, is_env=False):
    count = [0]
    if is_env:
        def repl_env(m):
            v = m.group("val").strip().strip("\"'")
            if v == "" or _TOKEN_LITERAL_RE.fullmatch(v) or _PLACEHOLDER_RE.search(v):
                count[0] += 1
                return m.group("pre") + token
            return m.group(0)
        return _ENV_LINE_RE.sub(repl_env, text), count[0]

    def repl_assign(m):
        v = m.group("val")
        if v == "" or _TOKEN_LITERAL_RE.fullmatch(v) or _PLACEHOLDER_RE.search(v):
            if v != token:
                count[0] += 1
            return m.group("pre") + m.group("q") + token + m.group("q")
        return m.group(0)

    def repl_lit(m):
        if m.group(0) == token:
            return m.group(0)
        count[0] += 1
        return token

    text = _TOKEN_ASSIGN_RE.sub(repl_assign, text)
    text = _TOKEN_LITERAL_RE.sub(repl_lit, text)
    return text, count[0]

_INJECT_EXT = {".py", ".js", ".mjs", ".cjs", ".json", ".ini", ".cfg", ".yml", ".yaml", ".toml"}
_SKIP_DIRS = {"node_modules", "venv", ".venv", "__pycache__", ".git", "site-packages"}

def inject_token_into_project(root, token):
    """Put the user's own bot token into the project so THEIR bot runs
    (not the host bot, not a placeholder). Returns number of replacements."""
    files = []
    if os.path.isfile(root):
        files = [root]
    else:
        for r, dirs, fns in os.walk(root):
            dirs[:] = [d for d in dirs if d not in _SKIP_DIRS]
            for fn in fns:
                files.append(os.path.join(r, fn))
            if len(files) > 600:
                break
    total = 0
    for fp in files:
        base = os.path.basename(fp).lower()
        ext = os.path.splitext(fp)[1].lower()
        is_env = base.startswith(".env") or ext == ".env"
        if not (is_env or ext in _INJECT_EXT):
            continue
        try:
            if os.path.getsize(fp) > 2 * 1024 * 1024:
                continue
            with open(fp, "r", encoding="utf-8", errors="surrogateescape") as f:
                src = f.read()
            new, n = patch_token_in_text(src, token, is_env)
            if n and new != src:
                with open(fp, "w", encoding="utf-8", errors="surrogateescape") as f:
                    f.write(new)
                total += n
        except Exception:
            logger.exception("Token inject failed for %s", fp)
    return total

_SECRET_ENV_HINTS = ("TOKEN", "SECRET", "PASSWORD", "PASSWD", "API_KEY", "APIKEY", "PRIVATE", "CREDENTIAL")

def build_child_env(token=None):
    """Clean environment for hosted code: host secrets are NOT inherited."""
    env = {k: v for k, v in os.environ.items()
           if not any(h in k.upper() for h in _SECRET_ENV_HINTS)}
    env["PYTHONUNBUFFERED"] = "1"
    if token:
        for k in _TOKEN_ENV_NAMES:
            env[k] = token
    return env

def _rec_token(rec):
    try:
        return rec["bot_token"] if "bot_token" in rec.keys() else None
    except Exception:
        return None

MEM_LIMIT_MB = int(os.environ.get("HOSTED_MEM_LIMIT_MB", "2048"))

def wrap_cmd_with_limits(cmd, ext):
    """Memory cap for hosted Python (Linux). Set HOSTED_MEM_LIMIT_MB=0 to disable."""
    if os.name != "posix" or MEM_LIMIT_MB <= 0 or ext != ".py" or not shutil.which("sh"):
        return cmd
    return ["sh", "-c", f'ulimit -v {MEM_LIMIT_MB * 1024} 2>/dev/null; exec "$@"', "sh"] + list(cmd)

def _terminate_proc(proc):
    """Stop the whole process group (hosted bot + anything it spawned)."""
    try:
        if os.name == "posix":
            try:
                os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
            except Exception:
                proc.terminate()
        else:
            proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            if os.name == "posix":
                try:
                    os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
                except Exception:
                    proc.kill()
            else:
                proc.kill()
            proc.wait()
    except Exception as e:
        logger.error("terminate error: %s", e)

# ── Safe archive extraction (zip-slip / symlink / bomb protection) ───
MAX_ARCHIVE_FILES = 3000
MAX_ARCHIVE_BYTES = 150 * 1024 * 1024

def _safe_dest(base, name):
    dest = os.path.abspath(os.path.join(base, name))
    if not (dest == base or dest.startswith(base + os.sep)):
        raise ValueError(f"Unsafe path in archive: {name}")
    return dest

def safe_extract_zip(zpath, dest):
    base = os.path.abspath(dest)
    with zipfile.ZipFile(zpath) as z:
        infos = z.infolist()
        if len(infos) > MAX_ARCHIVE_FILES:
            raise ValueError("Archive me bahut zyada files hain")
        if sum(i.file_size for i in infos) > MAX_ARCHIVE_BYTES:
            raise ValueError("Archive extract hone par bahut bada hai")
        for i in infos:
            _safe_dest(base, i.filename)
            if ((i.external_attr >> 16) & 0o170000) == 0o120000:
                raise ValueError("Archive me symlink allowed nahi hai")
            if i.flag_bits & 0x1:
                raise ValueError("Password-protected archive allowed nahi hai")
        z.extractall(base)

def safe_extract_tar(tpath, dest, mode):
    base = os.path.abspath(dest)
    with tarfile.open(tpath, mode) as t:
        members = t.getmembers()
        if len(members) > MAX_ARCHIVE_FILES:
            raise ValueError("Archive me bahut zyada files hain")
        if sum(max(0, m.size) for m in members) > MAX_ARCHIVE_BYTES:
            raise ValueError("Archive extract hone par bahut bada hai")
        for m in members:
            _safe_dest(base, m.name)
            if m.issym() or m.islnk() or m.isdev():
                raise ValueError("Archive me link/device file allowed nahi hai")
        try:
            t.extractall(base, filter="data")
        except TypeError:
            t.extractall(base)

# ── Security scanner ─────────────────────────────────────────────────
SCAN_MAX_FILES = 400
SCAN_MAX_FILE_BYTES = 2 * 1024 * 1024
_BLOCKED_EXT = {".exe", ".dll", ".so", ".dylib", ".bat", ".cmd", ".ps1", ".msi",
                ".apk", ".scr", ".vbs", ".jar", ".com", ".elf"}
_CODE_EXT = {".py", ".js", ".mjs", ".cjs", ".sh", ".bash", ".env", ".yml", ".yaml",
             ".toml", ".cfg", ".ini"}

# (weight, category, regex, message).  weight >= 100 => always BLOCK.
SCAN_RULES = [
    (100, "host_access", r"HOSTING_BOT\.py|fampay_api_key|zapupi_zap_key|(?:FROM|INTO|UPDATE)\s+(?:premium_payments|clone_orders|bot_settings)\b",
     "Host bot ka database / payment keys access karne ki koshish"),
    (100, "reverse_shell", r"/dev/tcp/|bash\s+-i\s*>&|/bin/(?:ba)?sh\s+-i\b|\bnc(?:at)?\s+(?:-\w+\s+)*-e\b|pty\.spawn\s*\(|socat\s+.*exec:",
     "Reverse-shell / remote-access pattern"),
    (100, "destructive", r"rm\s+-rf\s+(?:/|~|\$HOME|\*)|shutil\.rmtree\(\s*[\"']/[\"']|\bmkfs\.|\bdd\s+if=\S+\s+of=/dev/|:\(\)\s*\{\s*:\s*\|\s*:\s*&\s*\}\s*;\s*:",
     "System-wipe / fork-bomb jaisa destructive command"),
    (100, "miner", r"xmrig|minerd|cpuminer|stratum\+tcp|cryptonight|nicehash|randomx|ethminer|nanominer",
     "Crypto-miner"),
    (100, "stealer", r"Login Data|\.config/(?:google-chrome|chromium|BraveSoftware)|AppData[\\/]+Local[\\/]+(?:Google|BraveSoftware)|wallet\.dat|\.ssh/id_|/etc/(?:passwd|shadow)|\.aws/credentials|\.bash_history|Local Storage[\\/]+leveldb",
     "Password / token / wallet stealer pattern"),
    (100, "obfuscated_exec", r"\b(?:exec|eval)\s*\(\s*[\w\.]*(?:b64decode|decompress|unhexlify|fromhex|marshal|codecs\.decode)|marshal\.loads\s*\(|\b(?:exec|eval)\s*\(\s*compile\s*\(",
     "Hidden / obfuscated code execution"),
    (100, "remote_exec", r"(?:curl|wget)[^\n]*\|\s*(?:sudo\s+)?(?:ba)?sh|\b(?:exec|eval)\s*\(\s*(?:requests|urllib|urlopen|httpx)",
     "Internet se code download karke chalana"),
    (100, "net_attack", r"slowloris|\bhping3?\b|masscan|syn[_\- ]?flood|udp[_\- ]?flood|\bLOIC\b|\bHOIC\b|SOCK_RAW",
     "DDoS / network attack tool"),
    (100, "process_kill", r"(?:os\.system|subprocess\.\w+|os\.popen)\s*\([^)\n]*\b(?:pkill|killall|taskkill)\b|^\s*(?:pkill|killall)\s|kill\s+-9\s+-?1\b",
     "Dusre processes ko kill karne ki koshish"),
    (100, "priv_esc", r"os\.(?:setuid|setgid|chroot)\s*\(|chmod\s+(?:-R\s+)?777\s+/",
     "Privilege escalation / system permission change"),
    (100, "proc_snoop", r"/proc/(?:self|\d+|\*)/(?:environ|cmdline|mem|maps)",
     "Server ke secrets (environ/memory) padhne ki koshish"),
    (2, "metadata_db", r"metadata\.db", "Host metadata database ka naam use ho raha hai"),
    (3, "ddos_word", r"\bddos\b|\bbooter\b|\bstresser\b", "DDoS / stresser jaisa shabd"),
    (4, "env_dump", r"dict\(\s*os\.environ\s*\)|os\.environ\.(?:copy|items)\s*\(|\bprintenv\b|json\.dumps\(\s*(?:dict\()?os\.environ",
     "Environment variables dump"),
    (4, "exfil", r"discord(?:app)?\.com/api/webhooks|webhook\.site|pastebin\.com/api|transfer\.sh|anonfiles",
     "Data bhejne wala suspicious endpoint"),
    (2, "shell_exec", r"os\.system\s*\(|subprocess\.\w+\([^)]*shell\s*=\s*True|\bos\.popen\s*\(|child_process",
     "Shell command execution"),
    (1, "dyn_exec", r"(?<![\w.])(?:exec|eval)\s*\(|new\s+Function\s*\(", "Dynamic code execution"),
    (3, "path_traversal", r"(?:\.\./){2,}|open\s*\(\s*[\"']/(?:etc|root|home|var|usr|mnt|proc)",
     "Apne folder ke bahar ki files access"),
    (2, "proc_access", r"os\.kill\s*\(|psutil\.process_iter", "Dusre process ka access"),
    (2, "ctypes", r"\bimport\s+ctypes\b|from\s+ctypes\b|ffi-napi|node-ffi", "Native code call"),
    (4, "hex_blob", r"(?:\\x[0-9a-fA-F]{2}){40,}", "Encoded / obfuscated payload"),
    (3, "packed", r"__pyarmor__|pyarmor_runtime", "Packed / obfuscated code"),
]
_SCAN_RULES_C = [(w, c, re.compile(rx, re.I | re.M), m) for (w, c, rx, m) in SCAN_RULES]

def _iter_scan_files(target):
    if os.path.isfile(target):
        yield target
        return
    n = 0
    for root, dirs, files in os.walk(target):
        dirs[:] = [d for d in dirs if d not in _SKIP_DIRS]
        for fn in files:
            n += 1
            if n > SCAN_MAX_FILES:
                return
            yield os.path.join(root, fn)

def scan_project(target, main_file=None, uploader_id=None, sha=None):
    findings, state = [], {"score": 0, "blocked": False}
    base = target if os.path.isdir(target) else os.path.dirname(target)

    def add(w, cat, msg, fp=None, line=None):
        try:
            rel = os.path.relpath(fp, base) if fp else ""
        except Exception:
            rel = os.path.basename(fp or "")
        findings.append({"w": w, "cat": cat, "msg": msg, "file": rel, "line": line})
        if w >= 100:
            state["blocked"] = True
        else:
            state["score"] += w

    dyn_rules = [(100, "host_path", re.compile(re.escape(BASE_DIR)), "Host server ke folder path ka use")]
    scanned = 0
    for fp in _iter_scan_files(target):
        ext = os.path.splitext(fp)[1].lower()
        name = os.path.basename(fp).lower()
        try:
            size = os.path.getsize(fp)
            with open(fp, "rb") as f:
                head = f.read(4)
        except OSError:
            continue
        if ext in _BLOCKED_EXT:
            add(100, "binary", f"Executable / binary file allowed nahi ({ext})", fp)
            continue
        if head[:4] == b"\x7fELF" or head[:4] in (b"\xca\xfe\xba\xbe", b"\xcf\xfa\xed\xfe") \
                or (head[:2] == b"MZ" and ext not in _CODE_EXT and ext not in (".txt", ".json", ".md")):
            add(100, "binary", "Compiled executable file mili", fp)
            continue
        is_req = name.startswith("requirements") and ext == ".txt"
        is_code = ext in _CODE_EXT or name.startswith(".env")
        is_json = ext == ".json"
        if not (is_req or is_code or is_json) or size > SCAN_MAX_FILE_BYTES:
            continue
        try:
            with open(fp, "r", encoding="utf-8", errors="replace") as f:
                text = f.read()
        except Exception:
            continue
        scanned += 1
        if BOT_TOKEN and BOT_TOKEN in text:
            add(100, "host_token", "Hosting bot ka apna token use karne ki koshish", fp)
        if is_req:
            for i, ln in enumerate(text.splitlines(), 1):
                s = ln.strip().lower()
                if s.startswith(("git+", "http://", "https://", "--index-url", "--extra-index-url", "-i ", "--trusted-host")) \
                        or "@ http" in s or "@ git+" in s:
                    add(4, "req_source", "Requirements me untrusted package source", fp, i)
            continue
        if is_json:
            continue
        if ext in (".js", ".mjs", ".cjs"):
            text = re.sub(r"(?m)^[ \t]*//.*$", "", text)
        else:
            text = re.sub(r"(?m)^[ \t]*#.*$", "", text)
        for w, cat, rx, msg in _SCAN_RULES_C + dyn_rules:
            hits = 0
            for m in rx.finditer(text):
                add(w, cat, msg, fp, text.count("\n", 0, m.start()) + 1)
                hits += 1
                if hits >= 3:
                    break

    # Syntax check on the entry file: broken junk files must not run.
    if main_file and os.path.isfile(main_file):
        mext = os.path.splitext(main_file)[1].lower()
        if mext == ".py":
            try:
                with open(main_file, "r", encoding="utf-8", errors="replace") as f:
                    ast.parse(f.read())
            except SyntaxError as e:
                add(100, "syntax", f"Python file me syntax error (line {e.lineno}) — ye file chal hi nahi sakti", main_file, e.lineno)
            except (ValueError, MemoryError):
                add(100, "syntax", "Python file invalid hai", main_file)
        elif mext == ".js" and shutil.which("node"):
            try:
                r = subprocess.run(["node", "--check", main_file], capture_output=True, timeout=15)
                if r.returncode != 0:
                    add(100, "syntax", "JavaScript file me syntax error — ye file chal hi nahi sakti", main_file)
            except Exception:
                pass

    # Same file already uploaded by a different user => possible copied/stolen file.
    if sha and uploader_id is not None:
        try:
            with db_lock:
                r = conn.execute("SELECT user_id FROM files WHERE sha256=? AND user_id!=? LIMIT 1", (sha, uploader_id)).fetchone()
            if r:
                add(1, "duplicate", f"Ye same file pehle user {r[0]} ne bhi upload ki hai (copy/chori ho sakti hai)")
        except Exception:
            pass

    score = state["score"]
    mode = str(get_setting("scan_mode", "") or "").strip().lower()
    if mode not in ("lenient", "standard", "strict"):
        mode = "strict" if scan_strict_enabled() else "standard"
    t_review, t_block = {"lenient": (8, 14), "standard": (6, 12), "strict": (3, 7)}[mode]
    if state["blocked"] or score >= t_block:
        verdict = "BLOCK"
    elif score >= t_review:
        verdict = "REVIEW"
    else:
        verdict = "CLEAN"
    return {"verdict": verdict, "score": score, "files": scanned, "findings": findings, "sha": sha}

def fmt_scan_report(rep, admin=True, limit=10):
    icon = {"CLEAN": "✅", "REVIEW": "🟡", "BLOCK": "🔴"}.get(rep.get("verdict"), "❔")
    lines = [f"{icon} <b>Security Scan: {rep.get('verdict')}</b> (score {rep.get('score')}, files {rep.get('files')})"]
    seen, n = set(), 0
    for f in sorted(rep.get("findings", []), key=lambda x: -x["w"]):
        key = (f["msg"], f["file"], f["line"]) if admin else f["msg"]
        if key in seen:
            continue
        seen.add(key)
        n += 1
        if n > limit:
            lines.append("…")
            break
        loc = f" — <code>{_esc(f['file'])}{(':' + str(f['line'])) if f['line'] else ''}</code>" if admin and f["file"] else ""
        lines.append(f"• {'🔴' if f['w'] >= 100 else '🟡'} {_esc(f['msg'])}{loc}")
    if not rep.get("findings"):
        lines.append("Koi suspicious pattern nahi mila.")
    return "\n".join(lines)

def _log_scan(user_id, name, rep):
    try:
        slim = [{"w": f["w"], "msg": f["msg"], "file": f["file"], "line": f["line"]} for f in rep["findings"][:30]]
        with db_lock:
            conn.execute("INSERT INTO scan_logs(user_id,file_name,verdict,score,findings,created_at) VALUES(?,?,?,?,?,?)",
                         (user_id, name, rep["verdict"], rep["score"], json.dumps(slim), datetime.utcnow().isoformat()))
            conn.commit()
    except Exception:
        logger.exception("scan log failed")

# ── Force-join channels ──────────────────────────────────────────────
_fj_cache = {}

def fc_enabled():
    return _flag("force_join", "1")

def fc_list():
    with db_lock:
        return conn.execute("SELECT id,chat_ref,title,url FROM force_channels ORDER BY id").fetchall()

def force_join_gate(chat_id, user_id, fresh=False):
    """True = user may continue. Otherwise shows the join prompt and returns False."""
    if user_id in admin_ids or not fc_enabled():
        return True
    chans = fc_list()
    if not chans:
        return True
    now = time.time()
    if not fresh and now - _fj_cache.get(user_id, 0) < 45:
        return True
    missing = []
    for ch in chans:
        try:
            m = bot.get_chat_member(ch["chat_ref"], user_id)
            if m.status in ("left", "kicked"):
                missing.append(ch)
        except Exception as e:
            logger.warning("Force-join check failed for %s: %s", ch["chat_ref"], e)  # fail-open
    if not missing:
        _fj_cache[user_id] = now
        return True
    _fj_cache.pop(user_id, None)
    kb = InlineKeyboardMarkup(row_width=1)
    for ch in missing:
        if ch["url"]:
            kb.add(InlineKeyboardButton("📢 Join " + (ch["title"] or "Channel"), url=ch["url"]))
    kb.add(InlineKeyboardButton("✅ I Joined — Verify", callback_data="x_fj:check"))
    bot.send_message(chat_id,
        "🔒 <b>Pehle ye channel(s) join karo</b>\n\n"
        "✨ Bot use karne ke liye niche diye gaye channel join karna zaroori hai.\n"
        "Join karke <b>✅ I Joined — Verify</b> dabao 👇", reply_markup=kb)
    return False

@bot.callback_query_handler(func=lambda c: bool(c.data) and c.data.startswith("x_fj:"))
def ext_force_join_callback(call):
    uid, chat_id = call.from_user.id, call.message.chat.id
    if force_join_gate(chat_id, uid, fresh=True):
        bot.answer_callback_query(call.id, "✅ Verified!")
        try:
            bot.delete_message(chat_id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(chat_id, "🎉 <b>Verified!</b> Ab bot use kar sakte ho.\n/start dabao.", reply_markup=main_menu_kb())
    else:
        bot.answer_callback_query(call.id, "❌ Abhi sab channel join nahi kiye.", show_alert=True)

# ── Premium (custom) emoji layer ─────────────────────────────────────
_pe_map, _pe_re = {}, None

def pe_enabled():
    return _flag("premium_emoji", "1")

def pe_reload():
    global _pe_map, _pe_re
    with db_lock:
        rows = conn.execute("SELECT base,emoji_id FROM premium_emoji").fetchall()
    _pe_map = {r[0]: r[1] for r in rows}
    if _pe_map:
        keys = sorted(_pe_map.keys(), key=len, reverse=True)
        _pe_re = re.compile("(?:" + "|".join(re.escape(k) for k in keys) + ")\ufe0f?")
    else:
        _pe_re = None

pe_reload()

def premium_emojify(text):
    if not text or not _pe_map or _pe_re is None or not pe_enabled():
        return text
    out, in_code = [], 0
    for part in re.split(r"(<[^>]*>)", text):
        if part.startswith("<") and part.endswith(">"):
            low = part.lower()
            if low.startswith(("<code", "<pre")):
                in_code += 1
            elif low.startswith(("</code", "</pre")):
                in_code = max(0, in_code - 1)
            out.append(part)
        elif in_code or not part:
            out.append(part)
        else:
            out.append(_pe_re.sub(
                lambda m: f'<tg-emoji emoji-id="{_pe_map.get(m.group(0).replace(chr(0xfe0f), ""), "")}">{m.group(0)}</tg-emoji>'
                if _pe_map.get(m.group(0).replace(chr(0xfe0f), "")) else m.group(0), part))
    return "".join(out)

def _pe_applicable(kw):
    return kw.get("parse_mode", "HTML") in (None, "HTML") and not kw.get("entities") and not kw.get("caption_entities")

def _pe_err(e):
    s = str(e).lower()
    return "entit" in s or "emoji" in s or "parse" in s

def _install_pe_wrappers():
    o_send, o_edit_t, o_edit_c = bot.send_message, bot.edit_message_text, bot.edit_message_caption
    o_photo, o_doc = bot.send_photo, bot.send_document

    def send_message(chat_id, text, *a, **k):
        t2 = premium_emojify(text) if _pe_applicable(k) else text
        if t2 != text:
            try:
                return o_send(chat_id, t2, *a, **k)
            except Exception as e:
                if not _pe_err(e):
                    raise
        return o_send(chat_id, text, *a, **k)

    def edit_message_text(text, *a, **k):
        t2 = premium_emojify(text) if _pe_applicable(k) else text
        if t2 != text:
            try:
                return o_edit_t(t2, *a, **k)
            except Exception as e:
                if not _pe_err(e):
                    raise
        return o_edit_t(text, *a, **k)

    def edit_message_caption(caption, *a, **k):
        c2 = premium_emojify(caption) if _pe_applicable(k) else caption
        if c2 != caption:
            try:
                return o_edit_c(c2, *a, **k)
            except Exception as e:
                if not _pe_err(e):
                    raise
        return o_edit_c(caption, *a, **k)

    def _cap_wrapper(orig):
        def inner(chat_id, media, *a, **k):
            cap = k.get("caption")
            if cap and _pe_applicable(k):
                c2 = premium_emojify(cap)
                if c2 != cap:
                    k2 = dict(k); k2["caption"] = c2
                    try:
                        return orig(chat_id, media, *a, **k2)
                    except Exception as e:
                        if not _pe_err(e):
                            raise
            return orig(chat_id, media, *a, **k)
        return inner

    bot.send_message, bot.edit_message_text, bot.edit_message_caption = send_message, edit_message_text, edit_message_caption
    bot.send_photo, bot.send_document = _cap_wrapper(o_photo), _cap_wrapper(o_doc)

_install_pe_wrappers()

def _utf16_slice(text, off, length):
    b = text.encode("utf-16-le")
    return b[2 * off:2 * (off + length)].decode("utf-16-le", errors="ignore")

def _pe_save(base, eid):
    base = base.replace("\ufe0f", "")
    if not base or not eid:
        return False
    with db_lock:
        conn.execute("INSERT OR REPLACE INTO premium_emoji(base,emoji_id) VALUES(?,?)", (base, str(eid)))
        conn.commit()
    return True

def pe_capture_receive(message):
    if message.from_user.id not in admin_ids:
        return
    txt = message.text or message.caption or ""
    ents = (message.entities or []) + (message.caption_entities or [])
    n = 0
    for e in ents:
        if getattr(e, "type", "") == "custom_emoji" and getattr(e, "custom_emoji_id", None):
            if _pe_save(_utf16_slice(txt, e.offset, e.length), e.custom_emoji_id):
                n += 1
    pe_reload()
    bot.send_message(message.chat.id,
        f"✅ <b>{n}</b> premium emoji save hue." if n else
        "❌ Is message me koi premium (custom) emoji nahi mila. Premium emoji bhejo ya /cancel.",
        reply_markup=admin_panel_kb())

def pe_import_receive(message):
    if message.from_user.id not in admin_ids:
        return
    raw = (message.text or "").strip()
    if raw.lower() == "/cancel":
        bot.send_message(message.chat.id, "❌ Cancelled.", reply_markup=admin_panel_kb()); return
    name = raw.rstrip("/").split("/")[-1].split("?")[0]
    try:
        st = bot.get_sticker_set(name)
        n = 0
        for s in st.stickers:
            eid = getattr(s, "custom_emoji_id", None)
            if eid and s.emoji and _pe_save(s.emoji, eid):
                n += 1
        pe_reload()
        bot.send_message(message.chat.id, f"✅ Pack <b>{_esc(name)}</b> se <b>{n}</b> premium emoji import hue.", reply_markup=admin_panel_kb())
    except Exception as e:
        p = bot.send_message(message.chat.id, f"❌ Pack nahi mila: {_esc(e)}\n\nSahi emoji-pack link bhejo (t.me/addemoji/...) ya /cancel.")
        bot.register_next_step_handler(p, pe_import_receive)

def pe_menu(chat_id, message_id=None):
    sample = " ".join(list(_pe_map.keys())[:10]) or "—"
    text = ("🌟 <b>PREMIUM EMOJI</b>\n\n"
            f"Status: <b>{_onoff(pe_enabled())}</b>\n"
            f"Saved emoji: <b>{len(_pe_map)}</b>\n"
            f"Preview: {sample}\n\n"
            "ℹ️ Bot ke messages me normal emoji apne aap premium version se badal jate hain.\n"
            "⚠️ Telegram ki shart: text me custom emoji tabhi dikhte hain jab bot ne Fragment se extra username kharida ho; "
            "warna normal emoji hi dikhega (koi error nahi).")
    kb = InlineKeyboardMarkup(row_width=1)
    kb.add(InlineKeyboardButton("🔁 Toggle: " + _onoff(pe_enabled()), callback_data="x_adm:pe_toggle"),
           InlineKeyboardButton("📥 Import Emoji Pack (link)", callback_data="x_adm:pe_import"),
           InlineKeyboardButton("➕ Add by sending premium emoji", callback_data="x_adm:pe_add"),
           InlineKeyboardButton("🗑 Clear All", callback_data="x_adm:pe_clear"),
           InlineKeyboardButton("🔙 Back", callback_data="admin_back"))
    _edit_or_send(chat_id, message_id, text, kb)

# ── Admin panel additions ────────────────────────────────────────────
def _ext_admin_rows(kb):
    fa, pa = free_auto_approve(), premium_auto_approve()
    kb.add(InlineKeyboardButton("🆓 Free Auto-Approve: " + _onoff(fa),
                                callback_data="admin_python_approval_on" if fa else "admin_python_approval_off"))
    kb.add(InlineKeyboardButton("💎 Premium Auto-Approve: " + _onoff(pa),
                                callback_data="admin_premium_python_approval_on" if pa else "admin_premium_python_approval_off"))
    kb.add(InlineKeyboardButton("🛡 Security Scan: " + _onoff(security_scan_enabled()), callback_data="x_adm:scan_toggle"),
           InlineKeyboardButton("🔒 Strict: " + _onoff(scan_strict_enabled()), callback_data="x_adm:strict_toggle"))
    kb.add(InlineKeyboardButton("📜 Scan Reports", callback_data="x_adm:scan_logs"),
           InlineKeyboardButton("📢 Force Channels", callback_data="x_adm:fc"))
    kb.add(InlineKeyboardButton("🧬 Clones", callback_data="x_adm:clones"),
           InlineKeyboardButton("🌟 Premium Emoji", callback_data="x_adm:pe"))
    kb.add(InlineKeyboardButton("🎁 Referral & Coins", callback_data="x_adm:ref"),
           InlineKeyboardButton("📣 Clone Broadcast", callback_data="x_adm:cl_bc"))
    kb.add(InlineKeyboardButton("🛠 PRO TOOLS", callback_data="x4:menu"))
    kb.add(InlineKeyboardButton("👑 Super Admin Tools", callback_data="x3:menu"))

def dashboard_extra_lines():
    try:
        with db_lock:
            nc = conn.execute("SELECT COUNT(*) FROM force_channels").fetchone()[0]
            ncl = conn.execute("SELECT COUNT(*) FROM clones").fetchone()[0]
            nrun = conn.execute("SELECT COUNT(*) FROM clones WHERE status='Running'").fetchone()[0]
            nblock = conn.execute("SELECT COUNT(*) FROM scan_logs WHERE verdict='BLOCK'").fetchone()[0]
        return (f"\n🆓 Free Auto-Approve: <b>{_onoff(free_auto_approve())}</b>"
                f"\n💎 Premium Auto-Approve: <b>{_onoff(premium_auto_approve())}</b>"
                f"\n🛡 Security Scan: <b>{_onoff(security_scan_enabled())}</b>"
                f"{' (Strict)' if scan_strict_enabled() else ''} — blocked: <b>{nblock}</b>"
                f"\n📢 Force Channels: <b>{nc}</b> ({_onoff(fc_enabled())})"
                f"\n🧬 Clones: <b>{nrun}/{ncl}</b> running")
    except Exception:
        return ""

def _parse_chat_ref(raw):
    raw = raw.strip()
    if re.fullmatch(r"-?\d{5,20}", raw):
        return int(raw)
    m = re.match(r"(?:https?://)?t\.me/([A-Za-z0-9_]{4,32})/?$", raw)
    if m:
        return "@" + m.group(1)
    if re.fullmatch(r"@[A-Za-z0-9_]{4,32}", raw):
        return raw
    return None

def _fc_save(chat_id_num, title, url):
    with db_lock:
        conn.execute("INSERT OR REPLACE INTO force_channels(chat_ref,title,url,added_at) VALUES(?,?,?,?)",
                     (str(chat_id_num), title, url, datetime.utcnow().isoformat()))
        conn.commit()
    _fj_cache.clear()

def _fc_link_receive(message, chat_num, title):
    if message.from_user.id not in admin_ids:
        return
    link = (message.text or "").strip()
    if link.lower() == "/cancel":
        bot.send_message(message.chat.id, "❌ Cancelled.", reply_markup=admin_panel_kb()); return
    if not re.match(r"^https://t\.me/\S+$", link):
        p = bot.send_message(message.chat.id, "❌ Link <code>https://t.me/...</code> format me bhejo ya /cancel.")
        bot.register_next_step_handler(p, _fc_link_receive, chat_num, title); return
    _fc_save(chat_num, title, link)
    bot.send_message(message.chat.id, f"✅ Channel add ho gaya: <b>{_esc(title)}</b>", reply_markup=admin_panel_kb())

def _fc_add_receive(message):
    if message.from_user.id not in admin_ids:
        return
    raw = (message.text or "").strip()
    if raw.lower() == "/cancel":
        bot.send_message(message.chat.id, "❌ Cancelled.", reply_markup=admin_panel_kb()); return
    ref = _parse_chat_ref(raw)
    if ref is None:
        p = bot.send_message(message.chat.id, "❌ Format galat. <code>@channelname</code>, <code>https://t.me/channelname</code> ya <code>-100123...</code> bhejo, ya /cancel.")
        bot.register_next_step_handler(p, _fc_add_receive); return
    try:
        chat = bot.get_chat(ref)
    except Exception as e:
        p = bot.send_message(message.chat.id, f"❌ Channel nahi mila: {_esc(e)}\n\nDobara bhejo ya /cancel.")
        bot.register_next_step_handler(p, _fc_add_receive); return
    try:
        me = bot.get_me()
        is_admin = bot.get_chat_member(chat.id, me.id).status in ("administrator", "creator")
    except Exception:
        is_admin = False
    if not is_admin:
        bot.send_message(message.chat.id,
            "⚠️ <b>Pehle bot ko is channel me ADMIN banao</b> (warna member check nahi ho payega), phir dobara add karo.",
            reply_markup=admin_panel_kb()); return
    title = chat.title or str(chat.username or chat.id)
    url = f"https://t.me/{chat.username}" if getattr(chat, "username", None) else getattr(chat, "invite_link", None)
    if not url:
        try:
            url = bot.export_chat_invite_link(chat.id)
        except Exception:
            url = None
    if not url:
        p = bot.send_message(message.chat.id, "🔗 Ye private channel hai. Uska invite link (<code>https://t.me/+...</code>) bhejo:")
        bot.register_next_step_handler(p, _fc_link_receive, chat.id, title); return
    _fc_save(chat.id, title, url)
    bot.send_message(message.chat.id, f"✅ Force channel add ho gaya: <b>{_esc(title)}</b>", reply_markup=admin_panel_kb())

def fc_menu(chat_id, message_id=None):
    rows = fc_list()
    body = "\n".join(f"• <b>{_esc(r['title'])}</b>" for r in rows) or "Abhi koi channel add nahi hai."
    text = (f"📢 <b>FORCE CHANNELS</b>\n\nStatus: <b>{_onoff(fc_enabled())}</b>\n\n{body}\n\n"
            "ℹ️ Bot ko har channel me admin banana zaroori hai.")
    kb = InlineKeyboardMarkup(row_width=1)
    for r in rows:
        kb.add(InlineKeyboardButton("❌ Remove " + (r["title"] or "channel")[:30], callback_data=f"x_adm:fc_del:{r['id']}"))
    kb.add(InlineKeyboardButton("➕ Add Channel", callback_data="x_adm:fc_add"),
           InlineKeyboardButton("🔁 Force Join: " + _onoff(fc_enabled()), callback_data="x_adm:fc_toggle"),
           InlineKeyboardButton("🔙 Back", callback_data="admin_back"))
    _edit_or_send(chat_id, message_id, text, kb)

def scan_logs_screen(chat_id, message_id=None):
    with db_lock:
        rows = conn.execute("SELECT user_id,file_name,verdict,score,findings,created_at FROM scan_logs ORDER BY id DESC LIMIT 12").fetchall()
    if not rows:
        body = "Abhi koi scan report nahi hai."
    else:
        parts = []
        for r in rows:
            icon = {"CLEAN": "✅", "REVIEW": "🟡", "BLOCK": "🔴"}.get(r[2], "❔")
            try:
                top = json.loads(r[4] or "[]")[:1]
                why = f"\n   ↳ {_esc(top[0]['msg'])}" if top else ""
            except Exception:
                why = ""
            parts.append(f"{icon} <code>{r[0]}</code> — {_esc(r[1])} — {r[2]} ({r[3]}){why}")
        body = "\n".join(parts)
    kb = InlineKeyboardMarkup().add(InlineKeyboardButton("🔙 Admin Panel", callback_data="admin_back"))
    _edit_or_send(chat_id, message_id, "📜 <b>SECURITY SCAN REPORTS (latest 12)</b>\n\n" + body, kb)

@bot.callback_query_handler(func=lambda c: bool(c.data) and c.data.startswith("x_adm:"))
def ext_admin_callback(call):
    uid, chat_id, mid = call.from_user.id, call.message.chat.id, call.message.message_id
    if uid not in admin_ids:
        bot.answer_callback_query(call.id, "⛔ Not authorized.", show_alert=True); return
    parts = call.data.split(":")
    act = parts[1]
    arg = parts[2] if len(parts) > 2 else None
    try:
        if act in ("scan_toggle", "strict_toggle"):
            v = _toggle("security_scan" if act == "scan_toggle" else "scan_strict", "1" if act == "scan_toggle" else "0")
            log_admin(act, "ON" if v else "OFF")
            bot.answer_callback_query(call.id, ("Security Scan " if act == "scan_toggle" else "Strict mode ") + _onoff(v))
            try: bot.edit_message_reply_markup(chat_id, mid, reply_markup=admin_panel_kb())
            except Exception: pass
        elif act == "scan_logs":
            bot.answer_callback_query(call.id); scan_logs_screen(chat_id, mid)
        elif act == "fc":
            bot.answer_callback_query(call.id); fc_menu(chat_id, mid)
        elif act == "fc_toggle":
            _toggle("force_join", "1"); _fj_cache.clear()
            bot.answer_callback_query(call.id); fc_menu(chat_id, mid)
        elif act == "fc_del":
            with db_lock:
                conn.execute("DELETE FROM force_channels WHERE id=?", (int(arg),)); conn.commit()
            _fj_cache.clear()
            bot.answer_callback_query(call.id, "Removed"); fc_menu(chat_id, mid)
        elif act == "fc_add":
            bot.answer_callback_query(call.id)
            p = bot.send_message(chat_id, "📢 <b>Add Force Channel</b>\n\nChannel ka <code>@username</code>, <code>t.me</code> link ya <code>-100...</code> ID bhejo.\n"
                                          "⚠️ Bot us channel me admin hona chahiye.\n/cancel to abort")
            bot.register_next_step_handler(p, _fc_add_receive)
        elif act == "pe":
            bot.answer_callback_query(call.id); pe_menu(chat_id, mid)
        elif act == "pe_toggle":
            _toggle("premium_emoji", "1"); bot.answer_callback_query(call.id); pe_menu(chat_id, mid)
        elif act == "pe_clear":
            with db_lock:
                conn.execute("DELETE FROM premium_emoji"); conn.commit()
            pe_reload(); bot.answer_callback_query(call.id, "Cleared"); pe_menu(chat_id, mid)
        elif act == "pe_import":
            bot.answer_callback_query(call.id)
            p = bot.send_message(chat_id, "📥 Custom emoji pack ka link bhejo (jaise <code>https://t.me/addemoji/PackName</code>)\n/cancel to abort")
            bot.register_next_step_handler(p, pe_import_receive)
        elif act == "pe_add":
            bot.answer_callback_query(call.id)
            p = bot.send_message(chat_id, "➕ Ek ya kai <b>premium emoji</b> ek message me bhejo.\n/cancel to abort")
            bot.register_next_step_handler(p, pe_capture_receive)
        elif act == "ref":
            bot.answer_callback_query(call.id); ref_admin_menu(chat_id, mid)
        elif act == "ref_toggle":
            _toggle("referral_enabled", "1"); bot.answer_callback_query(call.id); ref_admin_menu(chat_id, mid)
        elif act in ("ref_reward", "ref_price"):
            bot.answer_callback_query(call.id)
            key, label = ("referral_reward", "coins per referral") if act == "ref_reward" else ("clone_coin_price", "clone price in coins")
            p = bot.send_message(chat_id, f"✏️ Naya <b>{label}</b> bhejo (number, 0–100000).\n/cancel to abort")
            bot.register_next_step_handler(p, _ref_set_receive, key, label)
        elif act == "ref_adjust":
            bot.answer_callback_query(call.id)
            p = bot.send_message(chat_id, "💰 Format: <code>user_id amount</code>\nJaise <code>12345 20</code> (add) ya <code>12345 -10</code> (remove).\n/cancel to abort")
            bot.register_next_step_handler(p, _ref_adjust_receive)
        elif act == "cl_bc":
            bot.answer_callback_query(call.id)
            p = bot.send_message(chat_id, "📣 <b>Clone Broadcast</b>\n\nWo message bhejo jo sabhi clone owners ko jayega.\n/cancel to abort")
            bot.register_next_step_handler(p, _clone_bc_receive)
        elif act == "clones":
            bot.answer_callback_query(call.id); clones_screen(chat_id, mid, admin=True, uid=uid)
        else:
            bot.answer_callback_query(call.id, "Unknown action")
    except Exception:
        logger.exception("ext_admin_callback failed")
        try: bot.answer_callback_query(call.id, "Error", show_alert=True)
        except Exception: pass

# ── Direct Clone: collect config -> pay -> build -> run ─────────────
pending_clone_cfg = {}
clone_procs, clone_lock, _clone_restarts = {}, threading.Lock(), {}

def start_clone(cid):
    with db_lock:
        row = conn.execute("SELECT * FROM clones WHERE id=?", (cid,)).fetchone()
    if not row:
        return False, "Clone not found"
    with clone_lock:
        p = clone_procs.get(cid)
        if p and p.poll() is None:
            return True, "already running"
    path = os.path.join(row["folder"] or "", "HOSTING_BOT.py")
    if not os.path.isfile(path):
        return False, "Clone files missing"
    cpu, mem, _ = get_system_load()
    if cpu >= CPU_THRESHOLD or mem >= MEMORY_THRESHOLD:
        return False, f"Server busy (CPU {cpu}%, RAM {mem}%)"
    env = build_child_env()
    env["ADMIN_PASSWORD"] = row["admin_password"] or ""
    log_path = os.path.join(LOGS_DIR, f"clone_{cid}.log")
    lf = open(log_path, "ab")
    try:
        proc = subprocess.Popen([sys.executable, path], cwd=row["folder"], env=env, stdout=lf,
                                stderr=subprocess.STDOUT, start_new_session=(os.name == "posix"))
    finally:
        lf.close()
    with clone_lock:
        clone_procs[cid] = proc
    with db_lock:
        conn.execute("UPDATE clones SET status='Running', pid=?, want_running=1 WHERE id=?", (proc.pid, cid)); conn.commit()
    try:
        if row["bot_token"]:
            threading.Thread(target=apply_clone_bio, args=(row["bot_token"],), daemon=True).start()
    except Exception:
        pass

    def _mon():
        t0 = time.time()
        code = proc.wait()
        with clone_lock:
            if clone_procs.get(cid) is proc:
                clone_procs.pop(cid, None)
        with db_lock:
            conn.execute("UPDATE clones SET status='Stopped', pid=NULL WHERE id=?", (cid,)); conn.commit()
            r2 = conn.execute("SELECT want_running, owner_id FROM clones WHERE id=?", (cid,)).fetchone()
        if r2 and r2[0] and code not in (0, -15, -9):
            hist = [t for t in _clone_restarts.get(cid, []) if time.time() - t < 600]
            if len(hist) < 3:
                hist.append(time.time()); _clone_restarts[cid] = hist
                time.sleep(5)
                start_clone(cid)
            else:
                try: bot.send_message(r2[1], f"⚠️ Aapka clone bot (ID {cid}) baar-baar crash ho raha hai. Owner se contact karein.")
                except Exception: pass
    threading.Thread(target=_mon, daemon=True, name=f"clone-mon-{cid}").start()
    return True, "started"

def stop_clone(cid):
    with db_lock:
        conn.execute("UPDATE clones SET want_running=0 WHERE id=?", (cid,)); conn.commit()
    with clone_lock:
        p = clone_procs.get(cid)
    if p and p.poll() is None:
        _terminate_proc(p)
    with db_lock:
        conn.execute("UPDATE clones SET status='Stopped', pid=NULL WHERE id=?", (cid,)); conn.commit()

def clones_autostart():
    try:
        with db_lock:
            ids = [r[0] for r in conn.execute("SELECT id FROM clones WHERE want_running=1").fetchall()]
        for cid in ids:
            start_clone(cid)
            time.sleep(2)
    except Exception:
        logger.exception("clones autostart failed")

def clones_screen(chat_id, message_id=None, admin=False, uid=None):
    with db_lock:
        rows = conn.execute("SELECT id,owner_id,bot_username,status FROM clones " + ("" if admin else "WHERE owner_id=? ") + "ORDER BY id DESC LIMIT 30",
                            () if admin else (uid,)).fetchall()
    kb = InlineKeyboardMarkup(row_width=1)
    if not rows:
        body = "Abhi koi clone nahi hai."
    else:
        body = "Clone select karo 👇"
        for r in rows:
            icon = "🟢" if r["status"] == "Running" else "🔴"
            kb.add(InlineKeyboardButton(f"{icon} @{r['bot_username'] or 'bot'} (#{r['id']}" + (f" • user {r['owner_id']}" if admin else "") + ")",
                                        callback_data=f"x_cl:view:{r['id']}"))
    if admin:
        kb.add(InlineKeyboardButton("➕ Create Clone (Free)", callback_data="x_cl:setup"), InlineKeyboardButton("🔙 Back", callback_data="admin_back"))
    else:
        kb.add(InlineKeyboardButton("🔙 Back", callback_data="back_to_main"))
    _edit_or_send(chat_id, message_id, "🧬 <b>" + ("ALL CLONES" if admin else "MY CLONES") + "</b>\n\n" + body, kb)

# ── User panel additions ─────────────────────────────────────────────
@bot.message_handler(func=lambda m: m.text == "👤 My Profile")
def profile_handler(message):
    uid = message.from_user.id
    if not force_join_gate(message.chat.id, uid):
        return
    prem = is_premium(uid) and uid not in admin_ids
    exp = premium_until(uid)
    files = list_user_files(uid)
    running = sum(1 for f in files if f[5] == "Running")
    lim = effective_user_max_files(uid)
    with db_lock:
        tok = conn.execute("SELECT COUNT(*) FROM files WHERE user_id=? AND bot_token IS NOT NULL", (uid,)).fetchone()[0]
        ncl = conn.execute("SELECT COUNT(*) FROM clones WHERE owner_id=?", (uid,)).fetchone()[0]
    auto = (premium_auto_approve() if prem else free_auto_approve()) or uid in admin_ids
    bot.send_message(message.chat.id,
        "👤 <b>MY PROFILE</b>\n\n"
        f"🆔 ID: <code>{uid}</code>\n"
        f"🏆 Rank: {'⭐ Premium User' if prem else '🆓 Free User'}\n"
        f"⏳ Premium till: <b>{_esc((exp or 'N/A')[:16])}</b>\n"
        f"📂 Projects: <b>{len(files)} / {lim if lim != float('inf') else 'Unlimited'}</b>\n"
        f"🟢 Running: <b>{running}</b>\n"
        f"🔑 Tokens linked: <b>{tok}</b>\n"
        f"🧬 Clones: <b>{ncl}</b>\n"
        f"⚡ Upload approval: <b>{'✅ Auto-approve (security scan ke baad turant run)' if auto else '🔎 Admin approval lagega'}</b>\n"
        f"🛡 Security scan: <b>{_onoff(security_scan_enabled())}</b>")

def _change_token_receive(message, fid):
    uid = message.from_user.id
    t = (message.text or "").strip()
    if t.startswith("/"):
        bot.send_message(message.chat.id, "❌ Cancelled.", reply_markup=main_menu_kb()); return
    try: bot.delete_message(message.chat.id, message.message_id)
    except Exception: pass
    rec = get_file_record(fid)
    if not rec or rec["user_id"] != uid:
        bot.send_message(message.chat.id, "❌ File not found."); return
    err, uname = _token_error_text(t, exclude_file=fid)
    if err:
        p = bot.send_message(message.chat.id, err + "\n\nDobara token bhejo ya /cancel.")
        bot.register_next_step_handler(p, _change_token_receive, fid); return
    with db_lock:
        conn.execute("UPDATE files SET bot_token=? WHERE id=?", (t, fid)); conn.commit()
    was = is_file_running(fid)
    if was:
        stop_file_process(fid)
        threading.Thread(target=start_file_process, args=(fid, message.chat.id), kwargs={"notify": True}, daemon=True).start()
    bot.send_message(message.chat.id, "✅ <b>Token update ho gaya</b>" + (f" — @{_esc(uname)}" if uname else "") +
                     ("\n🔄 Bot restart ho raha hai..." if was else "\n▶️ Ab Start dabao."))

@bot.callback_query_handler(func=lambda c: bool(c.data) and c.data.startswith("x_u:"))
def ext_user_callback(call):
    uid, chat_id = call.from_user.id, call.message.chat.id
    parts = call.data.split(":")
    act, fid = parts[1], int(parts[2])
    rec = get_file_record(fid)
    if not rec or (rec["user_id"] != uid and uid not in admin_ids):
        bot.answer_callback_query(call.id, "❌ Not yours.", show_alert=True); return
    if act == "tok":
        bot.answer_callback_query(call.id)
        p = bot.send_message(chat_id, "🔑 <b>Naya Bot Token</b> bhejo (@BotFather se).\n🔐 Message turant delete ho jayega.\n/cancel to abort")
        bot.register_next_step_handler(p, _change_token_receive, fid)
    elif act == "scan":
        bot.answer_callback_query(call.id)
        try:
            rep = json.loads(rec["scan_report"]) if rec["scan_report"] else None
        except Exception:
            rep = None
        bot.send_message(chat_id, fmt_scan_report(rep, admin=(uid in admin_ids)) if rep else "🛡 Is file ka scan report available nahi hai.")
    elif act == "stats":
        try:
            pid = rec["pid"]
            if not pid or not is_file_running(fid):
                bot.answer_callback_query(call.id, "Bot running nahi hai.", show_alert=True); return
            p = psutil.Process(pid)
            mem = p.memory_info().rss / 1048576
            up = int(time.time() - p.create_time())
            bot.answer_callback_query(call.id)
            bot.send_message(chat_id, "📈 <b>LIVE STATS</b>\n\n"
                f"📄 {_esc(rec['orig_name'])}\n🆔 PID: <code>{pid}</code>\n"
                f"⚡ CPU: <b>{p.cpu_percent(interval=0.3):.1f}%</b>\n💾 RAM: <b>{mem:.1f} MB</b>\n"
                f"🧵 Threads: <b>{p.num_threads()}</b>\n⏱ Uptime: <b>{up // 3600}h {(up % 3600) // 60}m</b>")
        except Exception as e:
            bot.answer_callback_query(call.id, "Stats nahi mil paye.", show_alert=True)


# ── 🎁 Referral & Coins ──────────────────────────────────────────────
def ref_enabled():
    return _flag("referral_enabled", "1")

def _int_setting(key, default):
    try:
        return max(0, int(float(get_setting(key, default))))
    except Exception:
        return int(default)

def ref_reward():
    return _int_setting("referral_reward", "5")

def clone_coin_price():
    return _int_setting("clone_coin_price", "50")

def coins_of(uid):
    with db_lock:
        r = conn.execute("SELECT COALESCE(coins,0) FROM users WHERE user_id=?", (uid,)).fetchone()
    return int(r[0]) if r else 0

def _ledger(uid, delta, reason):
    conn.execute("INSERT INTO coin_ledger(user_id,delta,reason,created_at) VALUES(?,?,?,?)",
                 (uid, delta, reason, datetime.utcnow().isoformat()))

def add_coins(uid, delta, reason):
    with db_lock:
        conn.execute("UPDATE users SET coins=MAX(0,COALESCE(coins,0)+?) WHERE user_id=?", (int(delta), uid))
        _ledger(uid, int(delta), reason)
        conn.commit()

def spend_coins(uid, amount, reason):
    """Atomic: deducts only if the balance is enough."""
    with db_lock:
        cur = conn.execute("UPDATE users SET coins=COALESCE(coins,0)-? WHERE user_id=? AND COALESCE(coins,0)>=?", (amount, uid, amount))
        if cur.rowcount != 1:
            conn.rollback(); return False
        _ledger(uid, -int(amount), reason)
        conn.commit()
    return True

_bot_uname = [None]
def _bot_username():
    if not _bot_uname[0]:
        try:
            _bot_uname[0] = bot.get_me().username
        except Exception:
            return ""
    return _bot_uname[0]

def ref_capture(message):
    """Call BEFORE the user row is created: remembers who referred a brand-new user."""
    try:
        parts = (message.text or "").split()
        if len(parts) < 2 or not parts[1].startswith("ref_") or not ref_enabled():
            return
        uid = message.from_user.id
        rid = int(parts[1][4:])
        if rid == uid:
            return
        with db_lock:
            if conn.execute("SELECT 1 FROM users WHERE user_id=?", (uid,)).fetchone():
                return  # existing user: self-referral / re-join farming blocked
            if not conn.execute("SELECT 1 FROM users WHERE user_id=?", (rid,)).fetchone():
                return
            conn.execute("INSERT OR IGNORE INTO referrals(referred_id,referrer_id,created_at,rewarded) VALUES(?,?,?,0)",
                         (uid, rid, datetime.utcnow().isoformat()))
            conn.commit()
    except Exception:
        logger.exception("ref_capture failed")

def ref_reward_user(uid):
    """Call AFTER the user passed force-join: pays the referrer once."""
    try:
        if not ref_enabled():
            return
        with db_lock:
            r = conn.execute("SELECT referrer_id FROM referrals WHERE referred_id=? AND rewarded=0", (uid,)).fetchone()
            if not r:
                return
            cur = conn.execute("UPDATE referrals SET rewarded=1 WHERE referred_id=? AND rewarded=0", (uid,))
            conn.commit()
            if cur.rowcount != 1:
                return
        amt = ref_reward()
        fwd_event("referral", f"🎁 <b>NEW REFERRAL</b>\n\n👥 Referrer: <code>{r[0]}</code> {_esc(_uname_txt(_db_username(r[0])))}\n🆕 Joined: <code>{uid}</code> {_esc(_uname_txt(_db_username(uid)))}\n🤖 Bot: @{_esc(_bot_username())}")
        if amt > 0:
            add_coins(r[0], amt, f"referral:{uid}")
            try:
                bot.send_message(r[0], f"🎉 <b>New referral!</b>\n\n🪙 +<b>{amt}</b> coins mile.\n💰 Balance: <b>{coins_of(r[0])}</b>")
            except Exception:
                pass
    except Exception:
        logger.exception("ref_reward_user failed")

@bot.callback_query_handler(func=lambda c: bool(c.data) and c.data.startswith("x_rf:"))
def ext_referral_callback(call):
    bot.answer_callback_query(call.id)
    with db_lock:
        rows = conn.execute("SELECT referrer_id, COUNT(*) c FROM referrals WHERE rewarded=1 GROUP BY referrer_id ORDER BY c DESC LIMIT 10").fetchall()
    body = "\n".join(f"{i}. <code>…{str(r[0])[-4:]}</code> — <b>{r[1]}</b> referrals" for i, r in enumerate(rows, 1)) or "Abhi koi referral nahi."
    bot.send_message(call.message.chat.id, "🏆 <b>TOP REFERRERS</b>\n\n" + body)

def _ref_set_receive(message, key, label):
    if message.from_user.id not in admin_ids:
        return
    t = (message.text or "").strip()
    if t.lower() == "/cancel":
        bot.send_message(message.chat.id, "❌ Cancelled.", reply_markup=admin_panel_kb()); return
    if not re.fullmatch(r"\d{1,6}", t) or int(t) > 100000:
        p = bot.send_message(message.chat.id, "❌ 0 se 100000 ke beech number bhejo ya /cancel.")
        bot.register_next_step_handler(p, _ref_set_receive, key, label); return
    set_setting(key, t); log_admin(key, t)
    bot.send_message(message.chat.id, f"✅ {label}: <b>{t}</b>", reply_markup=admin_panel_kb())

def _ref_adjust_receive(message):
    if message.from_user.id not in admin_ids:
        return
    t = (message.text or "").strip()
    if t.lower() == "/cancel":
        bot.send_message(message.chat.id, "❌ Cancelled.", reply_markup=admin_panel_kb()); return
    m = re.fullmatch(r"(\d{5,15})\s+(-?\d{1,6})", t)
    if not m:
        p = bot.send_message(message.chat.id, "❌ Format: <code>user_id amount</code> ya /cancel.")
        bot.register_next_step_handler(p, _ref_adjust_receive); return
    uid, amt = int(m.group(1)), int(m.group(2))
    with db_lock:
        exists = conn.execute("SELECT 1 FROM users WHERE user_id=?", (uid,)).fetchone()
    if not exists:
        bot.send_message(message.chat.id, "❌ Ye user bot me nahi hai.", reply_markup=admin_panel_kb()); return
    add_coins(uid, amt, f"admin:{message.from_user.id}"); log_admin("coins", f"{uid} {amt:+d}")
    bot.send_message(message.chat.id, f"✅ User <code>{uid}</code> ke coins: <b>{coins_of(uid)}</b>", reply_markup=admin_panel_kb())

_cbc_mode = {}

def _clone_bc_receive(message):
    if message.from_user.id not in admin_ids:
        return
    t = (message.text or "").strip()
    if not t or t.lower() == "/cancel":
        bot.send_message(message.chat.id, "❌ Cancelled.", reply_markup=admin_panel_kb()); return
    mode = _cbc_mode.get(message.from_user.id, "both")
    threading.Thread(target=clone_network_broadcast, args=(message.chat.id, t, mode), daemon=True).start()

# ═════════════════════ END OF EXTENSIONS v2 ═════════════════════

# ╔══════════════════════════════════════════════════════════════════╗
# ║  🌟 EXTENSIONS v3 — FREE Clone (Refer) • Log Groups Forwarding  ║
# ║  👑 Super Admin Tools • Colorful Premium • Safer Admin Login    ║
# ╚══════════════════════════════════════════════════════════════════╝
import hmac as _hmac
import urllib.parse as _urlparse

def _v3_init_db():
    with db_lock:
        cur = conn.cursor()
        for stmt in ("ALTER TABLE clones ADD COLUMN admin_username TEXT DEFAULT NULL",
                     "ALTER TABLE clones ADD COLUMN credit TEXT DEFAULT NULL"):
            try:
                cur.execute(stmt)
            except sqlite3.OperationalError:
                pass
        cur.execute("""CREATE TABLE IF NOT EXISTS fwd_groups (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chat_ref TEXT UNIQUE NOT NULL, title TEXT,
            active INTEGER DEFAULT 1, added_at TEXT)""")
        for k, v in (("clone_enabled", "1"), ("clone_refs_needed", "2"), ("clone_max_per_user", "3"),
                     ("fwd_master", "1"), ("fwd_new_user", "1"), ("fwd_clone", "1"),
                     ("fwd_premium", "1"), ("fwd_upload", "1"), ("fwd_approval", "1"),
                     ("fwd_referral", "1"), ("fwd_block", "1"), ("fwd_daily", "1"),
                     ("welcome_banner", ""), ("lock_signups", "0"),
                     ("daily_report", "0"), ("daily_report_hour", "18"),
                     ("auto_backup_hours", "0"), ("premium_reminder", "1")):
            cur.execute("INSERT OR IGNORE INTO bot_settings (key,value) VALUES (?,?)", (k, v))
        conn.commit()

_v3_init_db()

# ── Small UI helpers ─────────────────────────────────────────────────
def _bar(done, total, width=10, full="🟩", empty="⬜"):
    total = max(1, int(total)); width = max(1, int(width))
    n = int(round(min(int(done), total) / total * width))
    return full * n + empty * (width - n)

def _uname_txt(u):
    return ("@" + str(u).lstrip("@")) if u else "—"

def _db_username(uid):
    try:
        with db_lock:
            r = conn.execute("SELECT username FROM users WHERE user_id=?", (int(uid),)).fetchone()
        return r[0] if r and r[0] else ""
    except Exception:
        return ""

def _welcome_banner():
    t = str(get_setting("welcome_banner", "") or "").strip()
    return ("📣 <b>" + _esc(t) + "</b>\n\n") if t else ""

# ═══════════════════ 📡 LOG GROUPS — TEXT-ONLY FORWARDING ═══════════════════
FWD_EVENTS = (
    ("new_user", "🆕 New User Join"),
    ("clone", "🧬 Clone Created / Deleted"),
    ("premium", "💎 Premium Activated"),
    ("upload", "📤 File Upload (text only)"),
    ("approval", "🐍 Approve / Reject"),
    ("referral", "🎁 Referral Success"),
    ("block", "🚫 Block / Unblock"),
    ("daily", "📅 Daily Report"),
)

def _fwd_scrub(text):
    """Safety net: a bot token can never leave through a group message."""
    return re.sub(r"\d{6,12}:[A-Za-z0-9_-]{30,50}", "[hidden]", str(text))

def fwd_group_rows(active_only=True):
    with db_lock:
        q = "SELECT id,chat_ref,title,active FROM fwd_groups" + (" WHERE active=1" if active_only else "") + " ORDER BY id"
        return conn.execute(q).fetchall()

def _chat_target(ref):
    ref = str(ref).strip()
    return int(ref) if re.fullmatch(r"-?\d+", ref) else ref

def fwd_event(kind, text):
    """Send a MESSAGE (never a file, token or password) to every active Log Group."""
    try:
        if not (_flag("fwd_master", "1") and _flag("fwd_" + kind, "1")):
            return
        rows = fwd_group_rows(True)
        if not rows:
            return
        body = _fwd_scrub(text)
        targets = [_chat_target(r["chat_ref"]) for r in rows]

        def _send():
            for t in targets:
                try:
                    bot.send_message(t, body)
                except Exception as e:
                    logger.warning("Group forward to %s failed: %s", t, e)
                time.sleep(0.1)
        threading.Thread(target=_send, daemon=True, name="fwd-" + kind).start()
    except Exception:
        logger.exception("fwd_event failed")

def _fwd_add_group(chat_ref, title):
    with db_lock:
        conn.execute("INSERT OR REPLACE INTO fwd_groups(chat_ref,title,active,added_at) VALUES(?,?,1,?)",
                     (str(chat_ref), title or str(chat_ref), datetime.utcnow().isoformat()))
        conn.commit()

@bot.message_handler(commands=["linkgroup", "unlinkgroup"], chat_types=["group", "supergroup"])
def group_link_command(message):
    """Admin sends /linkgroup inside a group -> that group receives the forwarded events."""
    if message.from_user.id not in admin_ids:
        return
    cmd = (message.text or "").split()[0].split("@")[0].lower()
    if cmd == "/linkgroup":
        _fwd_add_group(message.chat.id, message.chat.title)
        bot.reply_to(message, "✅ <b>Group linked!</b>\n\nAb new user, clone, premium jaise updates yahan message ke roop me aayenge (file kabhi nahi).")
    else:
        with db_lock:
            conn.execute("DELETE FROM fwd_groups WHERE chat_ref=?", (str(message.chat.id),)); conn.commit()
        bot.reply_to(message, "🗑 Group unlinked.")

def fwd_menu(chat_id, message_id=None):
    rows = fwd_group_rows(False)
    body = "\n".join(f"{'🟢' if r['active'] else '🔴'} <b>{_esc(r['title'] or r['chat_ref'])}</b> — <code>{_esc(r['chat_ref'])}</code>"
                     for r in rows) or "Abhi koi group add nahi hai."
    text = ("📡 <b>LOG GROUPS — AUTO FORWARDING</b>\n\n"
            f"Master: <b>{_onoff(_flag('fwd_master', '1'))}</b>\n\n{body}\n\n"
            "ℹ️ Sirf <b>message</b> jaate hain (new user, clone, premium...). Files / token / password kabhi nahi.\n"
            "💡 Group me bot ko add karke wahan <code>/linkgroup</code> bhejo, ya neeche <b>Add Group</b> dabao.")
    kb = InlineKeyboardMarkup(row_width=3)
    for r in rows:
        nm = (r["title"] or str(r["chat_ref"]))[:16]
        kb.add(InlineKeyboardButton(("🔔 " if r["active"] else "🔕 ") + nm, callback_data=f"x3:fg_t:{r['id']}"),
               InlineKeyboardButton("🧪 Test", callback_data=f"x3:fg_test:{r['id']}"),
               InlineKeyboardButton("🗑", callback_data=f"x3:fg_d:{r['id']}"))
    kb.row(InlineKeyboardButton("➕ Add Group", callback_data="x3:fg_add"),
           InlineKeyboardButton("🔔 Event Switches", callback_data="x3:ev"))
    kb.row(InlineKeyboardButton("🔁 Master: " + _onoff(_flag("fwd_master", "1")), callback_data="x3:fg_master"))
    kb.row(InlineKeyboardButton("🔙 Super Tools", callback_data="x3:menu"))
    _edit_or_send(chat_id, message_id, text, kb)

def fwd_events_menu(chat_id, message_id=None):
    kb = InlineKeyboardMarkup(row_width=1)
    for k, label in FWD_EVENTS:
        kb.add(InlineKeyboardButton(f"{label}: {_onoff(_flag('fwd_' + k, '1'))}", callback_data=f"x3:ev_t:{k}"))
    kb.add(InlineKeyboardButton("🔙 Log Groups", callback_data="x3:fg"))
    _edit_or_send(chat_id, message_id, "🔔 <b>EVENT SWITCHES</b>\n\nKaun si update group me jaaye — chuno:", kb)

def _fwd_add_receive(message):
    if message.from_user.id not in admin_ids:
        return
    raw = (message.text or "").strip()
    if raw.lower() == "/cancel":
        bot.send_message(message.chat.id, "❌ Cancelled.", reply_markup=admin_panel_kb()); return
    ref = _parse_chat_ref(raw)
    if ref is None:
        p = bot.send_message(message.chat.id, "❌ Format galat. <code>-100123...</code> ID ya <code>@groupname</code> bhejo, ya /cancel.")
        bot.register_next_step_handler(p, _fwd_add_receive); return
    try:
        chat = bot.get_chat(ref)
        bot.send_message(chat.id, "✅ <b>Log Group connected!</b>\nAb yahan bot ke updates aayenge.")
    except Exception as e:
        p = bot.send_message(message.chat.id, f"❌ Group me message nahi ja paya: {_esc(e)}\n\nBot ko group me add + admin karo, phir ID bhejo ya /cancel.")
        bot.register_next_step_handler(p, _fwd_add_receive); return
    _fwd_add_group(chat.id, chat.title or str(chat.id))
    log_admin("fwd_add_group", chat.id)
    bot.send_message(message.chat.id, f"✅ Group add ho gaya: <b>{_esc(chat.title or chat.id)}</b>", reply_markup=admin_panel_kb())

# ── Event text builders (all text-only) ──────────────────────────────
def _v3_fwd_premium(uid, days, until):
    fwd_event("premium",
        "💎👑 <b>PREMIUM ACTIVATED</b> 👑💎\n\n"
        f"🆔 User: <code>{uid}</code>\n🔗 Username: {_esc(_uname_txt(_db_username(uid)))}\n"
        f"⏳ Days: <b>{days}</b>\n📅 Valid till: <code>{str(until)[:16]} UTC</code>\n"
        f"🤖 Bot: @{_esc(_bot_username())}")

def _v3_fwd_upload(user, project, orig_name, ftype):
    rank = "⭐ Premium" if is_premium(user.id) else "🆓 Free"
    fwd_event("upload",
        "📤 <b>NEW FILE UPLOADED</b>\n\n"
        f"👤 {_esc(user.first_name or 'User')} — {_esc(_uname_txt(user.username))}\n🆔 <code>{user.id}</code>  {rank}\n"
        f"📦 Project: <b>{_esc(project)}</b>\n📄 File: <code>{_esc(orig_name)}</code>\n🧩 Type: {_esc(ftype)}\n"
        f"🤖 Bot: @{_esc(_bot_username())}")

def _v3_fwd_clone(cid, action="created"):
    with db_lock:
        r = conn.execute("SELECT * FROM clones WHERE id=?", (cid,)).fetchone()
    if not r:
        return
    oid = str(r["order_id"] or "")
    via = "👑 Admin" if oid.startswith("ADMIN") else ("🎁 Referral (FREE)" if oid.startswith("REF-") else "—")
    cr = _db_username(r["owner_id"])
    head = "🧬✨ <b>NEW CLONE CREATED</b> ✨🧬" if action == "created" else "🗑 <b>CLONE DELETED</b>"
    fwd_event("clone",
        head + "\n\n"
        f"👤 Creator: <code>{r['owner_id']}</code> — {_esc(_uname_txt(cr))}\n"
        f"🤖 Clone Bot: <b>@{_esc(r['bot_username'] or '—')}</b>\n"
        f"👑 Admin ID: <code>{r['admin_id']}</code> — {_esc(_uname_txt(r['admin_username']))}\n"
        f"📢 Channel: {_esc(r['channel_link'])}\n🏷 Credit: {_esc(r['credit'] or '—')}\n"
        f"🎯 Via: {via}\n🆔 Clone #{cid}\n🕐 {datetime.utcnow().strftime('%d-%m-%Y %H:%M')} UTC")

# ═══════════════════ 🧬 FREE CLONE (REFER-BASED) ═══════════════════
def clone_refs_needed():
    return max(1, _int_setting("clone_refs_needed", "2"))

def clone_max_per_user():
    return max(1, _int_setting("clone_max_per_user", "3"))

def referral_clone_status(uid):
    need = clone_refs_needed()
    with db_lock:
        refs = conn.execute("SELECT COUNT(*) FROM referrals WHERE referrer_id=? AND rewarded=1", (uid,)).fetchone()[0]
        used = conn.execute("SELECT COUNT(*) FROM clones WHERE owner_id=? AND order_id LIKE 'REF-%'", (uid,)).fetchone()[0]
        total = conn.execute("SELECT COUNT(*) FROM clones WHERE owner_id=?", (uid,)).fetchone()[0]
    return {"refs": refs, "need": need, "used": used, "total": total,
            "slots": max(0, refs // need - used), "into": refs % need}

def clone_can_create(uid):
    if uid in admin_ids:
        return True, ""
    if not _flag("clone_enabled", "1"):
        return False, "🚫 Clone Bot abhi Admin ne band rakha hai."
    st = referral_clone_status(uid)
    if st["total"] >= clone_max_per_user():
        return False, f"⚠️ Ek user max <b>{clone_max_per_user()}</b> clones bana sakta hai."
    if st["slots"] < 1:
        if not ref_enabled():
            return False, "🎁 Referral system abhi band hai. Owner se contact karein."
        left = st["need"] - st["into"]
        return False, (f"🔒 Free clone ke liye <b>{st['need']}</b> successful refer chahiye.\n"
                       f"Abhi aapke <b>{st['refs']}</b> hain — <b>{left}</b> aur refer karo! 👥")
    return True, ""

def clone_menu(chat_id, user):
    uid = int(user.id)
    ok, why = clone_can_create(uid)
    st = referral_clone_status(uid)
    kb = InlineKeyboardMarkup(row_width=1)
    if ok:
        kb.add(InlineKeyboardButton("🚀 Start FREE Clone Setup", callback_data="x_cl:setup"))
    else:
        kb.add(InlineKeyboardButton("🔗 Get My Referral Link", callback_data="x_cl:reflink"))
    kb.add(InlineKeyboardButton("🧬 My Clones", callback_data="x_cl:mine"),
           InlineKeyboardButton("⬅️ Back", callback_data="back_to_main"))
    if uid in admin_ids:
        prog = "👑 <b>Admin:</b> unlimited FREE clones 🎉"
    else:
        prog = (f"📊 <b>Your Progress</b>\n{_bar(st['into'], st['need'], min(st['need'], 10))}  <b>{st['into']}/{st['need']}</b>\n"
                f"👥 Total refers: <b>{st['refs']}</b>   🎁 Free slots: <b>{st['slots']}</b>"
                + (f"\n\n{why}" if why else ""))
    bot.send_message(chat_id,
        "🧬✨ <b>FREE CLONE BOT</b> ✨🧬\n\n"
        "🎉 Apna khud ka hosting bot — bilkul <b>FREE</b>!\n\n"
        f"🟢 Sirf <b>{st['need']} successful refer</b> karo\n"
        "🔵 Token → Admin ID → Username → Password → Channel → Credit do\n"
        "🟣 Bot apne aap ban ke <b>RUN</b> 🚀\n\n" + prog,
        reply_markup=kb)

def _clone_flow_cancelled(message):
    t = (message.text or "").strip()
    if t.startswith("/") and t.lower() not in ("/skip", "/me", "/random"):
        pending_clone_cfg.pop(message.from_user.id, None)
        bot.send_message(message.chat.id, "❌ Clone setup cancelled.", reply_markup=main_menu_kb())
        return True
    return False

_UNAME_RX = re.compile(r"@?([A-Za-z][A-Za-z0-9_]{3,31})")

def clone_setup_start(chat_id, user):
    if not force_join_gate(chat_id, user.id):
        return
    ok, why = clone_can_create(user.id)
    if not ok:
        bot.send_message(chat_id, why, reply_markup=main_menu_kb()); return
    pending_clone_cfg[user.id] = {"ts": time.time()}
    p = bot.send_message(chat_id,
        "🧬 <b>CLONE SETUP — Step 1/6</b>\n\n🔑 Apne naye bot ka <b>Bot Token</b> bhejo (@BotFather se).\n"
        "🔐 Token bhejte hi message delete ho jayega.\n\n/cancel to abort")
    bot.register_next_step_handler(p, _clone_step_token)

def _clone_step_token(message):
    uid = message.from_user.id
    if _clone_flow_cancelled(message):
        return
    tok = (message.text or "").strip()
    try: bot.delete_message(message.chat.id, message.message_id)
    except Exception: pass
    err, uname = _token_error_text(tok)
    if err:
        p = bot.send_message(message.chat.id, err + "\n\nDobara token bhejo ya /cancel.")
        bot.register_next_step_handler(p, _clone_step_token); return
    pending_clone_cfg.setdefault(uid, {}).update(token=tok, bot_username=uname, ts=time.time())
    p = bot.send_message(message.chat.id,
        "✅ Token accept hua" + (f" — <b>@{_esc(uname)}</b>" if uname else "") + "\n\n"
        "🧬 <b>Step 2/6</b>\n\n👑 <b>Admin ID</b> bhejo (clone ke owner ka numeric Telegram ID).\n"
        "Khud ke liye <code>/me</code> bhejo.\n\n/cancel to abort")
    bot.register_next_step_handler(p, _clone_step_admin)

def _clone_step_admin(message):
    uid = message.from_user.id
    if _clone_flow_cancelled(message):
        return
    t = (message.text or "").strip()
    aid = uid if t.lower() == "/me" else (int(t) if re.fullmatch(r"\d{5,15}", t) else None)
    if not aid:
        p = bot.send_message(message.chat.id, "❌ Sahi numeric Admin ID bhejo (ya <code>/me</code>).")
        bot.register_next_step_handler(p, _clone_step_admin); return
    pending_clone_cfg.setdefault(uid, {})["admin_id"] = aid
    p = bot.send_message(message.chat.id,
        "🧬 <b>Step 3/6</b>\n\n👤 Admin ka <b>Telegram username</b> bhejo (<code>@username</code>).\n"
        "Ye 'Contact Owner' button me use hoga.\nApna username lene ke liye /skip\n\n/cancel to abort")
    bot.register_next_step_handler(p, _clone_step_username)

def _clone_step_username(message):
    uid = message.from_user.id
    if _clone_flow_cancelled(message):
        return
    t = (message.text or "").strip()
    if t.lower() == "/skip":
        uname = message.from_user.username or ""
    else:
        m = _UNAME_RX.fullmatch(t)
        if not m:
            p = bot.send_message(message.chat.id, "❌ Username galat. <code>@username</code> bhejo (5–32 chars) ya /skip.")
            bot.register_next_step_handler(p, _clone_step_username); return
        uname = m.group(1)
    pending_clone_cfg.setdefault(uid, {})["admin_username"] = uname
    p = bot.send_message(message.chat.id,
        "🧬 <b>Step 4/6</b>\n\n🔐 Apne bot ke <b>Admin Panel ka Password</b> set karo.\n"
        "• 6–32 characters, space nahi, <code>/</code> se start nahi\n"
        "• Auto password ke liye <code>/random</code>\n"
        "🔒 Message turant delete ho jayega.\n\n/cancel to abort")
    bot.register_next_step_handler(p, _clone_step_password)

def _clone_step_password(message):
    uid = message.from_user.id
    if _clone_flow_cancelled(message):
        return
    t = (message.text or "").strip()
    try: bot.delete_message(message.chat.id, message.message_id)
    except Exception: pass
    if t.lower() == "/random":
        pw = secrets.token_urlsafe(9)
    else:
        if not re.fullmatch(r"\S{6,32}", t):
            p = bot.send_message(message.chat.id, "❌ Password 6–32 characters ka ho, space nahi. Dobara bhejo ya /random.")
            bot.register_next_step_handler(p, _clone_step_password); return
        pw = t
    pending_clone_cfg.setdefault(uid, {})["admin_password"] = pw
    p = bot.send_message(message.chat.id,
        "✅ Password set ho gaya 🔐\n\n🧬 <b>Step 5/6</b>\n\n📢 Apna <b>Channel</b> bhejo (<code>@channel</code> ya <code>https://t.me/channel</code>).\n"
        "Default channel ke liye /skip\n\n/cancel to abort")
    bot.register_next_step_handler(p, _clone_step_channel)

def _clone_step_channel(message):
    uid = message.from_user.id
    if _clone_flow_cancelled(message):
        return
    t = (message.text or "").strip()
    cfg = pending_clone_cfg.setdefault(uid, {})
    if t.lower() == "/skip":
        cfg["channel_link"], cfg["channel_url"] = CHANNEL_LINK, CHANNEL_URL
    else:
        ref = _parse_chat_ref(t)
        if not isinstance(ref, str):
            p = bot.send_message(message.chat.id, "❌ Channel format galat. <code>@channel</code> ya <code>https://t.me/channel</code> bhejo, ya /skip.")
            bot.register_next_step_handler(p, _clone_step_channel); return
        cfg["channel_link"], cfg["channel_url"] = ref, "https://t.me/" + ref[1:]
    p = bot.send_message(message.chat.id,
        "🧬 <b>Step 6/6</b>\n\n🏷 <b>Credit kisko dena hai?</b>\n"
        "Bot ke welcome / updates screen par <i>All Credit by …</i> dikhega.\n"
        "<code>@username</code> ya <code>@channel</code> bhejo. Admin username lene ke liye /skip\n\n/cancel to abort")
    bot.register_next_step_handler(p, _clone_step_credit)

def _clone_step_credit(message):
    uid = message.from_user.id
    if _clone_flow_cancelled(message):
        return
    t = (message.text or "").strip()
    cfg = pending_clone_cfg.setdefault(uid, {})
    if t.lower() == "/skip":
        credit = ("@" + cfg["admin_username"]) if cfg.get("admin_username") else CREDIT_HANDLE
    else:
        m = _UNAME_RX.fullmatch(t)
        if not m:
            p = bot.send_message(message.chat.id, "❌ Credit handle galat. <code>@username</code> bhejo ya /skip.")
            bot.register_next_step_handler(p, _clone_step_credit); return
        credit = "@" + m.group(1)
    cfg["credit"] = credit
    _clone_send_summary(message.chat.id, uid)

def _clone_send_summary(chat_id, uid):
    cfg = pending_clone_cfg.get(uid) or {}
    kb = InlineKeyboardMarkup(row_width=1)
    kb.add(InlineKeyboardButton("✅ Create FREE Clone", callback_data="x_cl:create"),
           InlineKeyboardButton("❌ Cancel", callback_data="x_cl:cancel"))
    bot.send_message(chat_id,
        "🧬 <b>CLONE SUMMARY</b>\n\n"
        f"🤖 Bot: <b>@{_esc(cfg.get('bot_username') or '—')}</b>\n"
        f"🔑 Token: <code>{_esc(mask_token(cfg['token']))}</code>\n"
        f"👑 Admin ID: <code>{cfg['admin_id']}</code>\n"
        f"👤 Admin Username: <b>{_esc(_uname_txt(cfg.get('admin_username')))}</b>\n"
        "🔐 Admin Password: <b>✅ set</b>\n"
        f"📢 Channel: <b>{_esc(cfg['channel_link'])}</b>\n"
        f"🏷 Credit: <b>{_esc(cfg.get('credit'))}</b>\n\n"
        "✨ Create dabate hi aapka bot <b>apne aap ban ke run</b> ho jayega — koi file nahi bhejni, <b>FREE</b>!",
        reply_markup=kb)

def build_clone_source(cfg):
    with open(os.path.abspath(__file__), "r", encoding="utf-8") as f:
        src = f.read()
    uname = str(cfg.get("admin_username") or "")
    credit = str(cfg.get("credit") or CREDIT_HANDLE)
    _host_u = _host_username()
    if _host_u:
        credit = "@" + _host_u          # clone screens always show the host bot's username
    if uname and not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{3,31}", uname):
        raise RuntimeError("Invalid admin username")
    if not re.fullmatch(r"@[A-Za-z][A-Za-z0-9_]{3,31}", credit):
        raise RuntimeError("Invalid credit handle")
    repls = {
        "BOT_TOKEN": f'BOT_TOKEN      = "{cfg["token"]}"',
        "ADMIN_ID": f'ADMIN_ID       = {int(cfg["admin_id"])}',
        "OWNER_ID": f'OWNER_ID       = {int(cfg["admin_id"])}',
        "admin_ids": f'admin_ids      = {{{int(cfg["admin_id"])}}}',
        "CHANNEL_LINK": f'CHANNEL_LINK   = "{cfg["channel_link"]}"',
        "CHANNEL_URL": f'CHANNEL_URL    = "{cfg["channel_url"]}"',
        "OWNER_USERNAME": f'OWNER_USERNAME = "{uname}"',
        "CREDIT_HANDLE": f'CREDIT_HANDLE  = "{credit}"',
        "IS_CLONE": 'IS_CLONE       = True',
        "HOST_BOT_USERNAME": f'HOST_BOT_USERNAME = "{_host_u}"',
    }
    for name, line in repls.items():
        rx = re.compile(r"^" + name + r"\s*=.*$", re.M)
        if len(rx.findall(src)) != 1:
            raise RuntimeError(f"Config line {name} not found exactly once")
        src = rx.sub(lambda m, l=line: l, src, count=1)
    if BOT_TOKEN in src and BOT_TOKEN != cfg["token"]:
        raise RuntimeError("Host token still present in clone source")
    return src

def deploy_clone(owner_uid, cfg, order_id=None):
    """Create the clone folder from this bot's source and run it. -> (ok, clone_id | error)"""
    err, _ = _token_error_text(cfg["token"])
    if err:
        return False, "Token ab valid/available nahi hai"
    pw = cfg.get("admin_password") or secrets.token_urlsafe(9)
    try:
        with db_lock:
            cur = conn.execute(
                "INSERT INTO clones(owner_id,order_id,bot_username,bot_token,admin_id,channel_link,channel_url,"
                "admin_password,created_at,admin_username,credit) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                (owner_uid, order_id, cfg.get("bot_username"), cfg["token"], int(cfg["admin_id"]),
                 cfg["channel_link"], cfg["channel_url"], pw, datetime.utcnow().isoformat(),
                 cfg.get("admin_username") or "", cfg.get("credit") or CREDIT_HANDLE))
            cid = cur.lastrowid
            conn.commit()
        folder = os.path.join(CLONES_DIR, f"clone_{cid}")
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, "HOSTING_BOT.py"), "w", encoding="utf-8") as f:
            f.write(build_clone_source(cfg))
        with db_lock:
            conn.execute("UPDATE clones SET folder=? WHERE id=?", (folder, cid)); conn.commit()
        ok, msg = start_clone(cid)
        threading.Thread(target=apply_clone_bio, args=(cfg["token"],), daemon=True).start()
        _v3_fwd_clone(cid, "created")
        return (True, cid) if ok else (False, msg)
    except Exception as e:
        logger.exception("deploy_clone failed")
        return False, str(e)

def delete_clone(cid):
    try:
        _v3_fwd_clone(cid, "deleted")
    except Exception:
        pass
    stop_clone(cid)
    with db_lock:
        row = conn.execute("SELECT folder FROM clones WHERE id=?", (cid,)).fetchone()
        conn.execute("DELETE FROM clones WHERE id=?", (cid,)); conn.commit()
    if row and row[0] and os.path.abspath(row[0]).startswith(os.path.abspath(CLONES_DIR) + os.sep):
        shutil.rmtree(row[0], ignore_errors=True)

def _clone_view(chat_id, message_id, cid, uid):
    with db_lock:
        r = conn.execute("SELECT * FROM clones WHERE id=?", (cid,)).fetchone()
    if not r or (r["owner_id"] != uid and uid not in admin_ids):
        bot.send_message(chat_id, "❌ Clone not found."); return
    run = r["status"] == "Running"
    kb = InlineKeyboardMarkup(row_width=2)
    kb.add(InlineKeyboardButton("⏹ Stop" if run else "▶️ Start", callback_data=f"x_cl:{'stop' if run else 'start'}:{cid}"),
           InlineKeyboardButton("🔁 Restart", callback_data=f"x_cl:restart:{cid}"))
    kb.add(InlineKeyboardButton("🔐 Change Password", callback_data=f"x_cl:pw:{cid}"))
    if r["bot_username"]:
        kb.add(InlineKeyboardButton("🤖 Open Bot", url=f"https://t.me/{r['bot_username']}"))
    kb.add(InlineKeyboardButton("🗑 Delete", callback_data=f"x_cl:del:{cid}"),
           InlineKeyboardButton("🔙 Back", callback_data="x_cl:mine"))
    _edit_or_send(chat_id, message_id,
        f"🧬 <b>Clone #{cid}</b>\n\n🤖 @{_esc(r['bot_username'] or '—')}\n📈 Status: {'🟢 Running' if run else '🔴 Stopped'}\n"
        f"👑 Admin ID: <code>{r['admin_id']}</code>\n👤 Admin: {_esc(_uname_txt(r['admin_username']))}\n"
        f"📢 Channel: {_esc(r['channel_link'])}\n🏷 Credit: {_esc(r['credit'] or '—')}\n"
        f"🕒 Created: {_esc((r['created_at'] or '')[:16])}", kb)

def _clone_pw_receive(message, cid):
    uid = message.from_user.id
    t = (message.text or "").strip()
    try: bot.delete_message(message.chat.id, message.message_id)
    except Exception: pass
    if t.lower() == "/cancel":
        bot.send_message(message.chat.id, "❌ Cancelled."); return
    with db_lock:
        r = conn.execute("SELECT owner_id FROM clones WHERE id=?", (cid,)).fetchone()
    if not r or (r[0] != uid and uid not in admin_ids):
        return
    if not re.fullmatch(r"\S{6,32}", t):
        p = bot.send_message(message.chat.id, "❌ Password 6–32 characters, space nahi. Dobara bhejo ya /cancel.")
        bot.register_next_step_handler(p, _clone_pw_receive, cid); return
    with db_lock:
        conn.execute("UPDATE clones SET admin_password=? WHERE id=?", (t, cid)); conn.commit()
    stop_clone(cid); ok, msg = start_clone(cid)
    bot.send_message(message.chat.id, "✅ Password change ho gaya. Clone restart: " + ("🟢" if ok else "⚠️ " + _esc(msg)))

@bot.callback_query_handler(func=lambda c: bool(c.data) and c.data.startswith("x_cl:"))
def ext_clone_callback(call):
    uid, chat_id, mid = call.from_user.id, call.message.chat.id, call.message.message_id
    parts = call.data.split(":")
    act = parts[1]
    arg = int(parts[2]) if len(parts) > 2 and parts[2].isdigit() else None
    try:
        if act == "setup":
            bot.answer_callback_query(call.id)
            clone_setup_start(chat_id, call.from_user); return
        if act == "cancel":
            pending_clone_cfg.pop(uid, None)
            bot.answer_callback_query(call.id, "Cancelled")
            try: bot.delete_message(chat_id, mid)
            except Exception: pass
            return
        if act == "reflink":
            bot.answer_callback_query(call.id)
            st = referral_clone_status(uid)
            link = f"https://t.me/{_bot_username()}?start=ref_{uid}"
            bot.send_message(chat_id,
                "🔗 <b>Aapka Referral Link</b>\n\n" f"<code>{_esc(link)}</code>\n\n"
                f"{_bar(st['into'], st['need'], min(st['need'], 10))}  <b>{st['into']}/{st['need']}</b>\n"
                f"👥 Refers: <b>{st['refs']}</b> • 🎁 Free slots: <b>{st['slots']}</b>\n\n"
                "📌 Dost naya user ho, bot start kare aur zaroori channel join kare — tabhi refer count hota hai.")
            return
        if act == "create":
            cfg = pending_clone_cfg.get(uid)
            need_keys = ("token", "admin_id", "admin_password", "channel_link", "credit")
            if not cfg or not all(k in cfg for k in need_keys) or time.time() - cfg.get("ts", 0) > 1800:
                bot.answer_callback_query(call.id, "Setup expire ho gaya, dobara start karo.", show_alert=True); return
            ok, why = clone_can_create(uid)
            if not ok:
                bot.answer_callback_query(call.id, re.sub(r"<[^>]+>", "", why), show_alert=True); return
            pending_clone_cfg.pop(uid, None)
            bot.answer_callback_query(call.id, "Creating clone...")
            def _go():
                order = "ADMIN-FREE" if uid in admin_ids else f"REF-{int(time.time())}"
                ok2, res = deploy_clone(uid, cfg, order)
                if ok2:
                    bot.send_message(chat_id,
                        "✅🎉 <b>Clone ban gaya!</b>\n\n"
                        f"🤖 <b>@{_esc(cfg.get('bot_username') or '—')}</b> ab <b>RUN</b> ho raha hai 🚀\n"
                        f"👑 Admin: <code>{cfg['admin_id']}</code> {_esc(_uname_txt(cfg.get('admin_username')))}\n"
                        f"📢 Channel: {_esc(cfg['channel_link'])}\n🏷 Credit: {_esc(cfg['credit'])}\n\n"
                        "🔐 Apne bot me <code>/admin</code> bhejo aur jo password set kiya wo daalo.\n"
                        "🧬 Manage: Clone Bot → My Clones", reply_markup=main_menu_kb())
                    _notify_admins(f"🧬 <b>Clone Created</b>\n\n👤 User: <code>{uid}</code> ({_esc(_uname_txt(_db_username(uid)))})\n"
                                   f"🤖 @{_esc(cfg.get('bot_username') or '—')}\n🆔 Clone ID: <code>{res}</code>")
                else:
                    bot.send_message(chat_id, f"❌ Clone start nahi ho paya: {_esc(res)}\n"
                                              "Agar clone ban chuka hai to Clone Bot → My Clones se Start karo.")
            threading.Thread(target=_go, daemon=True).start(); return
        if act == "mine":
            bot.answer_callback_query(call.id); clones_screen(chat_id, mid, admin=False, uid=uid); return
        if arg is None:
            bot.answer_callback_query(call.id); return
        with db_lock:
            r = conn.execute("SELECT owner_id FROM clones WHERE id=?", (arg,)).fetchone()
        if not r or (r[0] != uid and uid not in admin_ids):
            bot.answer_callback_query(call.id, "❌ Not yours.", show_alert=True); return
        if act == "view":
            bot.answer_callback_query(call.id); _clone_view(chat_id, mid, arg, uid)
        elif act == "pw":
            bot.answer_callback_query(call.id)
            p = bot.send_message(chat_id, "🔐 Naya <b>admin password</b> bhejo (6–32 chars, space nahi).\nMessage turant delete ho jayega.\n\n/cancel to abort")
            bot.register_next_step_handler(p, _clone_pw_receive, arg)
        elif act in ("start", "restart"):
            bot.answer_callback_query(call.id, "Working...")
            if act == "restart": stop_clone(arg)
            ok, msg = start_clone(arg)
            if not ok: bot.send_message(chat_id, f"❌ {_esc(msg)}")
            _clone_view(chat_id, mid, arg, uid)
        elif act == "stop":
            stop_clone(arg); bot.answer_callback_query(call.id, "Stopped"); _clone_view(chat_id, mid, arg, uid)
        elif act == "del":
            kb = InlineKeyboardMarkup().add(InlineKeyboardButton("⚠️ Yes, delete", callback_data=f"x_cl:delok:{arg}"),
                                            InlineKeyboardButton("❌ No", callback_data=f"x_cl:view:{arg}"))
            bot.answer_callback_query(call.id); _edit_or_send(chat_id, mid, "🗑 Clone permanently delete karein?", kb)
        elif act == "delok":
            delete_clone(arg); bot.answer_callback_query(call.id, "Deleted"); clones_screen(chat_id, mid, admin=(uid in admin_ids), uid=uid)
    except Exception:
        logger.exception("ext_clone_callback failed")
        try: bot.answer_callback_query(call.id, "Error", show_alert=True)
        except Exception: pass

# ═══════════════════ 🎁 REFERRAL SCREENS (FREE CLONE PROGRESS) ═══════════════════
def ref_stats_text():
    with db_lock:
        tot = conn.execute("SELECT COUNT(*) FROM referrals").fetchone()[0]
        ok = conn.execute("SELECT COUNT(*) FROM referrals WHERE rewarded=1").fetchone()[0]
        issued = conn.execute("SELECT COALESCE(SUM(delta),0) FROM coin_ledger WHERE delta>0 AND reason LIKE 'referral:%'").fetchone()[0]
        c_all = conn.execute("SELECT COUNT(*) FROM clones").fetchone()[0]
        c_run = conn.execute("SELECT COUNT(*) FROM clones WHERE status='Running'").fetchone()[0]
        c_ref = conn.execute("SELECT COUNT(*) FROM clones WHERE order_id LIKE 'REF-%'").fetchone()[0]
        c_adm = conn.execute("SELECT COUNT(*) FROM clones WHERE order_id='ADMIN-FREE'").fetchone()[0]
    return ("🎁 <b>REFERRAL & CLONE STATS</b>\n\n"
            f"👥 Referrals: <b>{ok}</b> rewarded / <b>{tot}</b> total\n🪙 Coins issued: <b>{issued}</b>\n\n"
            f"🧬 Clones created: <b>{c_all}</b> (🟢 running {c_run})\n"
            f"   • via Referral (free): <b>{c_ref}</b>\n   • Admin: <b>{c_adm}</b>")

def ref_admin_menu(chat_id, message_id=None):
    text = (ref_stats_text() + "\n\n⚙️ <b>Settings</b>\n"
            f"Referral: <b>{_onoff(ref_enabled())}</b>\n🪙 Per referral: <b>{ref_reward()}</b> coins\n"
            f"🧬 Free clone after: <b>{clone_refs_needed()}</b> refers\n🧬 Clone Bot: <b>{_onoff(_flag('clone_enabled', '1'))}</b>")
    kb = InlineKeyboardMarkup(row_width=1)
    kb.add(InlineKeyboardButton("🔁 Referral: " + _onoff(ref_enabled()), callback_data="x_adm:ref_toggle"),
           InlineKeyboardButton("🪙 Set coins per referral", callback_data="x_adm:ref_reward"),
           InlineKeyboardButton("🧬 Set refers needed for free clone", callback_data="x3:clone_refs"),
           InlineKeyboardButton("💰 Add / Remove user coins", callback_data="x_adm:ref_adjust"),
           InlineKeyboardButton("🔙 Back", callback_data="admin_back"))
    _edit_or_send(chat_id, message_id, text, kb)

@bot.message_handler(func=lambda m: m.text == "🎁 Refer & Earn")
def refer_handler(message):
    uid = message.from_user.id
    if not force_join_gate(message.chat.id, uid):
        return
    if not ref_enabled():
        bot.send_message(message.chat.id, "🎁 Referral system abhi band hai."); return
    st = referral_clone_status(uid)
    with db_lock:
        pend = conn.execute("SELECT COUNT(*) FROM referrals WHERE referrer_id=? AND rewarded=0", (uid,)).fetchone()[0]
    link = f"https://t.me/{_bot_username()}?start=ref_{uid}"
    share = "https://t.me/share/url?url=" + _urlparse.quote(link, safe="") + "&text=" + _urlparse.quote("🚀 Free 24x7 bot hosting + FREE clone bot! Join karo 👇", safe="")
    kb = InlineKeyboardMarkup(row_width=1)
    kb.add(InlineKeyboardButton("📤 Share My Link", url=share),
           InlineKeyboardButton("🧬 Make FREE Clone", callback_data="x_cl:setup"),
           InlineKeyboardButton("🏆 Leaderboard", callback_data="x_rf:board"))
    bot.send_message(message.chat.id,
        "🎁✨ <b>REFER & EARN</b> ✨🎁\n\n"
        f"🔗 Aapka link:\n<code>{_esc(link)}</code>\n\n"
        f"🧬 <b>{st['need']} refer = 1 FREE Clone Bot!</b>\n"
        f"{_bar(st['into'], st['need'], min(st['need'], 10))}  <b>{st['into']}/{st['need']}</b>\n\n"
        f"👥 Successful refers: <b>{st['refs']}</b>   ⏳ Pending: <b>{pend}</b>\n"
        f"🎁 Free clone slots: <b>{st['slots']}</b>\n"
        f"🪙 Coins: <b>{coins_of(uid)}</b> (+{ref_reward()} per refer)\n\n"
        "📌 Dost naya user ho, bot start kare aur zaroori channel join kare — tabhi refer count hota hai.",
        reply_markup=kb)

# ═══════════════════ 💎 COLORFUL PREMIUM TAB ═══════════════════
_PLAN_COLORS = ("🟢", "🔵", "🟣", "🟠", "🔴", "🟡")

def premium_screen(chat_id, user_id, message_id=None):
    if not premium_button_enabled():
        _edit_or_send(chat_id, message_id, "🚫 <b>Premium is currently disabled by Admin.</b>", InlineKeyboardMarkup())
        return
    plans = get_premium_plans()
    per_day = [p["price"] / max(1, p["days"]) for p in plans]
    best = per_day.index(min(per_day)) if len(plans) > 1 else -1
    status = premium_status(user_id)
    is_p = status.startswith("PREMIUM")
    free_lim, prem_lim = effective_max_files(), premium_file_limit()
    plan_lines = []
    for i, p in enumerate(plans):
        tag = "  🔥 <b>BEST VALUE</b>" if i == best else ""
        plan_lines.append(f"{_PLAN_COLORS[i % 6]} <b>{_esc(p['name'])}</b> — ₹{p['price']:g} • {p['days']} days <i>(₹{per_day[i]:.1f}/day)</i>{tag}")
    text = (
        "🌈━━━━━━━━━━━━━━━━━━━━🌈\n"
        "💎👑 <b>PREMIUM HOSTING ZONE</b> 👑💎\n"
        "🌈━━━━━━━━━━━━━━━━━━━━🌈\n\n"
        f"{'🟢' if is_p else '🔴'} <b>Your Status:</b> {_esc(status)}\n"
        f"📁 <b>File Limit:</b> Free <b>{free_lim}</b> ➜ Premium <b>{prem_lim}</b> 🚀\n\n"
        "🟡━━ ✨ <b>PREMIUM BENEFITS</b> ✨ ━━🟡\n"
        "🟢 ⚡ Fast & Reliable Hosting\n"
        "🔵 🕘 24/7 Long-Term Hosting\n"
        f"🟣 📁 Higher File Limit ({prem_lim} projects)\n"
        "🟠 🛡️ Stable & Secure Servers\n"
        "🔴 🔔 Expiry & Status Alerts\n"
        "🟡 🧑‍💻 Easy File Management\n"
        "🟢 🎯 Priority Support\n\n"
        "📊 <b>FREE vs PREMIUM</b>\n"
        "<pre>"
        f"Feature     Free   Premium\n"
        f"Projects    {str(free_lim):<6} {prem_lim}\n"
        "Hosting     24/7   24/7\n"
        "Priority    ✖      ✔\n"
        "Alerts      ✖      ✔"
        "</pre>\n\n"
        "🎯 <b>CHOOSE YOUR PLAN</b> 👇\n" + "\n".join(plan_lines))
    kb = InlineKeyboardMarkup(row_width=1)
    for i, p in enumerate(plans):
        kb.add(InlineKeyboardButton(f"{_PLAN_COLORS[i % 6]} {p['name']} • ₹{p['price']:g} • {p['days']}d" + (" 🔥" if i == best else ""),
                                    callback_data=f"premium_plan:{i}"))
    kb.row(InlineKeyboardButton("🔄 My Status", callback_data="x3u:prem_status"),
           InlineKeyboardButton("🎁 Refer & Earn", callback_data="x3u:refer"))
    proof_url = premium_payment_proofs_url()
    if proof_url:
        kb.add(InlineKeyboardButton("📸 Premium Payment Proofs", url=proof_url))
    else:
        kb.add(InlineKeyboardButton("📸 Premium Payment Proofs", callback_data="premium_proofs_unset"))
    kb.add(InlineKeyboardButton("🔙 Back", callback_data="premium_back"))
    _edit_or_send(chat_id, message_id, text, kb)

@bot.callback_query_handler(func=lambda c: bool(c.data) and c.data.startswith("x3u:"))
def x3_user_callback(call):
    uid = call.from_user.id
    act = call.data.split(":")[1]
    try:
        if act == "prem_status":
            u = premium_until(uid)
            msg = premium_status(uid)
            if u and msg.startswith("PREMIUM"):
                msg += "\nValid till " + u[:16].replace("T", " ") + " UTC"
            bot.answer_callback_query(call.id, msg[:190], show_alert=True)
        elif act == "refer":
            bot.answer_callback_query(call.id)
            st = referral_clone_status(uid)
            link = f"https://t.me/{_bot_username()}?start=ref_{uid}"
            bot.send_message(call.message.chat.id, f"🎁 <b>Aapka Referral Link</b>\n\n<code>{_esc(link)}</code>\n\n"
                             f"🧬 {st['need']} refer = 1 FREE Clone • abhi: <b>{st['refs']}</b> refers")
        else:
            bot.answer_callback_query(call.id)
    except Exception:
        logger.exception("x3_user_callback failed")

# ═══════════════════ 🔐 ADMIN LOGIN (hash + lockout) ═══════════════════
_pw_fail = {}

def _admin_pw_hash(pw):
    return hashlib.sha256(("danger-admin:" + pw).encode()).hexdigest()

def _admin_pw_ok(text):
    t = text or ""
    h = str(get_setting("admin_pw_hash", "") or "")
    if h:
        return _hmac.compare_digest(_admin_pw_hash(t), h)
    return _hmac.compare_digest(t, ADMIN_PASSWORD)

def check_admin_password(message):
    uid = message.from_user.id
    if uid not in admin_ids:
        return
    f = _pw_fail.get(uid, (0, 0.0))
    if f[0] >= 5 and time.time() - f[1] < 600:
        bot.reply_to(message, "⛔ Bahut zyada galat attempts. 10 minute baad try karo."); return
    if _admin_pw_ok(message.text):
        _pw_fail.pop(uid, None)
        try: bot.delete_message(message.chat.id, message.message_id)
        except Exception: pass
        bot.send_message(message.chat.id, "✅ Access granted. Welcome to Admin Panel.", reply_markup=admin_panel_kb())
    else:
        _pw_fail[uid] = ((f[0] + 1) if time.time() - f[1] < 600 else 1, time.time())
        bot.reply_to(message, "❌ Incorrect password.")

# ═══════════════════ 👑 SUPER ADMIN TOOLS ═══════════════════
def x3_menu(chat_id, message_id=None):
    kb = InlineKeyboardMarkup(row_width=2)
    kb.add(InlineKeyboardButton("📡 Log Groups", callback_data="x3:fg"),
           InlineKeyboardButton("🔔 Event Switches", callback_data="x3:ev"))
    kb.add(InlineKeyboardButton("🧬 Clone Settings", callback_data="x3:clone_cfg"),
           InlineKeyboardButton("📤 Export Clones", callback_data="x3:clones_csv"))
    kb.add(InlineKeyboardButton("🔁 Restart All Clones", callback_data="x3:cl_restart"),
           InlineKeyboardButton("⏹ Stop All Clones", callback_data="x3:cl_stop"))
    kb.add(InlineKeyboardButton("🚫 Block User", callback_data="x3:block"),
           InlineKeyboardButton("✅ Unblock User", callback_data="x3:unblock"))
    kb.add(InlineKeyboardButton("🏆 Top Users", callback_data="x3:top"),
           InlineKeyboardButton("📈 Growth 7 Days", callback_data="x3:growth"))
    kb.add(InlineKeyboardButton("😴 Inactive Users", callback_data="x3:inactive"),
           InlineKeyboardButton("🧾 Recent Uploads", callback_data="x3:recent"))
    kb.add(InlineKeyboardButton("🔍 Find File", callback_data="x3:findfile"),
           InlineKeyboardButton("🛑 Stop User's Bots", callback_data="x3:killuser"))
    kb.add(InlineKeyboardButton("🎁 Gift Premium to ALL", callback_data="x3:giftall"),
           InlineKeyboardButton("🪙 Coins to ALL", callback_data="x3:coins_all"))
    kb.add(InlineKeyboardButton("⏰ Premium Expiring", callback_data="x3:expiring"),
           InlineKeyboardButton("🔔 Expiry Alerts: " + _onoff(_flag("premium_reminder", "1")), callback_data="x3:prem_rem"))
    kb.add(InlineKeyboardButton("📣 Broadcast Premium", callback_data="x3:bc_prem"),
           InlineKeyboardButton("📣 Broadcast Free", callback_data="x3:bc_free"))
    kb.add(InlineKeyboardButton("📝 Welcome Banner", callback_data="x3:banner"),
           InlineKeyboardButton("🔒 Lock Signups: " + _onoff(_flag("lock_signups", "0")), callback_data="x3:lock"))
    kb.add(InlineKeyboardButton("📅 Today Summary", callback_data="x3:today"),
           InlineKeyboardButton("🗓 Daily Report: " + _onoff(_flag("daily_report", "0")), callback_data="x3:daily"))
    kb.add(InlineKeyboardButton("🕐 Report Hour (UTC)", callback_data="x3:daily_hour"),
           InlineKeyboardButton("📨 Send Report Now", callback_data="x3:daily_now"))
    kb.add(InlineKeyboardButton("💾 Auto Backup", callback_data="x3:backup_h"),
           InlineKeyboardButton("🖥 Live Server", callback_data="x3:server"))
    kb.add(InlineKeyboardButton("🧹 Clean Old Logs", callback_data="x3:clean"),
           InlineKeyboardButton("🔐 Change Password", callback_data="x3:chpw"))
    kb.add(InlineKeyboardButton("🔙 Admin Panel", callback_data="admin_back"))
    _edit_or_send(chat_id, message_id, "👑✨ <b>SUPER ADMIN TOOLS</b> ✨👑\n\nSab advanced features ek jagah 👇", kb)

def clone_cfg_menu(chat_id, message_id=None):
    kb = InlineKeyboardMarkup(row_width=1)
    kb.add(InlineKeyboardButton("🧬 Clone Bot: " + _onoff(_flag("clone_enabled", "1")), callback_data="x3:clone_toggle"),
           InlineKeyboardButton(f"👥 Refers needed: {clone_refs_needed()}", callback_data="x3:clone_refs"),
           InlineKeyboardButton(f"📦 Max clones / user: {clone_max_per_user()}", callback_data="x3:clone_max"),
           InlineKeyboardButton("🧬 All Clones", callback_data="x_adm:clones"),
           InlineKeyboardButton("🔙 Super Tools", callback_data="x3:menu"))
    _edit_or_send(chat_id, message_id,
        "🧬 <b>CLONE SETTINGS</b>\n\nClone ab <b>FREE</b> hai — user ko ye refers karne padte hain.\n\n"
        f"Status: <b>{_onoff(_flag('clone_enabled', '1'))}</b>\n👥 Free clone after: <b>{clone_refs_needed()}</b> refers\n"
        f"📦 Max per user: <b>{clone_max_per_user()}</b>\n👑 Admin: unlimited", kb)

def _x3_prompt(chat_id, text, handler, *args):
    p = bot.send_message(chat_id, text + "\n\n/cancel to abort")
    bot.register_next_step_handler(p, handler, *args)

def _x3_cancelled(message):
    if message.from_user.id not in admin_ids:
        return True
    if (message.text or "").strip().lower() == "/cancel":
        bot.send_message(message.chat.id, "❌ Cancelled.", reply_markup=admin_panel_kb()); return True
    return False

def _x3_set_num_receive(message, key, label, lo, hi):
    if _x3_cancelled(message): return
    t = (message.text or "").strip()
    if not re.fullmatch(r"\d{1,6}", t) or not (lo <= int(t) <= hi):
        _x3_prompt(message.chat.id, f"❌ {lo} se {hi} ke beech number bhejo.", _x3_set_num_receive, key, label, lo, hi); return
    set_setting(key, t); log_admin(key, t)
    bot.send_message(message.chat.id, f"✅ {label}: <b>{t}</b>", reply_markup=admin_panel_kb())

def _x3_block_receive(message, block):
    if _x3_cancelled(message): return
    t = (message.text or "").strip()
    if not re.fullmatch(r"\d{5,15}", t):
        _x3_prompt(message.chat.id, "❌ Numeric user ID bhejo.", _x3_block_receive, block); return
    uid = int(t)
    if uid in admin_ids:
        bot.send_message(message.chat.id, "❌ Admin ko block nahi kar sakte.", reply_markup=admin_panel_kb()); return
    with db_lock:
        ex = conn.execute("SELECT 1 FROM users WHERE user_id=?", (uid,)).fetchone()
        if ex:
            conn.execute("UPDATE users SET blocked=? WHERE user_id=?", (1 if block else 0, uid)); conn.commit()
    if not ex:
        bot.send_message(message.chat.id, "❌ Ye user bot me nahi hai.", reply_markup=admin_panel_kb()); return
    try:
        bot.send_message(uid, "🚫 <b>You have been blocked by the Admin.</b>" if block else "✅ <b>You have been unblocked by the Admin.</b>")
    except Exception:
        pass
    _v3_fwd_block(uid, block)
    log_admin("block" if block else "unblock", uid)
    bot.send_message(message.chat.id, f"{'🚫 Blocked' if block else '✅ Unblocked'}: <code>{uid}</code>", reply_markup=admin_panel_kb())

def _v3_fwd_block(uid, block):
    fwd_event("block", f"{'🚫 <b>USER BLOCKED</b>' if block else '✅ <b>USER UNBLOCKED</b>'}\n\n"
                       f"🆔 <code>{uid}</code> — {_esc(_uname_txt(_db_username(uid)))}\n🤖 Bot: @{_esc(_bot_username())}")

def _x3_top_text():
    with db_lock:
        f = conn.execute("SELECT user_id, COUNT(*) c FROM files GROUP BY user_id ORDER BY c DESC LIMIT 8").fetchall()
        r = conn.execute("SELECT referrer_id, COUNT(*) c FROM referrals WHERE rewarded=1 GROUP BY referrer_id ORDER BY c DESC LIMIT 8").fetchall()
    a = "\n".join(f"{i}. <code>{x[0]}</code> {_esc(_uname_txt(_db_username(x[0])))} — <b>{x[1]}</b> files" for i, x in enumerate(f, 1)) or "—"
    b = "\n".join(f"{i}. <code>{x[0]}</code> {_esc(_uname_txt(_db_username(x[0])))} — <b>{x[1]}</b> refers" for i, x in enumerate(r, 1)) or "—"
    return f"🏆 <b>TOP USERS</b>\n\n📁 <b>By files</b>\n{a}\n\n🎁 <b>By referrals</b>\n{b}"

def _x3_growth_text():
    days = [(datetime.utcnow() - timedelta(days=i)).strftime("%Y-%m-%d") for i in range(6, -1, -1)]
    with db_lock:
        counts = [conn.execute("SELECT COUNT(*) FROM users WHERE joined_at LIKE ?", (d + "%",)).fetchone()[0] for d in days]
    mx = max(counts) or 1
    lines = [f"<code>{d[5:]}</code> {'█' * max(0, round(c / mx * 12))} <b>{c}</b>" for d, c in zip(days, counts)]
    return "📈 <b>NEW USERS — LAST 7 DAYS</b>\n\n" + "\n".join(lines) + f"\n\nTotal: <b>{sum(counts)}</b>"

def _x3_recent_text():
    with db_lock:
        rows = conn.execute("SELECT user_id,orig_name,uploaded_at,file_type,status FROM files ORDER BY id DESC LIMIT 15").fetchall()
    body = "\n".join(f"• <code>{r[0]}</code> — {_esc(r[1])} ({_esc(r[3])}) <i>{_esc((r[2] or '')[:16])}</i>" for r in rows) or "Abhi koi upload nahi."
    return "🧾 <b>RECENT UPLOADS (15)</b>\n\n" + body

def _x3_find_receive(message):
    if _x3_cancelled(message): return
    q = (message.text or "").strip()[:40]
    with db_lock:
        rows = conn.execute("SELECT id,user_id,orig_name,file_type FROM files WHERE orig_name LIKE ? ORDER BY id DESC LIMIT 15", (f"%{q}%",)).fetchall()
    body = "\n".join(f"• #{r[0]} — <code>{r[1]}</code> — {_esc(r[2])} ({_esc(r[3])})" for r in rows) or "Kuch nahi mila."
    bot.send_message(message.chat.id, f"🔍 <b>Search: {_esc(q)}</b>\n\n{body}", reply_markup=admin_panel_kb())

def _x3_kill_receive(message):
    if _x3_cancelled(message): return
    t = (message.text or "").strip()
    if not re.fullmatch(r"\d{5,15}", t):
        _x3_prompt(message.chat.id, "❌ Numeric user ID bhejo.", _x3_kill_receive); return
    with db_lock:
        ids = [r[0] for r in conn.execute("SELECT id FROM files WHERE user_id=?", (int(t),)).fetchall()]
    n = 0
    for fid in ids:
        if is_file_running(fid):
            stop_file_process(fid); n += 1
    log_admin("stop_user_bots", f"{t} ({n})")
    bot.send_message(message.chat.id, f"🛑 User <code>{t}</code> ke <b>{n}</b> running bots stop kiye.", reply_markup=admin_panel_kb())

def _x3_inactive_receive(message):
    if _x3_cancelled(message): return
    t = (message.text or "").strip()
    if not re.fullmatch(r"\d{1,4}", t) or int(t) < 1:
        _x3_prompt(message.chat.id, "❌ Days (1–9999) bhejo.", _x3_inactive_receive); return
    cutoff = (datetime.utcnow() - timedelta(days=int(t))).isoformat()
    with db_lock:
        ids = [r[0] for r in conn.execute("SELECT user_id FROM users WHERE last_seen<? AND blocked=0", (cutoff,)).fetchall()]
    _x3_prompt(message.chat.id, f"😴 <b>{len(ids)}</b> users {t} din se inactive hain.\n\nUnhe bhejne ke liye message bhejo (text/photo).", _x3_inactive_send, ids)

def _x3_inactive_send(message, ids):
    if _x3_cancelled(message): return
    _x3_copy_to(message, ids, "inactive")

def _x3_copy_to(message, ids, label):
    chat_id, mid = message.chat.id, message.message_id
    def _run():
        ok = bad = 0
        for u in ids:
            try: bot.copy_message(u, chat_id, mid); ok += 1
            except Exception: bad += 1
            time.sleep(0.05)
        log_admin("broadcast_" + label, f"{ok}/{len(ids)}")
        bot.send_message(chat_id, f"✅ <b>{label.title()} broadcast done</b>\n📬 Sent: <b>{ok}</b>  ❌ Failed: <b>{bad}</b>", reply_markup=admin_panel_kb())
    bot.send_message(chat_id, f"📤 {len(ids)} users ko bheja ja raha hai...")
    threading.Thread(target=_run, daemon=True).start()

def _x3_bc_receive(message, premium):
    if _x3_cancelled(message): return
    now = datetime.utcnow().isoformat()
    with db_lock:
        if premium:
            ids = [r[0] for r in conn.execute("SELECT user_id FROM users WHERE premium_until>? AND blocked=0", (now,)).fetchall()]
        else:
            ids = [r[0] for r in conn.execute("SELECT user_id FROM users WHERE (premium_until IS NULL OR premium_until<=?) AND blocked=0", (now,)).fetchall()]
    _x3_copy_to(message, ids, "premium" if premium else "free")

def _x3_gift_receive(message):
    if _x3_cancelled(message): return
    t = (message.text or "").strip()
    if not re.fullmatch(r"\d{1,4}", t) or int(t) < 1:
        _x3_prompt(message.chat.id, "❌ Days (1–3650) bhejo.", _x3_gift_receive); return
    with db_lock:
        n = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    kb = InlineKeyboardMarkup(row_width=2).add(InlineKeyboardButton(f"✅ Gift {t} days to {n} users", callback_data=f"x3:giftok:{int(t)}"),
                                              InlineKeyboardButton("❌ Cancel", callback_data="x3:menu"))
    bot.send_message(message.chat.id, f"🎁 <b>{n}</b> users ko <b>{t} din</b> ka Premium dena confirm karo:", reply_markup=kb)

def _x3_gift_all(chat_id, days):
    with db_lock:
        ids = [r[0] for r in conn.execute("SELECT user_id FROM users WHERE blocked=0").fetchall()]
    n = 0
    for u in ids:
        try:
            grant_premium(u, days, _fwd=False); n += 1
            try: bot.send_message(u, f"🎁💎 <b>Surprise!</b> Admin ne aapko <b>{days} din</b> ka FREE Premium gift kiya! 🎉")
            except Exception: pass
        except Exception:
            logger.exception("gift failed for %s", u)
        time.sleep(0.05)
    log_admin("gift_premium_all", f"{days}d x{n}")
    fwd_event("premium", f"🎁💎 <b>PREMIUM GIFT TO ALL</b>\n\n{n} users ko <b>{days} din</b> ka Premium mila! 🎉\n🤖 Bot: @{_esc(_bot_username())}")
    bot.send_message(chat_id, f"✅ {n} users ko {days} din Premium gift ho gaya.", reply_markup=admin_panel_kb())

def _x3_expiring_rows(days=3):
    now = datetime.utcnow()
    with db_lock:
        return conn.execute("SELECT user_id,premium_until FROM users WHERE premium_until>? AND premium_until<=? ORDER BY premium_until",
                            (now.isoformat(), (now + timedelta(days=days)).isoformat())).fetchall()

def _x3_remind_user(uid, until):
    try:
        left = max(0, int((datetime.fromisoformat(until) - datetime.utcnow()).total_seconds()))
        bot.send_message(uid, "⏰💎 <b>Premium Expiry Reminder</b>\n\n"
                              f"Aapka Premium <b>{left // 86400}d {(left % 86400) // 3600}h</b> me expire hoga.\n"
                              "Hosting chalti rahe isliye 💎 Premium se renew kar lo!")
        return True
    except Exception:
        return False

def _x3_banner_receive(message):
    if _x3_cancelled(message): return
    t = (message.text or "").strip()
    if t.lower() in ("/clear", "clear"):
        set_setting("welcome_banner", ""); msg = "✅ Banner hata diya."
    else:
        set_setting("welcome_banner", t[:200]); msg = "✅ Banner set ho gaya."
    log_admin("welcome_banner", t[:60])
    bot.send_message(message.chat.id, msg, reply_markup=admin_panel_kb())

def _x3_chpw_receive(message):
    uid = message.from_user.id
    t = (message.text or "").strip()
    try: bot.delete_message(message.chat.id, message.message_id)
    except Exception: pass
    if uid not in admin_ids:
        return
    if t.lower() == "/cancel":
        bot.send_message(message.chat.id, "❌ Cancelled.", reply_markup=admin_panel_kb()); return
    if not re.fullmatch(r"\S{6,32}", t):
        _x3_prompt(message.chat.id, "❌ Password 6–32 characters, space nahi.", _x3_chpw_receive); return
    set_setting("admin_pw_hash", _admin_pw_hash(t)); log_admin("admin_password_changed", "")
    bot.send_message(message.chat.id, "✅ Admin password change ho gaya (message delete kar diya).", reply_markup=admin_panel_kb())

def _x3_coins_all_receive(message):
    if _x3_cancelled(message): return
    t = (message.text or "").strip()
    if not re.fullmatch(r"\d{1,5}", t) or int(t) < 1:
        _x3_prompt(message.chat.id, "❌ Coins (1–99999) bhejo.", _x3_coins_all_receive); return
    with db_lock:
        ids = [r[0] for r in conn.execute("SELECT user_id FROM users").fetchall()]
    for u in ids:
        add_coins(u, int(t), "admin:gift_all")
    log_admin("coins_all", f"{t} x{len(ids)}")
    bot.send_message(message.chat.id, f"✅ {len(ids)} users ko {t} coins mile.", reply_markup=admin_panel_kb())

def _x3_clean_receive(message):
    if _x3_cancelled(message): return
    t = (message.text or "").strip()
    if not re.fullmatch(r"\d{1,4}", t):
        _x3_prompt(message.chat.id, "❌ Days bhejo (0–9999).", _x3_clean_receive); return
    cutoff = time.time() - int(t) * 86400
    freed = n = 0
    for d in (LOGS_DIR, TEMP_DIR):
        for name in os.listdir(d):
            p = os.path.join(d, name)
            try:
                lim = min(cutoff, time.time() - 3600) if d == TEMP_DIR else cutoff
                if os.path.isfile(p) and os.path.getmtime(p) < lim and (d == TEMP_DIR or name.endswith(".log")):
                    freed += os.path.getsize(p); os.remove(p); n += 1
            except Exception:
                pass
    log_admin("clean_logs", f"{n} files")
    bot.send_message(message.chat.id, f"🧹 <b>{n}</b> purani files delete, <b>{freed / (1024 * 1024):.2f} MB</b> free.", reply_markup=admin_panel_kb())

def _x3_server_text():
    cpu = psutil.cpu_percent(interval=0.3)
    vm, du = psutil.virtual_memory(), shutil.disk_usage(BASE_DIR)
    try: la = os.getloadavg(); load = f"{la[0]:.2f} / {la[1]:.2f} / {la[2]:.2f}"
    except Exception: load = "n/a"
    try: net = psutil.net_io_counters(); nt = f"⬆️ {net.bytes_sent / 1048576:.0f} MB  ⬇️ {net.bytes_recv / 1048576:.0f} MB"
    except Exception: nt = "n/a"
    up = datetime.utcnow() - START_TIME
    return ("🖥 <b>LIVE SERVER</b>\n\n"
            f"⚡ CPU: <b>{cpu:.1f}%</b> ({psutil.cpu_count()} cores)\n📊 Load: <code>{load}</code>\n"
            f"💾 RAM: <b>{vm.percent:.1f}%</b> ({vm.used / 1073741824:.2f}/{vm.total / 1073741824:.2f} GB)\n"
            f"💽 Disk: <b>{du.used / du.total * 100:.1f}%</b> • free {du.free / 1073741824:.2f} GB\n"
            f"🌐 Net: {nt}\n🧵 Bots running: <b>{len(processes)}</b> • 🧬 Clones: <b>{len(clone_procs)}</b>\n"
            f"⏱ Uptime: <b>{up.days}d {up.seconds // 3600}h {(up.seconds % 3600) // 60}m</b>")

def _today_stats_text():
    today = datetime.utcnow().strftime("%Y-%m-%d"); now = datetime.utcnow().isoformat()
    with db_lock:
        g = lambda q, *a: conn.execute(q, a).fetchone()[0]
        nu = g("SELECT COUNT(*) FROM users WHERE joined_at LIKE ?", today + "%")
        up = g("SELECT COUNT(*) FROM files WHERE uploaded_at LIKE ?", today + "%")
        tu = g("SELECT COUNT(*) FROM users")
        pr = g("SELECT COUNT(*) FROM users WHERE premium_until>?", now)
        nc = g("SELECT COUNT(*) FROM clones WHERE created_at LIKE ?", today + "%")
        rf = g("SELECT COUNT(*) FROM referrals WHERE created_at LIKE ?", today + "%")
        bl = g("SELECT COUNT(*) FROM users WHERE blocked=1")
    return (f"📅 <b>DAILY REPORT — {today}</b>\n\n"
            f"🆕 New users: <b>{nu}</b>\n📤 Uploads: <b>{up}</b>\n🧬 New clones: <b>{nc}</b>\n🎁 Referrals: <b>{rf}</b>\n\n"
            f"👥 Total users: <b>{tu}</b>\n💎 Premium users: <b>{pr}</b>\n🚫 Blocked: <b>{bl}</b>\n"
            f"🟢 Bots running: <b>{len(processes)}</b>\n🤖 Bot: @{_esc(_bot_username())}")

def _x3_clones_csv(chat_id):
    path = os.path.join(TEMP_DIR, f"clones_{int(time.time())}.csv")
    with db_lock:
        rows = conn.execute("SELECT id,owner_id,bot_username,admin_id,admin_username,channel_link,credit,status,order_id,created_at FROM clones ORDER BY id").fetchall()
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "owner_id", "bot_username", "admin_id", "admin_username", "channel", "credit", "status", "via", "created_at"])
        for r in rows:
            w.writerow(list(r))
    with open(path, "rb") as f:
        bot.send_document(chat_id, f, caption="🧬 Clones list (tokens/passwords include nahi hain)")
    try: os.remove(path)
    except Exception: pass

@bot.callback_query_handler(func=lambda c: bool(c.data) and c.data.startswith("x3:"))
def x3_admin_callback(call):
    uid, chat_id, mid = call.from_user.id, call.message.chat.id, call.message.message_id
    if uid not in admin_ids:
        bot.answer_callback_query(call.id, "⛔ Not authorized.", show_alert=True); return
    parts = call.data.split(":")
    act = parts[1]
    arg = parts[2] if len(parts) > 2 else None
    try:
        ans = lambda t=None, a=False: bot.answer_callback_query(call.id, t, show_alert=a)
        if act == "menu": ans(); x3_menu(chat_id, mid)
        elif act == "fg": ans(); fwd_menu(chat_id, mid)
        elif act == "fg_master": _toggle("fwd_master", "1"); ans(); fwd_menu(chat_id, mid)
        elif act == "fg_t":
            with db_lock:
                conn.execute("UPDATE fwd_groups SET active=1-active WHERE id=?", (int(arg),)); conn.commit()
            ans(); fwd_menu(chat_id, mid)
        elif act == "fg_d":
            with db_lock:
                conn.execute("DELETE FROM fwd_groups WHERE id=?", (int(arg),)); conn.commit()
            ans("Removed"); fwd_menu(chat_id, mid)
        elif act == "fg_test":
            with db_lock:
                r = conn.execute("SELECT chat_ref FROM fwd_groups WHERE id=?", (int(arg),)).fetchone()
            try:
                bot.send_message(_chat_target(r[0]), "🧪 <b>Test message</b> — Log Group sahi kaam kar raha hai ✅"); ans("Test sent ✅", True)
            except Exception as e:
                ans(f"Failed: {str(e)[:150]}", True)
        elif act == "fg_add":
            ans(); _x3_prompt(chat_id, "📡 <b>Add Log Group</b>\n\nGroup ka <code>-100...</code> ID ya <code>@groupname</code> bhejo.\n⚠️ Bot us group me add (aur admin) hona chahiye.", _fwd_add_receive)
        elif act == "ev": ans(); fwd_events_menu(chat_id, mid)
        elif act == "ev_t":
            if arg in dict(FWD_EVENTS): _toggle("fwd_" + arg, "1")
            ans(); fwd_events_menu(chat_id, mid)
        elif act == "clone_cfg": ans(); clone_cfg_menu(chat_id, mid)
        elif act == "clone_toggle": _toggle("clone_enabled", "1"); ans(); clone_cfg_menu(chat_id, mid)
        elif act == "clone_refs":
            ans(); _x3_prompt(chat_id, f"👥 Free clone ke liye kitne successful refer chahiye? (abhi {clone_refs_needed()}) — 1 se 100", _x3_set_num_receive, "clone_refs_needed", "Refers needed", 1, 100)
        elif act == "clone_max":
            ans(); _x3_prompt(chat_id, f"📦 Ek user max kitne clones bana sake? (abhi {clone_max_per_user()}) — 1 se 50", _x3_set_num_receive, "clone_max_per_user", "Max clones per user", 1, 50)
        elif act == "clones_csv": ans(); _x3_clones_csv(chat_id)
        elif act in ("cl_restart", "cl_stop"):
            ans("Working...")
            with db_lock:
                ids = [r[0] for r in conn.execute("SELECT id FROM clones").fetchall()]
            def _run():
                for c in ids:
                    try:
                        stop_clone(c)
                        if act == "cl_restart": start_clone(c); time.sleep(2)
                    except Exception:
                        logger.exception("clone bulk action failed")
                bot.send_message(chat_id, f"✅ {len(ids)} clones {'restart' if act == 'cl_restart' else 'stop'} ho gaye.", reply_markup=admin_panel_kb())
            threading.Thread(target=_run, daemon=True).start()
        elif act == "block": ans(); _x3_prompt(chat_id, "🚫 Block karne wale user ka numeric ID bhejo.", _x3_block_receive, True)
        elif act == "unblock": ans(); _x3_prompt(chat_id, "✅ Unblock karne wale user ka numeric ID bhejo.", _x3_block_receive, False)
        elif act == "top": ans(); _edit_or_send(chat_id, mid, _x3_top_text(), InlineKeyboardMarkup().add(InlineKeyboardButton("🔙 Super Tools", callback_data="x3:menu")))
        elif act == "growth": ans(); _edit_or_send(chat_id, mid, _x3_growth_text(), InlineKeyboardMarkup().add(InlineKeyboardButton("🔙 Super Tools", callback_data="x3:menu")))
        elif act == "recent": ans(); _edit_or_send(chat_id, mid, _x3_recent_text(), InlineKeyboardMarkup().add(InlineKeyboardButton("🔙 Super Tools", callback_data="x3:menu")))
        elif act == "inactive": ans(); _x3_prompt(chat_id, "😴 Kitne din se inactive users chahiye? (number bhejo)", _x3_inactive_receive)
        elif act == "findfile": ans(); _x3_prompt(chat_id, "🔍 File / project ka naam (ya kuch hissa) bhejo.", _x3_find_receive)
        elif act == "killuser": ans(); _x3_prompt(chat_id, "🛑 Us user ka numeric ID bhejo jiske sab running bots stop karne hain.", _x3_kill_receive)
        elif act == "giftall": ans(); _x3_prompt(chat_id, "🎁 Sab users ko kitne din ka Premium gift dena hai? (1–3650)", _x3_gift_receive)
        elif act == "giftok":
            ans("Gifting...")
            threading.Thread(target=_x3_gift_all, args=(chat_id, int(arg)), daemon=True).start()
        elif act == "coins_all": ans(); _x3_prompt(chat_id, "🪙 Har user ko kitne coins dene hain?", _x3_coins_all_receive)
        elif act == "expiring":
            ans(); rows = _x3_expiring_rows(3)
            body = "\n".join(f"• <code>{r[0]}</code> {_esc(_uname_txt(_db_username(r[0])))} — {r[1][:16]}" for r in rows[:25]) or "Koi nahi."
            kb = InlineKeyboardMarkup(row_width=1).add(InlineKeyboardButton("📣 Remind them now", callback_data="x3:remind"),
                                                       InlineKeyboardButton("🔙 Super Tools", callback_data="x3:menu"))
            _edit_or_send(chat_id, mid, f"⏰ <b>PREMIUM EXPIRING IN 3 DAYS</b> ({len(rows)})\n\n{body}", kb)
        elif act == "remind":
            rows = _x3_expiring_rows(3); n = sum(1 for r in rows if _x3_remind_user(r[0], r[1]))
            ans(f"{n}/{len(rows)} reminders sent", True)
        elif act == "prem_rem": _toggle("premium_reminder", "1"); ans(); x3_menu(chat_id, mid)
        elif act == "bc_prem": ans(); _x3_prompt(chat_id, "📣 Sirf <b>Premium</b> users ko bhejne wala message bhejo.", _x3_bc_receive, True)
        elif act == "bc_free": ans(); _x3_prompt(chat_id, "📣 Sirf <b>Free</b> users ko bhejne wala message bhejo.", _x3_bc_receive, False)
        elif act == "banner": ans(); _x3_prompt(chat_id, "📝 Welcome banner text bhejo (max 200). Hatane ke liye <code>/clear</code>.", _x3_banner_receive)
        elif act == "lock": _toggle("lock_signups", "0"); ans(); x3_menu(chat_id, mid)
        elif act == "today": ans(); _edit_or_send(chat_id, mid, _today_stats_text(), InlineKeyboardMarkup().add(InlineKeyboardButton("🔙 Super Tools", callback_data="x3:menu")))
        elif act == "daily": _toggle("daily_report", "0"); ans(); x3_menu(chat_id, mid)
        elif act == "daily_hour": ans(); _x3_prompt(chat_id, f"🕐 Daily report kis UTC ghante (0–23) par jaaye? (abhi {_int_setting('daily_report_hour', '18')})", _x3_set_num_receive, "daily_report_hour", "Report hour (UTC)", 0, 23)
        elif act == "daily_now":
            ans("Sent"); txt = _today_stats_text(); fwd_event("daily", txt); bot.send_message(chat_id, txt)
        elif act == "backup_h": ans(); _x3_prompt(chat_id, f"💾 Har kitne ghante me DB backup admin ko mile? (abhi {_int_setting('auto_backup_hours', '0')}, 0 = off, max 720)", _x3_set_num_receive, "auto_backup_hours", "Auto backup hours", 0, 720)
        elif act == "server": ans(); _edit_or_send(chat_id, mid, _x3_server_text(), InlineKeyboardMarkup().add(InlineKeyboardButton("🔄 Refresh", callback_data="x3:server"), InlineKeyboardButton("🔙 Super Tools", callback_data="x3:menu")))
        elif act == "clean": ans(); _x3_prompt(chat_id, "🧹 Kitne din se purane logs/temp files delete karne hain? (0 = sab purane)", _x3_clean_receive)
        elif act == "chpw": ans(); _x3_prompt(chat_id, "🔐 Naya admin password bhejo (6–32 chars, space nahi). Message delete ho jayega.", _x3_chpw_receive)
        else: ans("Unknown action")
    except Exception:
        logger.exception("x3_admin_callback failed")
        try: bot.answer_callback_query(call.id, "Error", show_alert=True)
        except Exception: pass

# ═══════════════════ ⏱ BACKGROUND WORKERS ═══════════════════
def v3_daily_report_worker():
    while True:
        try:
            if _flag("daily_report", "0"):
                now = datetime.utcnow()
                if now.hour == _int_setting("daily_report_hour", "18") and get_setting("daily_report_last", "") != now.strftime("%Y-%m-%d"):
                    set_setting("daily_report_last", now.strftime("%Y-%m-%d"))
                    txt = _today_stats_text()
                    fwd_event("daily", txt); _notify_admins(txt)
        except Exception:
            logger.exception("daily report worker failed")
        time.sleep(60)

def v3_auto_backup_worker():
    while True:
        try:
            hrs = _int_setting("auto_backup_hours", "0")
            if hrs > 0:
                last = get_setting("auto_backup_last", "")
                due = True
                if last:
                    try: due = datetime.utcnow() - datetime.fromisoformat(last) >= timedelta(hours=hrs)
                    except Exception: due = True
                if due:
                    set_setting("auto_backup_last", datetime.utcnow().isoformat())
                    for aid in set(admin_ids):          # DM to admins only — never to groups
                        try: admin_backup(aid)
                        except Exception: logger.exception("auto backup send failed")
                    bd = os.path.join(DATA_DIR, "backups")
                    files = sorted(os.listdir(bd)) if os.path.isdir(bd) else []
                    for old in files[:-10]:
                        try: os.remove(os.path.join(bd, old))
                        except Exception: pass
        except Exception:
            logger.exception("auto backup worker failed")
        time.sleep(300)

def v3_premium_reminder_worker():
    while True:
        try:
            if _flag("premium_reminder", "1"):
                for uid, until in _x3_expiring_rows(3):
                    if get_setting(f"prem_rem_{uid}", "") != until:
                        if _x3_remind_user(uid, until):
                            set_setting(f"prem_rem_{uid}", until)
        except Exception:
            logger.exception("premium reminder worker failed")
        time.sleep(3600)

# ═════════════════════ END OF EXTENSIONS v3 ═════════════════════


# ╔══════════════════════════════════════════════════════════════════╗
# ║  EXTENSIONS v4 — Auto-install • Coloured UI • Pro Tools          ║
# ║  Clone "Powered by" bio • Clone network broadcast • My Tools     ║
# ╚══════════════════════════════════════════════════════════════════╝
def _v4_init():
    with db_lock:
        for k, v in (("auto_install", "1"), ("ui_colors", "1"), ("ui_noemoji", "1"),
                     ("upload_json", "all"), ("upload_zip", "all"), ("max_upload_mb", "20")):
            conn.execute("INSERT OR IGNORE INTO bot_settings (key,value) VALUES (?,?)", (k, v))
        if conn.execute("SELECT value FROM bot_settings WHERE key='v4_migrated'").fetchone() is None:
            # one-time: files run right after a clean scan (admin can switch approval back on anytime)
            conn.execute("INSERT OR REPLACE INTO bot_settings (key,value) VALUES ('python_approval','0')")
            conn.execute("INSERT OR REPLACE INTO bot_settings (key,value) VALUES ('v4_migrated','1')")
        conn.commit()
_v4_init()

# ── Host username / clone bio ────────────────────────────────────────
_host_uname_cache = {"v": None}

def _host_username():
    if IS_CLONE:
        return (HOST_BOT_USERNAME or "").lstrip("@")
    if _host_uname_cache["v"] is None:
        try:
            _host_uname_cache["v"] = bot.get_me().username or ""
        except Exception:
            return ""
    return _host_uname_cache["v"]

def apply_clone_bio(token):
    """Write 'Powered by @host' into the clone bot's bio (short description) and description."""
    host = _host_username()
    if not host or not token:
        return False
    ok = True
    for method, payload in (
        ("setMyShortDescription", {"short_description": f"Powered by @{host}"}),
        ("setMyDescription", {"description": f"Powered by @{host}\n\nApna bot 24x7 host karo: @{host}"}),
    ):
        try:
            r = requests.post(f"https://api.telegram.org/bot{token}/{method}", json=payload, timeout=15)
            ok = ok and bool(r.ok and r.json().get("ok"))
        except Exception:
            ok = False
    return ok

def v4_bio_worker():
    time.sleep(60)
    while True:
        try:
            with db_lock:
                toks = [r[0] for r in conn.execute("SELECT bot_token FROM clones WHERE bot_token IS NOT NULL").fetchall()]
            for t in toks:
                apply_clone_bio(t)
                time.sleep(1.5)
        except Exception:
            logger.exception("bio worker failed")
        time.sleep(6 * 3600)

# ── Clone network broadcast ──────────────────────────────────────────
def _clone_users(row):
    db = os.path.join(row["folder"] or "", "data", "metadata.db")
    if not os.path.isfile(db):
        return []
    for attempt in range(2):
        try:
            src = db
            if attempt == 1:                       # fallback: read a copy
                src = os.path.join(TEMP_DIR, f"cl_{row['id']}_users.db")
                shutil.copyfile(db, src)
            c = sqlite3.connect(f"file:{src}?mode=ro", uri=True, timeout=10)
            try:
                return [r[0] for r in c.execute("SELECT user_id FROM users WHERE COALESCE(blocked,0)=0")]
            finally:
                c.close()
        except Exception:
            continue
    return []

def _tg_send(token, chat_id, text):
    """-> 'ok' | 'gone' | 'fail'  (handles flood-wait)."""
    for _ in range(3):
        try:
            r = requests.post(f"https://api.telegram.org/bot{token}/sendMessage",
                              json={"chat_id": chat_id, "text": text, "parse_mode": "HTML",
                                    "disable_web_page_preview": True}, timeout=20)
            if r.status_code == 429:
                time.sleep(int((r.json().get("parameters") or {}).get("retry_after", 3)) + 1)
                continue
            if r.ok:
                return "ok"
            return "gone" if r.status_code in (400, 403) else "fail"
        except Exception:
            time.sleep(1)
    return "fail"

def clone_network_broadcast(admin_chat, text, mode="both"):
    host = _host_username()
    body = "📣 <b>Announcement</b>\n\n" + _esc(text) + (f"\n\n— via @{host}" if host else "")
    with db_lock:
        rows = conn.execute("SELECT * FROM clones").fetchall()
    owners = sorted({r["owner_id"] for r in rows if r["owner_id"]})
    o_ok = o_bad = u_ok = u_bad = 0
    bot.send_message(admin_chat, f"📤 Broadcast shuru: {len(rows)} clone(s), mode <b>{mode}</b>...")
    if mode in ("owners", "both"):
        for o in owners:
            try:
                bot.send_message(o, "📣 <b>Message from Owner</b>\n\n" + _esc(text)); o_ok += 1
            except Exception:
                o_bad += 1
            time.sleep(0.05)
    if mode in ("users", "both"):
        for r in rows:
            if not r["bot_token"]:
                continue
            for uid in dict.fromkeys(_clone_users(r)):
                res = _tg_send(r["bot_token"], uid, body)
                if res == "ok":
                    u_ok += 1
                else:
                    u_bad += 1
                time.sleep(0.05)
    bot.send_message(admin_chat,
        "✅ <b>Clone broadcast done</b>\n\n"
        f"👤 Owners: <b>{o_ok}</b> sent / {o_bad} failed\n"
        f"👥 Clone bot users: <b>{u_ok}</b> sent / {u_bad} failed",
        reply_markup=admin_panel_kb())

# ── Upload policy + JSON config upload ───────────────────────────────
def _upload_policy_error(user_id, name, size):
    if user_id in admin_ids:
        return None
    low = (name or "").lower()
    kind = "json" if low.endswith(".json") else ("zip" if low.endswith((".zip", ".tar", ".tar.gz", ".tgz")) else None)
    if kind:
        pol = str(get_setting(f"upload_{kind}", "all")).strip().lower()
        if pol == "off":
            return f"❌ .{kind} upload abhi admin ne band kiya hua hai."
        if pol == "premium" and not is_premium(user_id):
            return f"💎 .{kind} upload sirf <b>Premium</b> users ke liye hai."
    try:
        mb = float(get_setting("max_upload_mb", "20"))
    except Exception:
        mb = 20.0
    if size and size > mb * 1024 * 1024:
        return f"❌ File bahut badi hai (max {mb:g} MB)."
    return None

def _handle_json_upload(message):
    uid = message.from_user.id
    files = list_user_files(uid)
    if not files:
        bot.reply_to(message, "🧾 Pehle apna bot (<b>.py / .js / .zip</b>) upload karo, phir config <b>.json</b> bhejo.")
        return
    rec = get_file_record(files[0][0])
    path = rec["path"]
    folder = path if os.path.isdir(path) else os.path.dirname(path)
    try:
        info = bot.get_file(message.document.file_id)
        data = bot.download_file(info.file_path)
        json.loads(data.decode("utf-8-sig"))
    except Exception as e:
        bot.reply_to(message, f"❌ Valid JSON nahi hai: {_esc(e)}")
        return
    name = re.sub(r"[^A-Za-z0-9._-]", "_", os.path.basename(message.document.file_name or "config.json")) or "config.json"
    with open(os.path.join(folder, name), "wb") as f:
        f.write(data)
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("Restart Bot", callback_data=f"restart:{rec['id']}"))
    bot.reply_to(message, f"✅ <b>{_esc(name)}</b> save ho gaya — project: <b>{_esc(rec['orig_name'])}</b>\n"
                          "Naya config load karne ke liye restart karo.", reply_markup=kb)

# ── Admin: Pro Tools ─────────────────────────────────────────────────
def _scan_mode_now():
    m = str(get_setting("scan_mode", "") or "").strip().lower()
    return m if m in ("lenient", "standard", "strict") else ("strict" if scan_strict_enabled() else "standard")

def _dir_size(p):
    tot = 0
    for root, _, fs in os.walk(p):
        for f in fs:
            try:
                tot += os.path.getsize(os.path.join(root, f))
            except OSError:
                pass
    return tot

def _mb(n):
    return f"{n / 1048576:.1f} MB"

def x4_menu_kb():
    def tg(label, key, default="1"):
        return InlineKeyboardButton(f"{label}: {'ON' if _flag(key, default) else 'OFF'}", callback_data=f"x4:tg:{key}")
    pj = str(get_setting("upload_json", "all")).title()
    pz = str(get_setting("upload_zip", "all")).title()
    kb = InlineKeyboardMarkup(row_width=2)
    kb.add(tg("Auto Install", "auto_install"), InlineKeyboardButton("Install Log", callback_data="x4:pip_log"))
    kb.add(InlineKeyboardButton("Scan Mode: " + _scan_mode_now().title(), callback_data="x4:scanmode"),
           InlineKeyboardButton("Scan Reports", callback_data="x_adm:scan_logs"))
    kb.add(tg("Button Colors", "ui_colors"), tg("Hide Emoji", "ui_noemoji"))
    kb.add(InlineKeyboardButton(f"JSON Upload: {pj}", callback_data="x4:cyc:upload_json"),
           InlineKeyboardButton(f"ZIP Upload: {pz}", callback_data="x4:cyc:upload_zip"))
    kb.add(InlineKeyboardButton("Max Upload MB: " + str(get_setting("max_upload_mb", "20")), callback_data="x4:maxmb"),
           InlineKeyboardButton("Pip Install (Admin)", callback_data="x4:pipadm"))
    kb.add(InlineKeyboardButton("Stop All Bots", callback_data="x4:stopall"),
           InlineKeyboardButton("Restart All Bots", callback_data="x4:restartall"))
    kb.add(InlineKeyboardButton("Top Uploaders", callback_data="x4:top"),
           InlineKeyboardButton("7-Day Uploads", callback_data="x4:week"))
    kb.add(InlineKeyboardButton("Disk and Cleanup", callback_data="x4:disk"),
           InlineKeyboardButton("Clone Health", callback_data="x4:clh"))
    kb.add(InlineKeyboardButton("Clone Bio Refresh", callback_data="x4:bio"),
           InlineKeyboardButton("Clone Broadcast", callback_data="x4:cbc"))
    kb.add(InlineKeyboardButton("Back", callback_data="admin_back"))
    return kb

def x4_menu(chat_id, message_id=None):
    host = _host_username()
    txt = ("🛠 <b>PRO TOOLS</b>\n\n"
           f"🤖 Host: <b>@{_esc(host or '-')}</b>\n"
           f"⚙️ Running files: <b>{len(processes)}</b>   🧬 Clones: <b>{len(clone_procs)}</b>\n\n"
           "Neeche se option chuno 👇")
    _edit_or_send(chat_id, message_id, txt, x4_menu_kb())

def _x4_back_kb():
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("Back", callback_data="x4:menu"))
    return kb

def _x4_maxmb_receive(message):
    if message.from_user.id not in admin_ids:
        return
    try:
        v = float((message.text or "").strip())
        assert 1 <= v <= 2000
    except Exception:
        bot.send_message(message.chat.id, "❌ 1 se 2000 ke beech number bhejo.", reply_markup=x4_menu_kb()); return
    set_setting("max_upload_mb", f"{v:g}")
    bot.send_message(message.chat.id, f"✅ Max upload size: <b>{v:g} MB</b>\n(Telegram Bot API ki apni limit 20 MB download hai.)", reply_markup=x4_menu_kb())

def _x4_pip_receive(message):
    if message.from_user.id not in admin_ids:
        return
    t = (message.text or "").strip()
    if t.lower() == "/cancel" or not t:
        bot.send_message(message.chat.id, "❌ Cancelled.", reply_markup=x4_menu_kb()); return
    specs = [s for s in (_clean_req_line(x) for x in re.split(r"[\s,]+", t) if x) if s]
    if not specs:
        bot.send_message(message.chat.id, "❌ Valid package name nahi mila.", reply_markup=x4_menu_kb()); return
    cid = message.chat.id
    def _run():
        done, failed = _pip_install_many(specs)
        bot.send_message(cid, "📦 <b>Pip result</b>\n\n✅ " + (_esc(", ".join(done)) or "-") +
                         ("\n❌ " + _esc(", ".join(failed)) if failed else ""), reply_markup=x4_menu_kb())
    bot.send_message(cid, "⏳ Install ho raha hai...")
    threading.Thread(target=_run, daemon=True).start()

@bot.callback_query_handler(func=lambda c: bool(c.data) and c.data.startswith("x4:"))
def x4_admin_callback(call):
    uid, chat_id, mid = call.from_user.id, call.message.chat.id, call.message.message_id
    if uid not in admin_ids:
        bot.answer_callback_query(call.id, "Not authorized."); return
    parts = call.data.split(":")
    act = parts[1] if len(parts) > 1 else ""
    arg = parts[2] if len(parts) > 2 else ""
    try:
        if act == "menu":
            bot.answer_callback_query(call.id); x4_menu(chat_id, mid)
        elif act == "tg":
            if arg in ("auto_install", "ui_colors", "ui_noemoji"):
                _toggle(arg, "1"); _UI_CACHE["t"] = 0.0
            bot.answer_callback_query(call.id, "Updated"); x4_menu(chat_id, mid)
        elif act == "cyc":
            if arg in ("upload_json", "upload_zip"):
                order = ["all", "premium", "off"]
                cur = str(get_setting(arg, "all")).lower()
                set_setting(arg, order[(order.index(cur) + 1) % 3] if cur in order else "all")
            bot.answer_callback_query(call.id, "Updated"); x4_menu(chat_id, mid)
        elif act == "scanmode":
            order = ["lenient", "standard", "strict"]
            nxt = order[(order.index(_scan_mode_now()) + 1) % 3]
            set_setting("scan_mode", nxt); set_setting("scan_strict", "1" if nxt == "strict" else "0")
            bot.answer_callback_query(call.id, f"Scan mode: {nxt}"); x4_menu(chat_id, mid)
        elif act == "pip_log":
            bot.answer_callback_query(call.id)
            try:
                with open(_PIP_LOG_FILE, "r", encoding="utf-8", errors="replace") as f:
                    tail = f.read()[-3200:]
            except Exception:
                tail = "Abhi koi install error nahi hai. 👍"
            _edit_or_send(chat_id, mid, "📜 <b>Install Log</b>\n\n<pre>" + _esc(tail) + "</pre>", _x4_back_kb())
        elif act == "maxmb":
            bot.answer_callback_query(call.id)
            p = bot.send_message(chat_id, f"📏 Naya max upload size (MB) bhejo. Abhi: <b>{_esc(get_setting('max_upload_mb', '20'))}</b>\n/cancel to abort")
            bot.register_next_step_handler(p, _x4_maxmb_receive)
        elif act == "pipadm":
            bot.answer_callback_query(call.id)
            p = bot.send_message(chat_id, "📦 Package name(s) bhejo (space/comma se alag), jaise <code>requests flask==3.0.0</code>\n/cancel to abort")
            bot.register_next_step_handler(p, _x4_pip_receive)
        elif act == "stopall":
            ids = list(processes.keys())
            for fid in ids:
                stop_file_process(fid)
            bot.answer_callback_query(call.id, f"Stopped {len(ids)}"); x4_menu(chat_id, mid)
        elif act == "restartall":
            ids = list(processes.keys())
            for fid in ids:
                stop_file_process(fid)
            def _go():
                for fid in ids:
                    try:
                        start_file_process(fid, chat_id, notify=False)
                    except Exception:
                        logger.exception("restart-all failed for %s", fid)
                    time.sleep(1)
            threading.Thread(target=_go, daemon=True).start()
            bot.answer_callback_query(call.id, f"Restarting {len(ids)}"); x4_menu(chat_id, mid)
        elif act == "top":
            bot.answer_callback_query(call.id)
            with db_lock:
                rows = conn.execute("SELECT user_id, MAX(username) u, COUNT(*) c FROM files GROUP BY user_id ORDER BY c DESC LIMIT 10").fetchall()
            body = "\n".join(f"{i}. <code>{r['user_id']}</code> @{_esc(r['u'] or '-')} — <b>{r['c']}</b> files" for i, r in enumerate(rows, 1)) or "Koi data nahi."
            _edit_or_send(chat_id, mid, "🏆 <b>Top Uploaders</b>\n\n" + body, _x4_back_kb())
        elif act == "week":
            bot.answer_callback_query(call.id)
            since = (datetime.utcnow() - timedelta(days=6)).strftime("%Y-%m-%d")
            with db_lock:
                rows = conn.execute("SELECT substr(uploaded_at,1,10) d, COUNT(*) c FROM files WHERE uploaded_at>=? GROUP BY d ORDER BY d", (since,)).fetchall()
            mx = max([r["c"] for r in rows] or [1])
            body = "\n".join(f"<code>{r['d']}</code> {'█' * max(1, round(10 * r['c'] / mx))} {r['c']}" for r in rows) or "Pichhle 7 din me koi upload nahi."
            _edit_or_send(chat_id, mid, "📈 <b>Uploads — last 7 days</b>\n\n" + body, _x4_back_kb())
        elif act == "disk":
            bot.answer_callback_query(call.id)
            du = shutil.disk_usage(BASE_DIR)
            txt = ("💽 <b>Disk</b>\n\n"
                   f"Total: <b>{_mb(du.total)}</b>   Free: <b>{_mb(du.free)}</b>\n"
                   f"Uploads: <b>{_mb(_dir_size(UPLOADS_DIR))}</b>\nLogs: <b>{_mb(_dir_size(LOGS_DIR))}</b>\n"
                   f"Temp: <b>{_mb(_dir_size(TEMP_DIR))}</b>\nClones: <b>{_mb(_dir_size(CLONES_DIR))}</b>")
            kb = InlineKeyboardMarkup()
            kb.add(InlineKeyboardButton("Clean Old Logs and Temp", callback_data="x4:clean"))
            kb.add(InlineKeyboardButton("Back", callback_data="x4:menu"))
            _edit_or_send(chat_id, mid, txt, kb)
        elif act == "clean":
            freed, now = 0, time.time()
            for d, age in ((LOGS_DIR, 7 * 86400), (TEMP_DIR, 86400)):
                for root, _, fs in os.walk(d):
                    for f in fs:
                        fp = os.path.join(root, f)
                        try:
                            if f != "pip_install.log" and now - os.path.getmtime(fp) > age:
                                freed += os.path.getsize(fp); os.remove(fp)
                        except OSError:
                            pass
            bot.answer_callback_query(call.id, f"Freed {_mb(freed)}")
            _edit_or_send(chat_id, mid, f"🧹 Cleanup done — <b>{_mb(freed)}</b> free hua.", _x4_back_kb())
        elif act == "clh":
            bot.answer_callback_query(call.id)
            with db_lock:
                rows = conn.execute("SELECT * FROM clones ORDER BY id DESC LIMIT 25").fetchall()
            lines = []
            for r in rows:
                n = len(_clone_users(r))
                lines.append(f"{'🟢' if r['status'] == 'Running' else '🔴'} @{_esc(r['bot_username'] or '-')} (#{r['id']}) — {r['status']} — 👥 {n}")
            _edit_or_send(chat_id, mid, "🧬 <b>Clone Health</b>\n\n" + ("\n".join(lines) or "Abhi koi clone nahi."), _x4_back_kb())
        elif act == "bio":
            bot.answer_callback_query(call.id, "Bio update ho raha hai...")
            def _all():
                with db_lock:
                    toks = [(r[0], r[1]) for r in conn.execute("SELECT bot_token, bot_username FROM clones WHERE bot_token IS NOT NULL").fetchall()]
                ok = sum(1 for t, _ in toks if apply_clone_bio(t))
                bot.send_message(chat_id, f"✅ Bio updated: <b>{ok}/{len(toks)}</b> clone bots — <i>Powered by @{_esc(_host_username())}</i>", reply_markup=x4_menu_kb())
            threading.Thread(target=_all, daemon=True).start()
        elif act == "cbc":
            bot.answer_callback_query(call.id)
            kb = InlineKeyboardMarkup(row_width=1)
            kb.add(InlineKeyboardButton("Clone Owners Only", callback_data="x4:cbcm:owners"),
                   InlineKeyboardButton("Clone Bot Users Only", callback_data="x4:cbcm:users"),
                   InlineKeyboardButton("Owners and Users (Both)", callback_data="x4:cbcm:both"),
                   InlineKeyboardButton("Back", callback_data="x4:menu"))
            _edit_or_send(chat_id, mid, "📣 <b>Clone Broadcast</b>\n\nKise bhejna hai?\n"
                          "• <b>Owners</b> — clone banane wale (host bot se)\n"
                          "• <b>Users</b> — har clone bot ke apne users (us clone bot ke through)", kb)
        elif act == "cbcm":
            bot.answer_callback_query(call.id)
            _cbc_mode[uid] = arg if arg in ("owners", "users", "both") else "both"
            p = bot.send_message(chat_id, "✍️ Ab wo message bhejo jo broadcast karna hai.\n/cancel to abort")
            bot.register_next_step_handler(p, _clone_bc_receive)
        else:
            bot.answer_callback_query(call.id)
    except Exception as e:
        logger.exception("x4 callback error")
        try:
            bot.answer_callback_query(call.id, "Error: " + str(e)[:150])
        except Exception:
            pass

# ── User: My Tools ───────────────────────────────────────────────────
def x4u_menu_kb():
    kb = InlineKeyboardMarkup(row_width=2)
    kb.add(InlineKeyboardButton("My Dashboard", callback_data="x4u:dash"),
           InlineKeyboardButton("Fix Dependencies", callback_data="x4u:fix"))
    kb.add(InlineKeyboardButton("Restart All", callback_data="x4u:restart"),
           InlineKeyboardButton("Stop All", callback_data="x4u:stop"))
    kb.add(InlineKeyboardButton("Upload JSON Config", callback_data="x4u:json"))
    kb.add(InlineKeyboardButton("Back", callback_data="back_to_main"))
    return kb

@bot.message_handler(func=lambda m: m.text == "🧰 My Tools")
def x4u_tools_handler(message):
    if not force_join_gate(message.chat.id, message.from_user.id):
        return
    bot.send_message(message.chat.id, "🧰 <b>MY TOOLS</b>\n\nApne bots ko ek jagah se control karo 👇", reply_markup=x4u_menu_kb())

def _x4u_project_dir(rec):
    p = rec["path"]
    return p if os.path.isdir(p) else os.path.dirname(p)

@bot.callback_query_handler(func=lambda c: bool(c.data) and c.data.startswith("x4u:"))
def x4u_callback(call):
    uid, chat_id, mid = call.from_user.id, call.message.chat.id, call.message.message_id
    act = call.data.split(":")[1] if ":" in call.data else ""
    try:
        files = list_user_files(uid)
        if act == "dash":
            running = [f for f in files if f[5] == "Running"]
            lim = effective_user_max_files(uid)
            lim_t = "Unlimited" if lim == float("inf") else str(lim)
            lines = "\n".join(f"{'🟢' if f[5] == 'Running' else '🔴'} {_esc(f[2])}" for f in files[:15]) or "Koi file nahi."
            txt = ("📊 <b>MY DASHBOARD</b>\n\n"
                   f"👤 Plan: <b>{'Premium' if is_premium(uid) else 'Free'}</b>\n"
                   f"📁 Files: <b>{len(files)}/{lim_t}</b>\n🟢 Running: <b>{len(running)}</b>\n\n" + lines)
            bot.answer_callback_query(call.id); _edit_or_send(chat_id, mid, txt, x4u_menu_kb())
        elif act == "stop":
            n = 0
            for f in files:
                if f[5] == "Running":
                    stop_file_process(f[0]); n += 1
            bot.answer_callback_query(call.id, f"{n} bot stopped")
        elif act == "restart":
            ids = [f[0] for f in files if f[5] == "Running"]
            for fid in ids:
                stop_file_process(fid)
            def _go():
                for fid in ids:
                    try:
                        start_file_process(fid, chat_id, notify=False)
                    except Exception:
                        logger.exception("user restart-all failed")
            threading.Thread(target=_go, daemon=True).start()
            bot.answer_callback_query(call.id, f"{len(ids)} bot restart ho rahe hain")
        elif act == "fix":
            bot.answer_callback_query(call.id, "Packages check ho rahe hain...")
            def _fix():
                done_n = fail_n = 0
                for f in files:
                    rec = get_file_record(f[0])
                    if not rec or f[4] not in ("python",):
                        continue
                    d = _x4u_project_dir(rec)
                    req = os.path.join(d, "requirements.txt")
                    if os.path.exists(req):
                        ok, _ = install_requirements_from_file(req, chat_id, rec["orig_name"])
                        fail_n += 0 if ok else 1
                    main = find_main_file(d) if os.path.isdir(rec["path"]) else rec["path"]
                    ok, _ = install_missing_imports(extract_project_imports(d, main), chat_id, rec["orig_name"], local_dir=d)
                    done_n += 1 if ok else 0
                    fail_n += 0 if ok else 1
                bot.send_message(chat_id, f"🔧 <b>Dependencies check complete</b>\n\n✅ OK: <b>{done_n}</b>   ⚠️ Issues: <b>{fail_n}</b>\n"
                                          "Ab bot ko Restart karo.", reply_markup=x4u_menu_kb())
            threading.Thread(target=_fix, daemon=True).start()
        elif act == "json":
            bot.answer_callback_query(call.id)
            bot.send_message(chat_id, "🧾 Apni <b>.json</b> config file seedha yahan bhej do — wo aapke latest project me save ho jayegi.")
        else:
            bot.answer_callback_query(call.id)
    except Exception as e:
        logger.exception("x4u callback error")
        try:
            bot.answer_callback_query(call.id, "Error: " + str(e)[:150])
        except Exception:
            pass

# ═════════════════════ END OF EXTENSIONS v4 ═════════════════════


# ── User Callbacks ────────────────────────────────────────
@bot.callback_query_handler(func=lambda c: True)
def user_callback_handler(call):
    data, chat_id, user_id = call.data, call.message.chat.id, call.from_user.id
    if user_id != ADMIN_ID:
        cur = conn.cursor(); cur.execute("SELECT blocked FROM users WHERE user_id=?", (user_id,))
        row = cur.fetchone()
        if row and row[0]:
            bot.answer_callback_query(call.id, "🚫 You are blocked by Admin.")
            return

    if user_id not in admin_ids and data != "back_to_main" and not force_join_gate(chat_id, user_id):
        bot.answer_callback_query(call.id)
        return

    if data.startswith(("clone_gateway:", "clonecancel:")):
        bot.answer_callback_query(call.id, "Clone ab FREE hai (refer se). Payment ki zaroorat nahi.", show_alert=True)
        return

    if data == "back_to_files":
        try: bot.delete_message(chat_id, call.message.message_id)
        except: pass
        send_files_list(chat_id, user_id); return

    if data == "back_to_main":
        try: bot.delete_message(chat_id, call.message.message_id)
        except: pass
        bot.send_message(chat_id, "🏠 <b>Main Menu</b>", reply_markup=main_menu_kb())
        return

    try:
        if data.startswith("manage:"):
            show_file_management(chat_id, int(data.split(":")[1]), user_id, call.message.message_id)

        elif data.startswith("start:"):
            bot.answer_callback_query(call.id, "Starting...")
            start_file_process(int(data.split(":")[1]), chat_id, notify=True)
            show_file_management(chat_id, int(data.split(":")[1]), user_id, call.message.message_id)

        elif data.startswith("stop:"):
            bot.answer_callback_query(call.id, "Stopping...")
            stop_file_process(int(data.split(":")[1]))
            bot.send_message(chat_id, "⏹ Process stopped")
            time.sleep(1)
            show_file_management(chat_id, int(data.split(":")[1]), user_id, call.message.message_id)

        elif data.startswith("restart:"):
            bot.answer_callback_query(call.id, "Restarting...")
            fid = int(data.split(":")[1])
            stop_file_process(fid)
            threading.Thread(
                target=start_file_process,
                args=(fid, chat_id),
                kwargs={"notify": True},
                daemon=True
            ).start()
            show_file_management(chat_id, fid, user_id, call.message.message_id)

        elif data.startswith("delete:"):
            bot.answer_callback_query(call.id, "Deleting...")
            fid = int(data.split(":")[1])
            rec = get_file_record(fid)
            if rec:
                # Stop first so the hosted project cannot recreate/use its DB while deleting.
                stop_file_process(fid)
                removed_disk, removed_db = _delete_project_storage(rec)
                with db_lock:
                    conn.execute("DELETE FROM runs WHERE file_id=?", (fid,))
                    conn.execute("DELETE FROM files WHERE id=?", (fid,))
                    conn.commit()
            bot.send_message(
                chat_id,
                "🗑 <b>Project permanently deleted.</b>\n\n"
                "📁 Project files: <b>Deleted</b>\n"
                "🗄️ Project database + SQLite side-files: <b>Deleted</b>\n"
                "♻️ Next upload will start with a <b>fresh database</b>."
            )
            send_files_list(chat_id, user_id)

        elif data.startswith("logs:"):
            bot.answer_callback_query(call.id, "Fetching logs...")
            fid  = int(data.split(":")[1])
            logs = get_file_logs(fid)
            rec  = get_file_record(fid)
            name = rec["orig_name"] if rec else "Unknown"
            if len(logs) > 4000: logs = "... (truncated)\n" + logs[-4000:]
            bot.send_message(chat_id, f"📄 <b>Logs: {html_lib.escape(name)}</b>\n\n<pre>{html_lib.escape(logs)}</pre>")

        elif data.startswith("change_main_file:"):
            fid = int(data.split(":")[1])
            rec = get_file_record(fid)
            if not rec:
                bot.answer_callback_query(call.id, "❌ File not found.")
                return
            if rec["user_id"] != user_id:
                bot.answer_callback_query(call.id, "❌ Access denied.")
                return

            bot.answer_callback_query(call.id, "✏️ Change File Name")
            msg = bot.send_message(
                chat_id,
                "✏️ <b>Change Main File Name</b>\n\n"
                f"📄 Current name: <b>{html_lib.escape(rec['orig_name'] or 'Unnamed')}</b>\n\n"
                "Send the new name you want to show in 📁 My Files.\n"
                "Example: <code>MyBot</code>\n\n"
                "⚠️ This only changes the name shown in the bot; your actual uploaded file remains unchanged.\n"
                "/cancel to abort."
            )
            bot.register_next_step_handler(msg, change_main_file_name_receive, fid)

        elif data.startswith("upload_db:"):
            fid = int(data.split(":")[1])
            rec = get_file_record(fid)
            if not rec:
                bot.answer_callback_query(call.id, "❌ File not found.")
                return
            if rec["user_id"] != user_id:
                bot.answer_callback_query(call.id, "❌ Access denied.")
                return
            bot.answer_callback_query(call.id, "📤 Send your .db file")
            msg = bot.send_message(
                chat_id,
                "🗄️ <b>Upload .db file</b>\n\n"
                f"📁 For: <b>{html_lib.escape(rec['orig_name'])}</b>\n\n"
                "Ab <b>.db</b> file bhejo.\n"
                "Database selected file ke folder me attach ho jayega aur bot usi .db ko use karega."
            )
            bot.register_next_step_handler(msg, upload_db_received, fid)

        elif data.startswith("download_db:"):
            bot.answer_callback_query(call.id, "Preparing .db...")
            fid = int(data.split(":")[1])
            rec = get_file_record(fid)
            if not rec:
                bot.send_message(chat_id, "❌ File not found."); return
            if rec["user_id"] != user_id:
                bot.send_message(chat_id, "❌ Access denied."); return

            # Use the exact attached DB. For older projects, safely recover
            # the DB only when its association is deterministic.
            db_file = _resolve_legacy_db_for_record(rec)
            if db_file:
                _attach_resolved_db(rec, db_file)

            if not db_file:
                bot.send_message(
                    chat_id,
                    "❌ Is project ke saath .db file attach nahi mili.\n\n"
                    "Agar is project ke folder me .db hai, ek baar 🗄️ Upload .db "
                    "se wahi DB re-attach kar do."
                )
                return

            try:
                with open(db_file, "rb") as df:
                    bot.send_document(
                        chat_id, df,
                        caption=(
                            f"🗄️ <b>Project Database</b>\n\n"
                            f"📁 Project: <b>{html_lib.escape(rec['orig_name'])}</b>\n"
                            f"🗄️ Database: <b>{html_lib.escape(os.path.basename(db_file))}</b>"
                        )
                    )
            except Exception as e:
                logger.error(f"DB download error: {e}")
                bot.send_message(chat_id, f"❌ .db download failed: {html_lib.escape(str(e))}")

        elif data.startswith("download:"):
            bot.answer_callback_query(call.id, "Preparing...")
            fid = int(data.split(":")[1])
            rec = get_file_record(fid)
            if not rec: bot.send_message(chat_id, "❌ File not found."); return
            if user_id not in (rec["user_id"], ADMIN_ID):
                bot.send_message(chat_id, "❌ Access denied."); return
            fp = rec["path"]
            if os.path.isdir(fp):
                zp = os.path.join(TEMP_DIR, f"dl_{fid}_{user_id}.zip")
                shutil.make_archive(zp.replace('.zip',''), 'zip', fp)
                with open(zp,'rb') as f: bot.send_document(chat_id, f)
                os.remove(zp)
            elif os.path.exists(fp):
                with open(fp,'rb') as f: bot.send_document(chat_id, f)
            else:
                bot.send_message(chat_id, "❌ File not found on disk.")

    except Exception as e:
        bot.answer_callback_query(call.id, "Error processing request")
        logger.error(f"Callback error: {e}")

def change_main_file_name_receive(message, file_id):
    """Allow the file owner to change the display name shown in My Files."""
    user_id = message.from_user.id
    rec = get_file_record(file_id)

    if not rec:
        bot.reply_to(message, "❌ File not found.")
        return
    if rec["user_id"] != user_id:
        bot.reply_to(message, "❌ Access denied.")
        return

    name = (message.text or "").strip()
    if name.lower() == "/cancel":
        bot.send_message(message.chat.id, "❌ Name change cancelled.")
        show_file_management(message.chat.id, file_id, user_id)
        return
    if not name:
        msg = bot.send_message(message.chat.id, "❌ Name cannot be empty. Send a new name or /cancel.")
        bot.register_next_step_handler(msg, change_main_file_name_receive, file_id)
        return
    if len(name) > 80:
        msg = bot.send_message(message.chat.id, "❌ Name is too long. Maximum 80 characters. Send again or /cancel.")
        bot.register_next_step_handler(msg, change_main_file_name_receive, file_id)
        return
    if any(ord(c) < 32 for c in name):
        msg = bot.send_message(message.chat.id, "❌ Invalid name. Please use a normal file/project name.")
        bot.register_next_step_handler(msg, change_main_file_name_receive, file_id)
        return

    try:
        with db_lock:
            conn.execute("UPDATE files SET orig_name=? WHERE id=? AND user_id=?", (name, file_id, user_id))
            conn.commit()
        log_activity(user_id, "change_main_file_name", f"file={file_id},name={name}")
        bot.send_message(
            message.chat.id,
            f"✅ <b>Main File Name Changed!</b>\n\n"
            f"📄 New name: <b>{html_lib.escape(name)}</b>\n"
            "This new name will now appear in 📁 My Files."
        )
        show_file_management(message.chat.id, file_id, user_id)
    except Exception as e:
        logger.error(f"Change file name error for file {file_id}: {e}")
        bot.reply_to(message, f"❌ Name change failed: {html_lib.escape(str(e))}")


def send_files_list(chat_id, user_id):
    files = list_user_files(user_id)
    kb = InlineKeyboardMarkup()
    if not files:
        kb.add(InlineKeyboardButton("⬅️ Back Menu", callback_data="back_to_main"))
        bot.send_message(chat_id, "📁 <b>Your Files</b>\n\nNo files uploaded yet.", reply_markup=kb)
        return
    for fid, fname, orig, uploaded, ftype, status, pid in files:
        emoji = "🟢" if status == "Running" else "🔴"
        kb.add(InlineKeyboardButton(f"{emoji} {orig} ({ftype})", callback_data=f"manage:{fid}"))
    kb.add(InlineKeyboardButton("⬅️ Back Menu", callback_data="back_to_main"))
    bot.send_message(chat_id, "📁 <b>Your Files</b>\n\nClick a file to manage it:", reply_markup=kb)

def show_file_management(chat_id, file_id, user_id, message_id=None):
    rec = get_file_record(file_id)
    if not rec: bot.send_message(chat_id, "❌ File not found"); return
    if rec["user_id"] != user_id: bot.send_message(chat_id, "❌ Access denied"); return
    running = is_file_running(file_id)
    text = f"""
⚙️ <b>File Management</b>

📁 File: {html_lib.escape(rec['orig_name'])}
📊 Type: {rec['file_type']}
📈 Status: {"🟢 Running" if running else "🔴 Stopped"}{"" if not rec['pid'] else chr(10)+"PID: " + str(rec['pid'])}
⏰ Uploaded: {rec['uploaded_at'][:16]}
    """
    _edit_or_send(chat_id, message_id, text, file_actions_kb(file_id, running))

# ── Menu Handlers ─────────────────────────────────────────
@bot.message_handler(func=lambda m: m.text == "📖 How To Use Bot")
def how_to_use_handler(message):
    link = how_to_use_link()
    kb = InlineKeyboardMarkup()
    if link:
        kb.add(InlineKeyboardButton("📖 How To Use Bot", url=link))
    kb.add(InlineKeyboardButton("⬅️ Back Menu", callback_data="back_to_main"))
    bot.send_message(
        message.chat.id,
        "📖 <b>How To Use Bot</b>\n\n"
        "1️⃣ Upload your Python/JS file.\n"
        "2️⃣ Open 📁 My Files.\n"
        "3️⃣ Select your file and use Start, Stop, Restart or Logs.\n"
        "4️⃣ For a detailed guide, tap the button below.",
        reply_markup=kb
    )

@bot.message_handler(func=lambda m: m.text == "📢 Updates Channel")
def updates_handler(message):
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("🚀 Join Updates Channel", url=CHANNEL_URL))
    bot.send_message(
        message.chat.id,
        "📢 <b>" + html_lib.escape(CREDIT_HANDLE) + "</b>\n"
        "📢 <b>Updates Channel</b>\n\n"
        "📣 Stay in the loop!\n\n"
        "Get notified about:\n"
        "› 🆕 <b>New features &amp; updates</b>\n"
        "› 🐛 <b>Bug fixes &amp; patches</b>\n"
        "› 📢 <b>Important announcements</b>\n\n"
        "👇 <b>Hit the button to join now!</b>",
        reply_markup=kb, parse_mode="HTML"
    )

@bot.message_handler(func=lambda m: bool(m.text) and m.text.startswith("🧬 Clone Bot"))
def clone_bot_handler(message):
    if not force_join_gate(message.chat.id, message.from_user.id):
        return
    clone_menu(message.chat.id, message.from_user)

@bot.message_handler(func=lambda m: m.text == "📞 Contact Owner")
def contact_handler(message):
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("💬 Chat with Owner", url=(f"https://t.me/{OWNER_USERNAME}" if OWNER_USERNAME else CHANNEL_URL)))
    bot.send_message(
        message.chat.id,
        "📞 <b>" + html_lib.escape(CREDIT_HANDLE) + "</b>\n"
        "📞 <b>Contact Owner</b>\n\n"
        "Have a question, issue, or suggestion?\n"
        "The owner is ready to help you! 👇",
        reply_markup=kb, parse_mode="HTML"
    )

@bot.message_handler(func=lambda m: m.text == "⚡ Bot Speed")
def speed_handler(message):
    started = time.perf_counter()
    try:
        sent = bot.send_message(message.chat.id, "⚡ <b>Checking original bot speed...</b>")
        elapsed_ms = (time.perf_counter() - started) * 1000
        cpu, mem, cnt = get_system_load()
        bot.edit_message_text(
            "⚡ <b>BOT SPEED</b>\n\n"
            f"🚀 Response: <b>{elapsed_ms:.2f} ms</b>\n"
            "🟢 Status: <b>ONLINE</b>\n"
            "⚙️ System: <b>ORIGINAL</b>\n"
            f"💻 CPU: <b>{cpu:.1f}%</b>\n"
            f"💾 RAM: <b>{mem:.1f}%</b>\n"
            f"🖥️ Processes: <b>{cnt}/{MAX_RUNNING_PROCESSES}</b>",
            chat_id=message.chat.id, message_id=sent.message_id
        )
    except Exception:
        logger.exception("Bot Speed handler error")
        try:
            bot.send_message(message.chat.id, "⚠️ <b>Speed check failed.</b>\n\nPlease try again.")
        except Exception:
            pass

@bot.message_handler(func=lambda m: m.text == "💎 Premium")
def premium_menu_handler(message):
    if not premium_button_enabled():
        bot.send_message(message.chat.id, "🚫 <b>Premium is currently disabled by Admin.</b>")
        return
    premium_screen(message.chat.id,message.from_user.id)

@bot.message_handler(func=lambda m: m.text == "📊 Statistics")
def stats_handler(message):
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM users"); uc = cur.fetchone()[0] or 0
    cur.execute("SELECT COUNT(*) FROM files");                fc = cur.fetchone()[0] or 0
    cur.execute("SELECT COUNT(*) FROM files WHERE status='Running'"); rc = cur.fetchone()[0] or 0
    cpu, mem, _ = get_system_load()
    bot.send_message(message.chat.id, f"""
📊 <b>Bot Statistics</b>

👥 Total Users: {uc}
📁 Total Files: {fc}
🚀 Running Files: {rc}
⚡ CPU Usage: {cpu:.1f}%
💾 Memory Usage: {mem:.1f}%
    """)

@bot.message_handler(func=lambda m: m.text == "📁 My Files")
def my_files_handler(message):
    if not force_join_gate(message.chat.id, message.from_user.id):
        return
    send_files_list(message.chat.id, message.from_user.id)

@bot.message_handler(func=lambda m: m.text == "📥 Download .db")
def download_db_menu_handler(message):
    _send_user_db_project_menu(message.chat.id, message.from_user.id)

pending_upload_tokens = {}

def _upload_flow_cancel(message):
    t = (message.text or "").strip()
    if t.startswith("/") and t.lower() != "/skip":
        pending_upload_names.pop(message.from_user.id, None)
        pending_upload_tokens.pop(message.from_user.id, None)
        bot.send_message(message.chat.id, "❌ Upload cancelled.", reply_markup=main_menu_kb())
        return True
    return False

@bot.message_handler(func=lambda m: m.text == "📤 Upload File")
def upload_handler(message):
    user_id = message.from_user.id
    if not force_join_gate(message.chat.id, user_id):
        return
    user_max = effective_user_max_files(user_id)
    current_file_count = len(list_user_files(user_id))
    if current_file_count >= user_max:
        limit_text = str(user_max) if user_max != float("inf") else "Unlimited"
        bot.send_message(message.chat.id, f"⚠️ File limit reached ({current_file_count}/{limit_text}). Delete files first.")
        return
    pending_upload_names.pop(user_id, None)
    pending_upload_tokens.pop(user_id, None)
    prompt = bot.send_message(message.chat.id,
        "📤 <b>Upload Your Project</b>\n\n"
        "Bas file bhejo — baaki sab automatic:\n"
        "• 🛡 Security scan\n• 📦 Packages auto-install\n• 🚀 Seedha run\n\n"
        "🐍 <b>.py</b>  •  🟨 <b>.js</b>  •  📦 <b>.zip</b>  •  🧾 <b>.json</b> (config)\n\n"
        "Token ki zaroorat nahi — agar file me apna token hai to wahi use hoga. "
        "Baad me 📁 My Files → 🔑 Change Token se bhi set kar sakte ho.\n\n"
        "/cancel to abort.")
    bot.register_next_step_handler(prompt, document_handler)

def receive_project_name(message):
    """Step 1: project name -> Step 2: bot token -> Step 3: file."""
    if _upload_flow_cancel(message):
        return
    name = (message.text or "").strip()
    if not name:
        bot.send_message(message.chat.id, "❌ Project name cannot be empty. Please enter a name or /cancel.")
        bot.register_next_step_handler(message, receive_project_name)
        return
    if len(name) > 80:
        bot.send_message(message.chat.id, "❌ Project name is too long (maximum 80 characters). Please try again.")
        bot.register_next_step_handler(message, receive_project_name)
        return
    if any(ord(c) < 32 for c in name):
        bot.send_message(message.chat.id, "❌ Invalid project name. Please enter a normal name or /cancel.")
        bot.register_next_step_handler(message, receive_project_name)
        return

    pending_upload_names[message.from_user.id] = name
    prompt = bot.send_message(message.chat.id,
        f"✅ Project: <b>{html_lib.escape(name)}</b>\n\n"
        "🔑✨ <b>Step 2/3 — Bot Token</b>\n\n"
        "Apne bot ka <b>Bot Token</b> bhejo (@BotFather se).\n"
        "🔐 Token bhejte hi message delete ho jayega.\n"
        "⚙️ Hum ise file me khud set kar denge, taaki <b>aapka hi bot</b> run ho.\n\n"
        "Agar file bot nahi hai to /skip bhejo.  |  /cancel to abort."
    )
    bot.register_next_step_handler(prompt, receive_project_token)

def receive_project_token(message):
    uid = message.from_user.id
    if _upload_flow_cancel(message):
        return
    t = (message.text or "").strip()
    if t.lower() == "/skip":
        pending_upload_tokens.pop(uid, None)
        info = "⏭ Token skip kiya."
    else:
        try:
            bot.delete_message(message.chat.id, message.message_id)
        except Exception:
            pass
        err, uname = _token_error_text(t)
        if err:
            p = bot.send_message(message.chat.id, err + "\n\nDobara token bhejo, /skip ya /cancel.")
            bot.register_next_step_handler(p, receive_project_token)
            return
        pending_upload_tokens[uid] = t
        info = "✅ Token accept hua" + (f" — <b>@{html_lib.escape(uname)}</b>" if uname else "")
    prompt = bot.send_message(message.chat.id,
        f"{info}\n\n📤✨ <b>Step 3/3 — File Upload</b>\n\n"
        "Apna sahi File Upload Karo 👇👇\n"
        "🐍 <b>.py</b> — Python\n"
        "🟨 <b>.js</b> — JavaScript\n"
        "📦 <b>.zip</b> — Project ZIP\n\n"
        "🛡 Upload ke baad file ka security check hoga, phir bot run hoga."
    )
    bot.register_next_step_handler(prompt, document_handler)

def _db_upload_target_for_record(rec, uploaded_name):
    """Return the database path the hosted project should actually use.

    Prefer the DB already associated with the project, then the DB resolver
    (which understands DB names referenced by the project's source). This is
    important for plain .py/.js uploads that share one user directory: the
    uploaded filename must NOT silently become a second DB that the hosted
    script never opens.
    """
    saved = rec["db_path"] if "db_path" in rec.keys() else None
    if saved and str(saved).lower().endswith(".db"):
        # Keep the established path even when the old DB has temporarily
        # disappeared; the new upload should restore that exact DB filename.
        return os.path.abspath(str(saved))

    resolved = _resolve_legacy_db_for_record(rec)
    if resolved:
        return os.path.abspath(resolved)

    fp = str(rec["path"] or "")
    target_dir = fp if os.path.isdir(fp) else os.path.dirname(fp)
    target_dir = target_dir or BASE_DIR
    return os.path.abspath(os.path.join(target_dir, os.path.basename(uploaded_name)))


def upload_db_received(message, file_id):
    """Replace the selected hosted project's active .db, not create a new unused DB."""
    user = message.from_user
    user_id = user.id
    rec = get_file_record(file_id)

    if not rec:
        bot.reply_to(message, "❌ File not found.")
        return
    if rec["user_id"] != user_id:
        bot.reply_to(message, "❌ Access denied.")
        return
    if not message.document or not (message.document.file_name or "").lower().endswith(".db"):
        bot.reply_to(message, "❌ Sirf <b>.db</b> file upload karo.")
        return

    try:
        info = bot.get_file(message.document.file_id)
        data = bot.download_file(info.file_path)
        uploaded_name = os.path.basename(message.document.file_name)

        # Resolve BEFORE replacing anything. For example, if the hosted code
        # uses sqlite3.connect("bot.db") and the user uploads fresh.db, the
        # fresh data is written to bot.db so the running project actually uses it.
        db_path = _db_upload_target_for_record(rec, uploaded_name)
        target_dir = os.path.dirname(db_path)
        os.makedirs(target_dir, exist_ok=True)

        was_running = is_file_running(file_id)
        if was_running:
            stop_file_process(file_id)
            # Do not replace the DB while the old process can still be using it.
            deadline = time.time() + 10
            while is_file_running(file_id) and time.time() < deadline:
                time.sleep(0.1)
            if is_file_running(file_id):
                raise RuntimeError("Could not stop the hosted bot before replacing its database")

        # Atomic replacement: if writing fails, the previous DB remains intact.
        tmp_path = os.path.join(
            target_dir,
            f".db_upload_{file_id}_{int(time.time()*1000)}.tmp"
        )
        try:
            with open(tmp_path, "wb") as f:
                f.write(data)
            os.replace(tmp_path, db_path)
        finally:
            try:
                if os.path.exists(tmp_path):
                    os.remove(tmp_path)
            except OSError:
                pass

        with db_lock:
            conn.execute("UPDATE files SET db_path=? WHERE id=?", (db_path, file_id))
            conn.commit()

        if was_running:
            threading.Thread(
                target=_restart_file_after_db_upload,
                args=(file_id, user_id),
                daemon=True
            ).start()
            status_msg = "\n\n🔄 <b>Bot restart ho raha hai</b> — new database ab isi hosted project me use hogi."
        else:
            status_msg = "\n\n▶️ <b>New database attached.</b> Start/Restart karo; bot isi DB ko use karega."

        bot.reply_to(
            message,
            f"✅ <b>.db uploaded successfully!</b>\n\n"
            f"📄 Project: <b>{html_lib.escape(rec['orig_name'])}</b>\n"
            f"🗄️ Active Database: <b>{html_lib.escape(os.path.basename(db_path))}</b>\n"
            f"🔁 Uploaded File: <b>{html_lib.escape(uploaded_name)}</b>"
            f"{status_msg}"
        )
    except Exception as e:
        logger.exception("DB upload error for file %s", file_id)
        bot.reply_to(message, f"❌ .db upload failed: {html_lib.escape(str(e))}")

def _restart_file_after_db_upload(file_id, chat_id):
    """Restart a hosted process without blocking the Telegram update handler."""
    try:
        stop_file_process(file_id)
        start_file_process(file_id, chat_id, notify=True)
    except Exception:
        logger.exception("Background DB restart failed for file %s", file_id)


@bot.message_handler(content_types=['document'])
def document_handler(message):
    user    = message.from_user
    user_id = user.id
    if not message.document:
        if _upload_flow_cancel(message):
            return
        bot.send_message(message.chat.id, "📎 Ab <b>.py / .js / .zip</b> file bhejo (ya /cancel).")
        bot.register_next_step_handler(message, document_handler)
        return
    if not force_join_gate(message.chat.id, user_id):
        return
    if user_id != ADMIN_ID and maintenance_enabled():
        bot.reply_to(message, "🛠️ <b>Maintenance Mode</b>\n\nBot is temporarily under maintenance. Please try again later.")
        return
    if user_id != ADMIN_ID:
        cur = conn.cursor(); cur.execute("SELECT blocked FROM users WHERE user_id=?", (user_id,))
        row = cur.fetchone()
        if row and row[0]:
            bot.reply_to(message, "🚫 <b>You are blocked by Admin.</b>")
            return
    user_max = effective_user_max_files(user_id)
    current_file_count = len(list_user_files(user_id))
    if current_file_count >= user_max:
        limit_text = str(user_max) if user_max != float("inf") else "Unlimited"
        bot.reply_to(message, f"⚠️ File limit reached ({current_file_count}/{limit_text}). Delete files first.")
        return
    orig_name = message.document.file_name or "unknown"
    file_type = get_file_type(orig_name)
    _perr = _upload_policy_error(user_id, orig_name, getattr(message.document, "file_size", 0) or 0)
    if _perr:
        bot.reply_to(message, _perr)
        return
    if orig_name.lower().endswith(".json"):
        _handle_json_upload(message)
        return

    # IMPORTANT: During a normal project upload, ONLY .py, .js and .zip are
    # accepted. Reject everything else BEFORE saving it or creating a DB
    # record, so a wrong file can never appear in My Files.
    allowed_upload_types = {"python", "javascript", "zip"}
    if file_type not in allowed_upload_types:
        bot.reply_to(
            message,
            "❌ <b>Wrong file type!</b>\n\n"
            "Is upload ke liye sirf ye files allowed hain:\n"
            "🐍 <b>.py</b> — Python\n"
            "🟨 <b>.js</b> — JavaScript\n"
            "📦 <b>.zip</b> — Project ZIP\n\n"
            "⚠️ Ye file <b>save nahi hui</b> aur <b>📁 My Files</b> me nahi dikhegi.\n\n"
            "👉 Ab sahi <b>.py</b>, <b>.js</b> ya <b>.zip</b> file bhejo.\n"
            "❌ <i>/cancel</i> se upload cancel kar sakte ho."
        )
        # Keep the same project-name upload flow alive; do NOT consume the
        # pending project name until a valid file is received.
        bot.register_next_step_handler(message, document_handler)
        return

    try:
        info  = bot.get_file(message.document.file_id)
        data  = bot.download_file(info.file_path)
    except Exception as e:
        bot.reply_to(message, f"❌ Download failed: {e}"); return

    # Use the custom project name in My Files/control panel when supplied.
    project_name = pending_upload_names.pop(user_id, None)
    user_bot_token = pending_upload_tokens.pop(user_id, None)
    file_sha = hashlib.sha256(data).hexdigest()
    display_name = project_name or orig_name
    user_dir  = os.path.join(UPLOADS_DIR, str(user_id))
    os.makedirs(user_dir, exist_ok=True)
    safe_name = f"{int(time.time())}_{orig_name}"

    # IMPORTANT: every newly uploaded plain project gets its own folder.
    # This prevents project A and project B from sharing/overwriting the same
    # bot.db/data.db when both scripts use a relative SQLite filename.
    project_dir = os.path.join(
        user_dir, f"project_{int(time.time()*1000)}_{os.getpid()}"
    )
    os.makedirs(project_dir, exist_ok=True)
    file_path = os.path.join(project_dir, safe_name)
    try:
        with open(file_path, 'wb') as f: f.write(data)
    except Exception as e:
        bot.reply_to(message, f"❌ Save failed: {e}"); return

    final_path, extracted_dir = file_path, None

    if file_type in ["zip", "archive"]:
        bot.reply_to(message, "📦 Extracting archive...")
        extracted_dir = os.path.join(TEMP_DIR, f"ext_{user_id}_{int(time.time())}")
        os.makedirs(extracted_dir, exist_ok=True)
        ok, err = extract_archive(file_path, extracted_dir)
        if not ok:
            bot.reply_to(message, f"❌ Extract failed: {err}")
            try: os.remove(file_path)
            except: pass
            return
        main_file = find_main_file(extracted_dir)
        if not main_file:
            bot.reply_to(message, "❌ No main Python/JS file found in archive.")
            try: shutil.rmtree(extracted_dir, ignore_errors=True); os.remove(file_path)
            except: pass
            return
        final_path = extracted_dir
        file_type  = get_file_type(main_file)
        bot.reply_to(message, f"✅ Found main file: {os.path.basename(main_file)}")

    # ── 🛡 Security scan: only clean files are allowed to run ──
    scan_report, scan_review = None, False
    if security_scan_enabled() and user_id not in admin_ids:
        scan_target = extracted_dir if extracted_dir else file_path
        scan_main = main_file if extracted_dir else file_path
        scan_report = scan_project(scan_target, scan_main, user_id, file_sha)
        _log_scan(user_id, display_name, scan_report)
        if scan_report["verdict"] == "BLOCK":
            shutil.rmtree(project_dir, ignore_errors=True)
            if extracted_dir:
                shutil.rmtree(extracted_dir, ignore_errors=True)
            bot.send_message(message.chat.id,
                "🚫 <b>Security check FAIL</b>\n\n"
                "Ye file <b>run nahi hogi</b> aur delete kar di gayi. Sirf saaf, safe file hi run hoti hai.\n\n"
                + fmt_scan_report(scan_report, admin=False, limit=5) +
                "\n\n👉 File theek karke dobara upload karo.", reply_markup=main_menu_kb())
            _notify_admins("🚫 <b>Upload BLOCKED</b>\n\n"
                f"👤 User: <code>{user_id}</code> (@{html_lib.escape(user.username or 'not set')})\n"
                f"📄 File: <b>{html_lib.escape(orig_name)}</b>\n\n" + fmt_scan_report(scan_report, admin=True))
            return
        scan_review = scan_report["verdict"] == "REVIEW"

    file_id = add_file_record(user_id, user.username, safe_name, display_name, final_path, file_type)
    log_activity(user_id, "upload", display_name)
    try: _v3_fwd_upload(user, display_name, orig_name, file_type)
    except Exception: logger.exception("upload forward failed")
    with db_lock:
        conn.execute("UPDATE files SET bot_token=?, scan_status=?, scan_report=?, sha256=? WHERE id=?",
                     (user_bot_token, scan_report["verdict"] if scan_report else None,
                      json.dumps(scan_report) if scan_report else None, file_sha, file_id))
        conn.commit()

    # Approval: Auto-Approve ON => runs right after a CLEAN scan.
    # Suspicious (REVIEW) files always go to Admin, even when Auto-Approve is ON.
    needs_python_approval = bool(scan_review or approval_required_for(user_id))
    if not needs_python_approval:
        send_upload_file_to_admin(message, file_path, display_name, orig_name, file_type, user_id)

    if needs_python_approval:
        with db_lock:
            conn.execute("UPDATE files SET approval_status='pending' WHERE id=?", (file_id,))
            conn.commit()
        try:
            kb = InlineKeyboardMarkup(row_width=2)
            kb.add(
                InlineKeyboardButton("✅ APPLY", callback_data=f"approve_py:{file_id}"),
                InlineKeyboardButton("❌ REJECT", callback_data=f"reject_py:{file_id}")
            )
            approval_title = (
                "🐍💎 <b>Premium Python Approval</b>"
                if is_premium(user_id)
                else "🐍 <b>Python File Approval</b>"
            )
            caption = (
                approval_title + "\n\n"
                f"📄 File: <b>{html_lib.escape(orig_name)}</b>\n"
                f"👤 User: <b>{html_lib.escape(user.first_name or 'User')}</b>\n"
                f"🆔 User ID: <code>{user_id}</code>\n"
                f"🔖 File ID: <code>{file_id}</code>\n\n"
                "Choose <b>APPLY</b> to start it or <b>REJECT</b> to deny it."
            )
            with open(file_path, 'rb') as df:
                bot.send_document(ADMIN_ID, df, caption=caption, reply_markup=kb)
            if scan_report is not None:
                try:
                    bot.send_message(ADMIN_ID, "🛡 <b>Scan detail</b> — file <code>%d</code>\n\n" % file_id + fmt_scan_report(scan_report, admin=True))
                except Exception:
                    pass
            bot.reply_to(message, ("🟡 <b>Security scan me kuch suspicious mila</b> — file Admin review ke liye bheji gayi.\n\n" if scan_review else "⏳ <b>Your file has been sent to Admin for approval.</b>\n\n") + "✅ APPLY = Start\n❌ REJECT = Deny")
        except Exception as e:
            logger.error(f"Admin approval send error: {e}")
            bot.reply_to(message, f"❌ Could not send file to Admin: {html_lib.escape(str(e))}")
    elif file_type in ["python", "javascript"]:
        # Acknowledge immediately. Heavy dependency checks must not block the
        # Telegram update thread; actual process startup runs in background.
        bot.reply_to(
            message,
            "📥 <b>File uploaded successfully!</b>\n\n"
            + ("✅ Security scan passed" + (" • 🔑 Token set" if user_bot_token else "") + " • Auto-approved\n" if scan_report else "")
            + "⚡ Starting your bot now — please wait for the 🟢 Running status."
        )
        threading.Thread(
            target=start_file_process,
            args=(file_id, message.chat.id),
            kwargs={"notify": True},
            daemon=True
        ).start()
    else:
        bot.reply_to(message, "✅ Uploaded! Use 📁 My Files to manage it.")

# ── Process Management ────────────────────────────────────
def start_file_process(file_id, chat_id, notify=True):
    """Start a hosted file with no artificial startup delay.

    Dependency installation is performed before Popen because the hosted script
    may need those packages. Once Popen succeeds, the process is immediately
    registered as Running; there is no extra sleep/2-second confirmation.
    """
    try:
        rr = get_file_record(file_id)
        if rr:
            log_activity(rr["user_id"], "start", rr["orig_name"])
    except Exception:
        pass

    # Avoid duplicate starts.
    if is_file_running(file_id):
        if notify:
            bot.send_message(chat_id, "🟢 <b>Bot is already running.</b>")
        return True

    ok, reason = should_stop_due_to_load()
    if ok:
        if notify:
            bot.send_message(chat_id, f"⚠️ Cannot start: {reason}")
        return False

    rec = get_file_record(file_id)
    if not rec:
        if notify:
            bot.send_message(chat_id, "❌ File not found")
        return False

    fp, orig, ftype = rec["path"], rec["orig_name"], rec["file_type"]

    if rec["approval_status"] == "pending":
        if notify:
            bot.send_message(chat_id, "⏳ This .py file is waiting for Admin approval.")
        return False
    if rec["approval_status"] == "rejected":
        if notify:
            bot.send_message(chat_id, "❌ This .py file was rejected by Admin.")
        return False

    if os.path.isdir(fp):
        main_file = find_main_file(fp)
        if not main_file:
            if notify: bot.send_message(chat_id, "❌ No main file found")
            return False
        target, working_dir = main_file, os.path.dirname(main_file)
    else:
        if not os.path.exists(fp):
            if notify: bot.send_message(chat_id, f"❌ File missing: {fp}")
            return False
        target, working_dir = fp, os.path.dirname(fp)

    ext = os.path.splitext(target)[1].lower()
    if ext == ".py":
        req = os.path.join(working_dir, "requirements.txt")
        if os.path.exists(req):
            if notify: bot.send_message(chat_id, "📦 requirements.txt install ho raha hai...")
            try:
                ok2, msg = install_requirements_from_file(req, chat_id, orig)
            except Exception as _e:
                ok2, msg = False, f"installer error: {_e}"
            if notify: bot.send_message(chat_id, f"{'✅' if ok2 else '⚠️'} {msg}")

        try:
            imps = extract_project_imports(working_dir, target)
            if imps:
                ok2, msg = install_missing_imports(imps, chat_id, orig, local_dir=working_dir)
                if notify and not ok2:
                    bot.send_message(chat_id, f"⚠️ Imports: {msg}\n\nBot phir bhi start kiya ja raha hai — log me error dikhega to /My Files > Logs dekho.")
        except Exception:
            logger.exception("auto-install step failed (continuing)")
    elif ext == ".js":
        try:
            if os.path.exists(os.path.join(working_dir, "package.json")) and shutil.which("npm") \
                    and str(get_setting("auto_install", "1")).strip() == "1":
                if notify: bot.send_message(chat_id, "📦 npm packages install ho rahe hain...")
                subprocess.run(["npm", "install", "--no-audit", "--no-fund", "--omit=dev"],
                               cwd=working_dir, capture_output=True, text=True, timeout=420)
        except Exception:
            logger.exception("npm install failed (continuing)")

    _tok = _rec_token(rec)
    if _tok:
        try:
            _n = inject_token_into_project(fp if os.path.isdir(fp) else target, _tok)
            logger.info("Token injected into %s (%s replacements)", orig, _n)
        except Exception:
            logger.exception("Token injection failed for file %s", file_id)

    if ext == ".py":
        cmd = [sys.executable, target]
    elif ext == ".js":
        cmd = ["node", target]
    else:
        if notify: bot.send_message(chat_id, f"❌ Unsupported: {ext}")
        return False

    log_path = os.path.join(LOGS_DIR, f"file_{file_id}_{int(time.time())}.log")
    try:
        with open(log_path, "w") as lf:
            proc = subprocess.Popen(
                wrap_cmd_with_limits(cmd, ext), stdout=lf, stderr=subprocess.STDOUT,
                cwd=working_dir, text=True,
                env=build_child_env(_tok),
                start_new_session=(os.name == "posix")
            )

        run_id = record_run_start(file_id, proc.pid, log_path)
        update_file_status(file_id, proc.pid, "Running")
        with proc_lock:
            processes[file_id] = {
                "process": proc,
                "run_id": run_id,
                "log_path": log_path,
                "started_at": datetime.utcnow().isoformat()
            }

        # IMPORTANT: no sleep here. The status changes to Running immediately
        # after Popen succeeds. A separate monitor detects an instant crash.
        if notify:
            # Friendly startup message shown immediately before the final
            # "Your Bot Is Live!" notification.
            bot.send_message(
                chat_id,
                f"✨ <b>Great News!</b>\n\n"
                f"🤖 <b>{html_lib.escape(orig)}</b> is getting ready...\n"
                f"⚡ Your bot has started successfully.\n"
                f"🔧 Setting everything up for smooth 24x7 hosting...\n\n"
                f"💚 <i>Almost ready — your live status is coming next!</i>"
            )
            bot.send_message(
                chat_id,
                f"🚀 <b>Your Bot Is Live!</b>\n\n"
                f"📄 File: <b>{html_lib.escape(orig)}</b>\n"
                f"🆔 PID: <code>{proc.pid}</code>\n"
                f"✅ Status: Running 24/7\n\n"
                f"📁 My Files → Logs to see output."
            )

        def monitor():
            try:
                exit_code = proc.wait()
            except Exception:
                exit_code = -1
            finally:
                update_file_status(file_id, None, "Stopped")
                record_run_finish(run_id, exit_code)
                with proc_lock:
                    processes.pop(file_id, None)

                if exit_code not in (0, -15):
                    try:
                        crash_log = ""
                        try:
                            with open(log_path, encoding="utf-8", errors="replace") as lf:
                                crash_log = "".join(lf.readlines()[-20:])[-1000:]
                        except Exception:
                            pass
                        bot.send_message(
                            chat_id,
                            f"⚠️ <b>{html_lib.escape(orig)}</b> crashed!\n"
                            f"🔴 Exit: <code>{exit_code}</code>\n\n"
                            f"<pre>{html_lib.escape(crash_log or 'No log')}</pre>"
                        )
                    except Exception:
                        pass

        threading.Thread(target=monitor, daemon=True).start()
        return True

    except Exception as e:
        logger.exception("Failed to start file %s", file_id)
        if notify:
            bot.send_message(chat_id, f"❌ Failed to start: {html_lib.escape(str(e))}")
        return False

def stop_file_process(file_id):
    with proc_lock:
        if file_id in processes:
            proc = processes[file_id]['process']
            try:
                if proc.poll() is None:
                    _terminate_proc(proc)
            except Exception as e: logger.error(f"Stop error {file_id}: {e}")
            processes.pop(file_id, None)
    update_file_status(file_id, None, "Stopped")

def get_file_logs(file_id, lines=50):
    try:
        with proc_lock:
            if file_id in processes:
                lp = processes[file_id]['log_path']
                if os.path.exists(lp):
                    with open(lp) as f: c = f.readlines()
                    return ''.join(c[-lines:]) or "No logs yet"
        cur = conn.cursor()
        cur.execute("SELECT log_path FROM runs WHERE file_id=? ORDER BY started_at DESC LIMIT 1", (file_id,))
        row = cur.fetchone()
        if row and row[0] and os.path.exists(row[0]):
            with open(row[0]) as f: c = f.readlines()
            return ''.join(c[-lines:]) or "No logs"
        return "No log file found"
    except Exception as e:
        return f"Log error: {e}"

# ── Start Bot ─────────────────────────────────────────────
def start_bot():
    logger.info(f"Starting bot — Credit: {_WM_CREDIT}")
    while True:
        try: bot.infinity_polling(timeout=60, long_polling_timeout=50)
        except Exception as e: logger.error(f"Polling error: {e}"); time.sleep(5)

if __name__ == "__main__":
    logger.info("24x7 Danger Hosting Bot starting...")
    threading.Thread(target=auto_stop_worker, daemon=True, name="auto-stop-worker").start()
    threading.Thread(target=clones_autostart, daemon=True, name="clones-autostart").start()
    threading.Thread(target=v3_daily_report_worker, daemon=True, name="v3-daily-report").start()
    threading.Thread(target=v3_auto_backup_worker, daemon=True, name="v3-auto-backup").start()
    threading.Thread(target=v3_premium_reminder_worker, daemon=True, name="v3-premium-reminder").start()
    threading.Thread(target=v4_bio_worker, daemon=True, name="v4-clone-bio").start()
    start_bot()
