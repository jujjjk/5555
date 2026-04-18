from __future__ import annotations

import argparse
import mimetypes
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent
UPSTREAM = "http://www.nnudy.edu.cn"
LOCAL_ORIGIN_TEMPLATE = "http://127.0.0.1:{port}"

LOCAL_FILE_PREFIXES = (
    "/canyou/",
    "/res/",
    "/favicon.ico",
)


def guess_content_type(path: Path) -> str:
    content_type, _ = mimetypes.guess_type(path.name)
    return content_type or "application/octet-stream"


def load_local_text(relative_path: str) -> str:
    return (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")


def inject_tool(
    html: str,
    local_origin: str,
    *,
    tool_mode: str = "normal",
    auto_wza: bool = False,
    auto_elder: bool = False,
) -> str:
    replacements = (
        ("https://www.nnudy.edu.cn", local_origin),
        ("http://www.nnudy.edu.cn", local_origin),
        ("//www.nnudy.edu.cn", "//127.0.0.1"),
    )
    for source, target in replacements:
        html = html.replace(source, target)

    normal_markup = load_local_text("canyou/themes/default/_wzatool.html")
    elder_markup = load_local_text("canyou/themes/default/_eldertool.html")
    active_markup = elder_markup if tool_mode == "elder" else normal_markup

    cookie_script = ""
    if auto_wza:
        cookie_script = """
<script>
document.cookie = "gWzaTool=true; Path=/";
document.cookie = "gElderTool=false; Path=/";
</script>
"""
    elif auto_elder:
        cookie_script = """
<script>
document.cookie = "gWzaTool=false; Path=/";
document.cookie = "gElderTool=true; Path=/";
</script>
"""

    snippet = f"""
<style>
#rrbayProxyLauncher{{position:fixed;right:24px;top:24px;z-index:2147480000;display:flex;flex-direction:column;gap:10px}}
#rrbayProxyLauncher a{{display:block;padding:12px 16px;border-radius:10px;background:#0b5cab;color:#fff;font-size:16px;font-weight:700;line-height:1;text-decoration:none;box-shadow:0 8px 24px rgba(0,0,0,.18)}}
#rrbayProxyLauncher a:last-child{{background:#15803d}}
</style>
<div id="rrbayProxyLauncher">
  <a id="wzayd" href="/?wzamode=normal" title="打开无障碍工具条">无障碍阅读</a>
  <a id="wzaElder" href="/?wzamode=elder" title="打开适老模式">适老模式</a>
</div>
{cookie_script}
<script src="/canyou/js/site/127.0.0.1.js"></script>
{active_markup}
"""

    lower_html = html.lower()
    body_close_index = lower_html.rfind("</body>")
    if body_close_index != -1:
        return html[:body_close_index] + snippet + html[body_close_index:]
    return html + snippet


class ProxyHandler(BaseHTTPRequestHandler):
    server_version = "NNUDYProxy/1.0"

    def do_GET(self) -> None:
        parsed = urllib.parse.urlsplit(self.path)

        if parsed.path in ("/", ""):
            self._proxy_upstream(parsed)
            return

        for prefix in LOCAL_FILE_PREFIXES:
            if parsed.path.startswith(prefix):
                self._serve_local_file(parsed.path)
                return

        self._proxy_upstream(parsed)

    def log_message(self, format: str, *args) -> None:
        return

    def _serve_local_file(self, request_path: str) -> None:
        safe_path = request_path.lstrip("/").replace("/", "\\")
        file_path = PROJECT_ROOT / safe_path

        if not file_path.exists() or not file_path.is_file():
            self.send_error(404, "File not found")
            return

        data = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", guess_content_type(file_path))
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _proxy_upstream(self, parsed: urllib.parse.SplitResult) -> None:
        query_params = urllib.parse.parse_qs(parsed.query)
        auto_wza = query_params.get("autowza", ["0"])[0] == "1"
        auto_elder = query_params.get("autoelder", ["0"])[0] == "1"
        tool_mode = query_params.get("wzamode", ["normal"])[0]
        if tool_mode not in {"normal", "elder"}:
            tool_mode = "normal"

        target_url = urllib.parse.urlunsplit(
            (
                urllib.parse.urlsplit(UPSTREAM).scheme,
                urllib.parse.urlsplit(UPSTREAM).netloc,
                parsed.path or "/",
                parsed.query,
                parsed.fragment,
            )
        )

        headers = {
            "User-Agent": self.headers.get("User-Agent", "Mozilla/5.0"),
            "Accept": self.headers.get("Accept", "*/*"),
            "Accept-Language": self.headers.get("Accept-Language", "zh-CN,zh;q=0.9"),
        }

        request = urllib.request.Request(target_url, headers=headers, method="GET")

        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                body = response.read()
                content_type = response.headers.get("Content-Type", "")

                if "text/html" in content_type:
                    charset = response.headers.get_content_charset() or "utf-8"
                    html = body.decode(charset, errors="replace")
                    local_origin = LOCAL_ORIGIN_TEMPLATE.format(port=self.server.server_port)
                    body = inject_tool(
                        html,
                        local_origin,
                        tool_mode=tool_mode,
                        auto_wza=auto_wza,
                        auto_elder=auto_elder,
                    ).encode("utf-8")
                    content_type = "text/html; charset=utf-8"

                self.send_response(response.status)
                excluded_headers = {
                    "content-length",
                    "transfer-encoding",
                    "content-security-policy-report-only",
                }

                for key, value in response.headers.items():
                    if key.lower() in excluded_headers:
                        continue
                    if key.lower() == "content-type":
                        continue
                    self.send_header(key, value)

                self.send_header("Content-Type", content_type or "application/octet-stream")
                if auto_wza:
                    self.send_header("Set-Cookie", "gWzaTool=true; Path=/")
                    self.send_header("Set-Cookie", "gElderTool=false; Path=/")
                elif auto_elder:
                    self.send_header("Set-Cookie", "gWzaTool=false; Path=/")
                    self.send_header("Set-Cookie", "gElderTool=true; Path=/")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
        except urllib.error.HTTPError as error:
            body = error.read()
            self.send_response(error.code)
            self.send_header("Content-Type", error.headers.get("Content-Type", "text/plain; charset=utf-8"))
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        except Exception as error:
            message = f"Proxy error: {error}".encode("utf-8")
            self.send_response(502)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(message)))
            self.end_headers()
            self.wfile.write(message)


def main() -> None:
    parser = argparse.ArgumentParser(description="Local proxy for nnudy.edu.cn with accessibility tool injection")
    parser.add_argument("--port", type=int, default=5511)
    args = parser.parse_args()

    server = ThreadingHTTPServer(("127.0.0.1", args.port), ProxyHandler)
    print(f"Proxy started: {LOCAL_ORIGIN_TEMPLATE.format(port=args.port)}")
    server.serve_forever()


if __name__ == "__main__":
    main()
