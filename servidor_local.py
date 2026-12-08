from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import webbrowser


HOST = "127.0.0.1"
# HOST = "0.0.0.0"
PROJECT_ROOT = Path(__file__).resolve().parent


class ManejadorSinCache(SimpleHTTPRequestHandler):
    """Evita que PyScript mezcle archivos Python de distintas versiones."""

    def end_headers(self):
        # ■ DURANTE EL DESARROLLO SIEMPRE QUEREMOS LOS ARCHIVOS ACTUALES.
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()


def main():
    # ■ Sirve siempre desde la carpeta del proyecto y sin caché local.
    handler = partial(ManejadorSinCache, directory=str(PROJECT_ROOT))
    server = ThreadingHTTPServer((HOST, 8000), handler)
    url = f"http://{HOST}:{server.server_port}/index.html"

    print(f"XindeX Web disponible en: {url}")
    print("Pulsa Ctrl+C para detener el servidor.")
    webbrowser.open(url)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor detenido.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
