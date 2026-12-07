"""Zero-dependency HTTP JSON microservice for Taiwan Tax ID validation & quotes."""

from __future__ import annotations

import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

from src.core import QuoteItem, calculate_quote, is_valid_tw_tax_id


class QuoteAPIHandler(BaseHTTPRequestHandler):
    def _send_json(self, status: int, payload: dict[str, object]) -> None:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        if parsed.path == "/health":
            self._send_json(200, {"status": "ok"})
            return
        if parsed.path == "/api/v1/tax-id/validate":
            tax_id = parse_qs(parsed.query).get("id", [""])[0]
            self._send_json(200, {"tax_id": tax_id, "valid": is_valid_tw_tax_id(tax_id)})
            return
        self._send_json(404, {"error": "Not Found"})

    def do_POST(self) -> None:  # noqa: N802
        if self.path != "/api/v1/quote/calculate":
            self._send_json(404, {"error": "Not Found"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            body = json.loads(self.rfile.read(length).decode("utf-8"))
            raw_items = body.get("items") or []
            items = [
                QuoteItem(
                    name=str(it["name"]),
                    qty=int(it["qty"]),
                    unit_price=int(it["unit_price"]),
                )
                for it in raw_items
            ]
            include_vat = bool(body.get("include_vat", True))
            tax_id = body.get("tax_id")
            result = calculate_quote(items, include_vat=include_vat)
            if tax_id is not None:
                result["tax_id_valid"] = is_valid_tw_tax_id(str(tax_id))
            self._send_json(200, result)
        except (KeyError, ValueError, TypeError, json.JSONDecodeError) as exc:
            self._send_json(400, {"error": str(exc)})


def run_server(port: int = 8080) -> None:
    server = HTTPServer(("0.0.0.0", port), QuoteAPIHandler)
    print(f"Taiwan Tax ID & Quote API listening on :{port}")
    server.serve_forever()


if __name__ == "__main__":
    run_server(int(os.environ.get("PORT", "8080")))
