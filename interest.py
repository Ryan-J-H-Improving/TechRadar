"""Per-user, opt-in Windows handler for a single TechRadar item. No HTTP listener."""
from contextlib import contextmanager
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import subprocess
import sys
import time
from urllib.parse import urlsplit
import uuid

ROOT = Path(__file__).resolve().parent
STATE = ROOT / ".interest"
SCHEME = "techradar-explain"
KEY = "Software\\Classes\\" + SCHEME
HOSTS = {"github.com","github.blog","blog.github.com","huggingface.co","arxiv.org",
         "www.arxiv.org","openai.com","www.openai.com","blog.google","ai.googleblog.com",
         "deepmind.google","research.google"}
LANGUAGE = re.compile(r"[a-z]{2,3}(?:-[a-z]{4})?")
LOCALES = json.loads((ROOT / "analysis_i18n.json").read_bytes())


def instruction(lang):
    if lang in LOCALES:
        return LOCALES[lang]["prompt"] + "\n"
    return LOCALES["en"]["prompt"].replace("in English", "in the language specified by BCP 47 tag " + lang) + "\n"


def save(path, value):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(value, ensure_ascii=False), encoding="utf8")
    temp.replace(path)


def allowed(url):
    try:
        u = urlsplit(url)
        return (u.scheme == "https" and u.netloc in HOSTS and len(url) <= 2048
                and not re.search(r"[\s\\\x00-\x1f]", url))
    except ValueError:
        return False


def links(data):
    """Only local installations issue random, unguessable capability links."""
    if not (STATE / "codex.txt").is_file():
        return {}
    path = STATE / "items.json"
    records = json.loads(path.read_bytes()) if path.exists() else {}
    ids = {item["url"]: key for key, item in records.items()}
    result = {}
    for row in data["rows"] + data.get("projects", []):
        url = row["url"]
        if allowed(url):
            key = ids.get(url) or secrets.token_hex(24)
            records[key] = {"title": row["title"][:180], "url": url}
            result[url] = key
            if not (STATE / (key + ".status.js")).exists():
                with exclusive(key) as acquired:
                    if acquired:
                        report(key, "zh", "idle", read_sessions(key))
    save(path, records)
    return result


def resolve(uri):
    match = re.fullmatch(SCHEME + r"://explain/([a-f0-9]{48})(?:/(" + LANGUAGE.pattern + r"))?/?", uri)
    if match:
        key = match[1]
        item = json.loads((STATE / "items.json").read_bytes()).get(key)
        if item and allowed(item["url"]):
            lang = match[2] or "zh"
            return key, instruction(lang) + json.dumps(item, ensure_ascii=False), lang
    raise ValueError("此链接无效或已过期，请从本机日报重新打开。")


def codex_path():
    installed = Path((STATE / "codex.txt").read_text(encoding="utf8").strip())
    if installed.is_file() and installed.name.lower() == "codex.exe":
        return installed
    # Store updates move the desktop CLI to a version-specific directory.
    if installed.parent.parent.parent.name.startswith("OpenAI.Codex_"):
        command = "(Get-AppxPackage -Name OpenAI.Codex | Select-Object -First 1).InstallLocation"
        root = subprocess.check_output([str(Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"),
                                        "-NoProfile","-NonInteractive","-Command",command],
                                       creationflags=subprocess.CREATE_NO_WINDOW,timeout=12).decode().strip()
        binary = Path(root) / "app/resources/codex.exe"
        if root and binary.is_absolute() and binary.is_file():
            return binary
    raise RuntimeError("未找到 Codex，请重新运行讲解助手安装命令。")


def open_thread(thread):
    os.startfile("codex://threads/" + str(uuid.UUID(thread)))


def read_sessions(key):
    path = STATE / (key + ".json")
    if not path.exists():
        return {}
    data = json.loads(path.read_bytes())
    if "sessions" in data:
        return data["sessions"]
    # Earlier versions produced Chinese-only sessions, including unfinished ones.
    return {"zh": data["id"]} if data.get("done") else {}


@contextmanager
def exclusive(key):
    """An OS lock is released even if the handler crashes. Never expire live work."""
    with (STATE / (key + ".guard")).open("a+b") as handle:
        handle.seek(0)
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except (BlockingIOError, PermissionError):
            yield False
            return
        yield True


def report(key, lang, phase, sessions):
    # Only constants, language tags and a timestamp are visible to the static viewer.
    # No CLI output, conversation IDs or external text may enter this script.
    status = {"phase": phase, "language": lang, "at": int(time.time()*1000),
              "ready": [tag for tag in sessions if LANGUAGE.fullmatch(tag)]}
    path = STATE / (key + ".status.js")
    tmp = path.with_suffix(".tmp")
    tmp.write_text("document.currentScript.report=" + json.dumps(status) + ";\n", encoding="ascii")
    for retry in range(5):
        try:
            tmp.replace(path)
            return
        except PermissionError:
            if retry == 4:
                raise
            time.sleep(.05)


def analyze(prompt):
    workspace = STATE / "reader"
    workspace.mkdir(exist_ok=True)
    args = [str(codex_path()), "exec", "--json", "--web-search", "live", "--sandbox",
            "read-only", "--skip-git-repo-check", "--no-subagents", "--no-read-memories", "-"]
    result = subprocess.run(args, cwd=workspace, input=prompt.encode("utf8"),
                            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=900,
                            creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0), check=True)
    # subprocess.run has already waited for the CLI to release the conversation.
    thread, completed = None, False
    for line in result.stdout.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if event.get("type") == "thread.started":
            thread = str(uuid.UUID(event["thread_id"]))
        if event.get("type") == "turn.completed":
            completed = True
        if event.get("type") == "turn.failed":
            raise RuntimeError("turn.failed")
    if not thread or not completed:
        raise RuntimeError("missing completion")
    return thread


def run(key, prompt, lang="zh"):
    if not re.fullmatch("[a-f0-9]{48}", key) or not LANGUAGE.fullmatch(lang):
        raise ValueError("Invalid request")
    with exclusive(key) as acquired:
        if not acquired:
            return
        sessions = read_sessions(key)
        if lang not in sessions:
            report(key, lang, "running", sessions)
            try:
                thread = analyze(prompt)
                save(STATE / (key + ".json"), {"sessions": {**sessions, lang:thread}})
                sessions[lang] = thread
            except Exception:
                report(key, lang, "error", sessions)
                return
        try:
            open_thread(sessions[lang])
        except OSError:
            report(key, lang, "openError", sessions)
            return
        report(key, lang, "ready", sessions)


def configure(install):
    import winreg
    pythonw = Path(sys.executable).with_name("pythonw.exe")
    command = f'"{pythonw}" -I "{Path(__file__).resolve()}" "%1"'
    try:
        existing = winreg.QueryValue(winreg.HKEY_CURRENT_USER, KEY + r"\shell\open\command")
    except FileNotFoundError:
        existing = None
    if existing is not None and existing != command:
        raise RuntimeError("已有其他程序注册此协议，请先从原安装目录解除注册。")
    if install:
        binary = shutil.which("codex.exe")
        if not binary or not pythonw.is_file():
            raise RuntimeError("请确认 codex.exe 和 pythonw.exe 均可用。")
        STATE.mkdir(exist_ok=True)
        (STATE / "codex.txt").write_text(binary, encoding="utf8")
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, KEY) as key:
            winreg.SetValueEx(key, "", 0, winreg.REG_SZ, "URL:TechRadar Codex")
            winreg.SetValueEx(key, "URL Protocol", 0, winreg.REG_SZ, "")
            winreg.SetValue(key, r"shell\open\command", winreg.REG_SZ, command)
    elif existing:
        for suffix in (r"\shell\open\command", r"\shell\open", r"\shell", ""):
            winreg.DeleteKey(winreg.HKEY_CURRENT_USER, KEY + suffix)
        (STATE / "codex.txt").unlink(missing_ok=True)


if __name__ == "__main__" and len(sys.argv)==2:
    if sys.argv[1] in ("--install","--uninstall"):
        configure(sys.argv[1]=="--install")
    else:
        try:
            run(*resolve(sys.argv[1]))
        except Exception as exc:
            import ctypes
            ctypes.windll.user32.MessageBoxW(None, str(exc), "TechRadar · 讲解助手", 0x30)
