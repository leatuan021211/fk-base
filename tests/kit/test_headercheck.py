"""fk-security/dast headercheck.py against throwaway local HTTP servers with chosen behaviour."""

import json
import threading
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from conftest import Runner

GOOD_HEADERS = {
    "Content-Security-Policy": "default-src 'self'; script-src 'self' 'nonce-abc' 'strict-dynamic'; "
    "object-src 'none'; base-uri 'self'; frame-ancestors 'none'",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "Permissions-Policy": "camera=()",
    "Content-Type": "text/html",
}


def serve(
    headers: dict[str, str], *, reflect_cors: bool = False, crash_body: str = "", cookie: str = ""
) -> ThreadingHTTPServer:
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_args: object) -> None:  # keep test output clean
            return

        def answer(self) -> None:
            unknown = self.path.startswith("/__fk_probe_") or self.path.startswith("/.") or self.path not in {"/"}
            self.send_response(500 if unknown and crash_body else 404 if unknown else 200)
            for name, value in headers.items():
                self.send_header(name, value)
            origin = self.headers.get("Origin")
            if reflect_cors and origin:
                self.send_header("Access-Control-Allow-Origin", origin)
                self.send_header("Access-Control-Allow-Credentials", "true")
            if cookie:
                self.send_header("Set-Cookie", cookie)
            self.end_headers()
            self.wfile.write((crash_body if unknown and crash_body else "<html>ok</html>").encode())

        def version_string(self) -> str:  # no "BaseHTTP/0.6 Python/3.x" banner
            return "test"

        def do_TRACE(self) -> None:
            self.send_response(405)
            self.end_headers()

        do_GET = do_POST = do_OPTIONS = answer

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


@pytest.fixture
def servers() -> Iterator[list[ThreadingHTTPServer]]:
    started: list[ThreadingHTTPServer] = []
    yield started
    for server in started:
        server.shutdown()


def check(run: Runner, server: ThreadingHTTPServer, *args: str) -> tuple[int, list[str]]:
    url = f"http://127.0.0.1:{server.server_address[1]}/"
    result = run("fk-security/dast", "headercheck.py", url, "--json", *args)
    return result.returncode, [f["rule"] for f in json.loads(result.stdout)]


class TestHeadercheck:
    def test_should_pass_when_page_sends_strong_headers(self, run: Runner, servers: list) -> None:
        servers.append(serve(GOOD_HEADERS))
        code, found = check(run, servers[0])
        assert (code, found) == (0, [])

    def test_should_report_missing_csp_and_framing_when_page_sends_no_headers(self, run: Runner, servers: list) -> None:
        servers.append(serve({"Content-Type": "text/html"}))
        code, found = check(run, servers[0])
        assert code == 1
        assert {"HC002", "HC004"} <= set(found)

    def test_should_report_high_cors_when_any_origin_is_reflected_with_credentials(
        self, run: Runner, servers: list
    ) -> None:
        servers.append(serve(GOOD_HEADERS, reflect_cors=True))
        assert "HC007" in check(run, servers[0])[1]

    def test_should_report_banner_when_headers_reveal_the_stack(self, run: Runner, servers: list) -> None:
        servers.append(serve({**GOOD_HEADERS, "Server": "nginx/1.25.3", "X-Powered-By": "Express"}))
        assert check(run, servers[0])[1].count("HC005") == 2

    def test_should_report_cookie_when_session_cookie_lacks_httponly(self, run: Runner, servers: list) -> None:
        servers.append(serve(GOOD_HEADERS, cookie="session=abc; Path=/; SameSite=Lax"))
        assert "HC006" in check(run, servers[0])[1]

    def test_should_report_leak_when_error_page_shows_a_stack_trace(self, run: Runner, servers: list) -> None:
        servers.append(serve(GOOD_HEADERS, crash_body='Traceback (most recent call last):\n  File "/app/x.py"'))
        found = check(run, servers[0], "--api")[1]
        assert {"HC009", "HC010"} <= set(found)

    def test_should_refuse_when_target_is_not_local_and_not_authorised(self, run: Runner) -> None:
        result = run("fk-security/dast", "headercheck.py", "https://example.com/")
        assert result.returncode != 0
        assert "authorised" in result.stdout + result.stderr
