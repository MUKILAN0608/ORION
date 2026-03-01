import asyncio
import argparse
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

from agents.coordinator_agent import run_research_pipeline


DEFAULT_PUBLIC_URL = "https://cc96-2409-40f4-a9-4d9-9570-5813-a254-bc7f.ngrok-free.app"


def _normalize_public_base_url(value: str) -> str:
    text = (value or "").strip()
    if len(text) >= 2 and text[0] == text[-1] and text[0] in {'"', "'"}:
        text = text[1:-1].strip()
    else:
        text = text.strip('"').strip("'").strip()
    return text.rstrip("/")


class OrionHandler(BaseHTTPRequestHandler):
    server_version = "ORIONServer/1.0"

    def _send_json(self, status_code: int, payload: dict):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)
        public_base = str(getattr(self.server, "public_base_url", "")).rstrip("/")
        if parsed.path == "/health":
            self._send_json(
                200,
                {
                    "status": "ok",
                    "service": "orion",
                    "mode": "server",
                    "public_base_url": public_base,
                },
            )
            return
        if parsed.path == "/":
            self._send_json(
                200,
                {
                    "service": "orion",
                    "endpoints": {
                        "health": "GET /health",
                        "run_research": "POST /run-research",
                        "legacy_generate": "POST /generate",
                    },
                    "public_url_examples": {
                        "health": f"{public_base}/health" if public_base else "",
                        "run_research": f"{public_base}/run-research" if public_base else "",
                    },
                },
            )
            return
        self._send_json(404, {"error": "Not found"})

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path not in {"/run-research", "/generate"}:
            self._send_json(404, {"error": "Not found"})
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length) if length > 0 else b"{}"
            payload = json.loads(raw.decode("utf-8") or "{}")

            topic = (payload.get("topic") or "").strip()
            if not topic:
                self._send_json(400, {"error": "topic is required"})
                return

            strict_domain_lock = bool(payload.get("strict_domain_lock", True))
            user_id = str(payload.get("user_id", "")).strip()

            report = asyncio.run(
                run_research_pipeline(
                    topic=topic,
                    user_id=user_id,
                    strict_domain_lock=strict_domain_lock,
                )
            )

            self._send_json(
                200,
                {
                    "status": "ok",
                    "topic": topic,
                    "strict_domain_lock": strict_domain_lock,
                    "user_id": user_id,
                    "endpoint": parsed.path,
                    "report": report,
                },
            )
        except Exception as exc:
            self._send_json(500, {"status": "error", "message": str(exc)})

    def log_message(self, format, *args):
        return


def main():
    parser = argparse.ArgumentParser(description="Run ORION as an HTTP server")
    parser.add_argument("--host", type=str, default="127.0.0.1", help="Host to bind")
    parser.add_argument("--port", type=int, default=8000, help="Port to bind")
    parser.add_argument(
        "--public-base-url",
        type=str,
        default=os.getenv("ORION_PUBLIC_BASE_URL", DEFAULT_PUBLIC_URL),
        help="Public base URL exposed to clients (e.g., ngrok URL).",
    )
    args = parser.parse_args()

    host = args.host
    port = args.port
    public_base_url = _normalize_public_base_url(args.public_base_url or "")
    server = ThreadingHTTPServer((host, port), OrionHandler)
    server.public_base_url = public_base_url
    print(f"ORION server running at http://{host}:{port}")
    if public_base_url:
        print(f"Public URL: {public_base_url}")
    print(f"GET  {public_base_url}/health" if public_base_url else "GET  /health")
    print(
        f"POST {public_base_url}/run-research" if public_base_url else "POST /run-research"
    )
    print("JSON body: {\"topic\": \"...\", \"strict_domain_lock\": true}")
    server.serve_forever()


if __name__ == "__main__":
    main()
