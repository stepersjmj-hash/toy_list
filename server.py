"""우리 동네 보드 로컬 서버.

정적 파일을 서빙하고 공공 API 를 중계한다. 인증키는 환경 변수에서 읽어 중계할 때만 넣으므로
브라우저에는 값이 가지 않는다(키 있음/없음만 /keys.json 으로 알려 준다).

실행: mjkey run -- python server.py   ->  http://localhost:8790
      (키 없이 예시 화면만 볼 때는 python server.py)
      환경 변수 BOARD_TAILSCALE=1 이면 이 기기의 Tailscale 주소(http://<기기이름>:8790)로도 연다.
"""
import http.server
import json
import os
import re
import shutil
import subprocess
import threading
import urllib.error
import urllib.parse
import urllib.request

PORT = int(os.environ.get("PORT") or 8790)
MARK = "@mjkey@"  # 화면이 키 자리에 넣어 보내는 표식. 여기서 실제 값으로 바꾼다
# 이름: (중계할 주소, 키 환경 변수, 화면의 키 이름). 이 목록 밖으로는 중계하지 않는다
UPSTREAM = {
    "datago": ("https://apis.data.go.kr/", "DATA_GO_KR_API_KEY", "key"),
    "datago2": ("https://api.data.go.kr/", "DATA_GO_KR_API_KEY", "key"),
    "odcloud": ("https://api.odcloud.kr/", "DATA_GO_KR_API_KEY", "key"),
    "seoulbus": ("http://ws.bus.go.kr/api/rest/", "DATA_GO_KR_API_KEY", "key"),
    "seoulopen": ("http://openapi.seoul.go.kr:8088/", "SEOUL_OPENAPI_KEY", "seoulKey"),
    "subway": ("http://swopenAPI.seoul.go.kr/api/subway/", "SEOUL_SUBWAY_API_KEY", "subwayKey"),
    "opinet": ("https://www.opinet.co.kr/api/", "OPINET_API_KEY", "opinetKey"),
    "vworld": ("https://api.vworld.kr/req/", "VWORLD_API_KEY", "vworldKey"),
    "its": ("https://openapi.its.go.kr:9443/", "ITS_API_KEY", "itsKey"),
    "gitsweb": ("https://gits.gg.go.kr/web/", "", ""),  # 경기도교통정보센터 누리집의 공개 CCTV 목록·영상 안내 창(키 없음)
    "lib": ("https://data4library.kr/api/", "DATA4LIBRARY_API_KEY", "libKey"),
    "food": ("https://openapi.foodsafetykorea.go.kr/api/", "FOODSAFETY_API_KEY", "foodKey"),
}
HOSTS = {f"localhost:{PORT}", f"127.0.0.1:{PORT}"}


def env_key(name):
    """환경 변수의 키를 URL 에 넣을 수 있게 인코딩한다(포털의 Encoding 키는 먼저 푼다)."""
    v = os.environ.get(name, "").strip()
    if re.search(r"%[0-9A-Fa-f]{2}", v):
        v = urllib.parse.unquote(v)
    return urllib.parse.quote(v, safe="")


class Handler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.headers.get("Host") not in HOSTS:  # 다른 이름으로 들어온 요청(DNS 리바인딩)은 거절
            return self.send_error(403)
        if self.path.startswith("/proxy/"):
            return self.proxy()
        if self.path.split("?")[0] == "/keys.json":
            have = {field: bool(os.environ.get(env, "").strip()) for _, env, field in UPSTREAM.values() if field}
            return self.reply(200, "application/json", json.dumps(have).encode())
        return super().do_GET()

    def reply(self, status, ctype, body):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def proxy(self):
        parts = urllib.parse.urlsplit(self.path)
        seg = parts.path.split("/", 3)  # ['', 'proxy', 이름, 나머지]
        up = UPSTREAM.get(seg[2]) if len(seg) == 4 else None
        if not up or ".." in seg[3] or not re.fullmatch(r"[A-Za-z0-9_.\-/%=:@]+", seg[3]):
            return self.send_error(404)
        rest = seg[3] + ("?" + parts.query if parts.query else "")
        marks = (MARK, urllib.parse.quote(MARK, safe=""))
        if any(m in rest for m in marks):
            key = env_key(up[1])
            if not key:
                return self.send_error(503, "key not set")
            for m in marks:
                rest = rest.replace(m, key)
        req = urllib.request.Request(up[0] + rest, headers={"User-Agent": "Mozilla/5.0"})
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                status, body, ctype = r.status, r.read(), r.headers.get("Content-Type")
        except urllib.error.HTTPError as e:
            status, body, ctype = e.code, e.read(), e.headers.get("Content-Type")
        except Exception:
            return self.send_error(502, "upstream error")
        self.reply(status, ctype or "application/json; charset=utf-8", body)

    def log_message(self, fmt, *args):
        # 인증키가 로그에 남지 않도록 쿼리스트링은 지운다
        super().log_message("%s", re.sub(r"\?\S*", "?…", fmt % args))


def tailscale_self():
    """이 기기의 Tailscale IPv4 와 이름들(MagicDNS 전체 이름·짧은 이름). Tailscale 이 없거나 꺼져 있으면 (None, [])."""
    exe = shutil.which("tailscale") or next((p for p in (
        r"C:\Program Files\Tailscale\tailscale.exe",
        "/Applications/Tailscale.app/Contents/MacOS/Tailscale",
    ) if os.path.exists(p)), None)
    if not exe:
        return None, []
    try:
        out = subprocess.run([exe, "status", "--json"], capture_output=True, timeout=5).stdout
        me = json.loads(out.decode("utf-8", "replace")).get("Self") or {}
    except Exception:
        return None, []
    ip = next((a for a in me.get("TailscaleIPs") or [] if "." in a), None)
    full = (me.get("DNSName") or "").rstrip(".").lower()
    return ip, [n for n in (full, full.split(".")[0]) if n]


if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    print(f"http://localhost:{PORT}")
    # BOARD_TAILSCALE=1 이면 이 기기의 Tailscale 주소로도 듣는다(같은 tailnet 의 내 기기에서만 닿는다).
    # 이 서버에 닿으면 누구나 키로 API 를 부를 수 있으므로 LAN·인터넷 쪽(0.0.0.0)으로는 열지 않는다.
    if os.environ.get("BOARD_TAILSCALE", "").strip() in ("1", "true", "on"):
        ip, names = tailscale_self()
        if ip:
            HOSTS.update(f"{h}:{PORT}" for h in [ip, *names])
            try:
                ts = http.server.ThreadingHTTPServer((ip, PORT), Handler)
                threading.Thread(target=ts.serve_forever, daemon=True).start()
                print("Tailscale: " + "  ".join(f"http://{h}:{PORT}" for h in [*names[:1], ip]))
            except OSError as e:
                print(f"Tailscale 주소({ip})로 듣지 못했습니다: {e}")
        else:
            print("BOARD_TAILSCALE 이 켜져 있지만 Tailscale 주소를 찾지 못했습니다(꺼져 있거나 설치되지 않음).")
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
