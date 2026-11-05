"""Open the complete style library, starting the local server when needed."""
import json
from pathlib import Path
import subprocess
import sys
import time
from urllib.error import URLError
from urllib.request import urlopen
import webbrowser

BASE = "http://127.0.0.1:8767"
ROOT = Path(__file__).resolve().parent


def available():
    try:
        with urlopen(BASE + "/reconstructions/catalog.json", timeout=1) as response:
            catalog = json.load(response)
        return bool(catalog.get("items")) and all(
            isinstance(item.get("id"), str) for item in catalog["items"]
        )
    except (URLError, OSError, ValueError, AttributeError, KeyError, TypeError):
        return False


def main():
    if not available():
        options = {"creationflags": subprocess.CREATE_NO_WINDOW} if sys.platform == "win32" else {"start_new_session": True}
        process = subprocess.Popen(
            [sys.executable, "-B", str(ROOT / "server.py")],
            cwd=ROOT, stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **options,
        )
        for _ in range(40):
            if available():
                break
            if process.poll() is not None:
                raise SystemExit("工作台启动失败。请检查 8767 端口或运行 server.py 查看错误。")
            time.sleep(.2)
        else:
            raise SystemExit("工作台启动超时。请运行 server.py 查看错误。")
    url = BASE + "/reconstructions.html?select=1"
    if not webbrowser.open(url):
        raise SystemExit("浏览器未能自动打开，请访问 " + url)
    print("已打开全部风格选择工作台 " + url)


if __name__ == "__main__":
    main()
