import os
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

PORT = int(os.environ.get("PORT", "8000"))
# La URL de ms-chao NO va quemada: llega desde el ConfigMap (variable CHAO_URL).
CHAO_URL = os.environ.get("CHAO_URL", "").rstrip("/")


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/live":
            status, texto = 200, "ok"
        elif path == "/hola":
            if not CHAO_URL:
                status, texto = 500, "Falta la variable de entorno CHAO_URL"
            else:
                try:
                    with urllib.request.urlopen(f"{CHAO_URL}/chao", timeout=5) as resp:
                        respuesta = resp.read().decode("utf-8")
                    status, texto = 200, f"hola -> {respuesta}"
                except Exception as e:
                    status, texto = 502, f"Error llamando a ms-chao ({CHAO_URL}/chao): {e}"
        else:
            status, texto = 404, "Not Found"
        body = texto.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", PORT), Handler)
    print(f"ms-hola escuchando en el puerto {PORT} (CHAO_URL={CHAO_URL})", flush=True)
    server.serve_forever()
