"""우리 동네 보드 로컬 서버.

정적 파일을 서빙하고, 브라우저에서 직접 부를 수 없는(CORS 미허용) 오피넷·브이월드 API 만 중계한다.
실행: python server.py  ->  http://localhost:8765
"""
import http.server
import os
import re
import urllib.error
import urllib.parse
import urllib.request

PORT = 8765
ALLOW = {  # 이 목록 밖으로는 중계하지 않는다
    "opinet": "https://www.opinet.co.kr/api/",  # 주유소 가격
    "vworld": "https://api.vworld.kr/req/",  # 주소 -> 좌표
}


class Handler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/proxy/"):
            return self.proxy()
        return super().do_GET()

    def proxy(self):
        parts = urllib.parse.urlsplit(self.path)
        seg = parts.path.split("/", 3)  # ['', 'proxy', 이름, 나머지]
        base = ALLOW.get(seg[2]) if len(seg) == 4 else None
        if not base or not re.fullmatch(r"[A-Za-z0-9_.]+", seg[3]):
            return self.send_error(404)
        url = base + seg[3] + ("?" + parts.query if parts.query else "")
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                status, body = r.status, r.read()
        except urllib.error.HTTPError as e:
            status, body = e.code, e.read()
        except Exception:
            return self.send_error(502, "upstream error")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        # 인증키가 로그에 남지 않도록 쿼리스트링은 지운다
        super().log_message("%s", re.sub(r"\?\S*", "?…", fmt % args))


if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    print(f"http://localhost:{PORT}")
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
