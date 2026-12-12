from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import webbrowser


HOST = "127.0.0.1"
# HOST = "0.0.0.0"
PROJECT_ROOT = Path(__file__).resolve().parent


def main():
    # ■ Usa un puerto libre y sirve siempre desde la carpeta del currículum.
    handler = partial(SimpleHTTPRequestHandler, directory=str(PROJECT_ROOT))
    server = ThreadingHTTPServer((HOST, 8000), handler)
    url = f"http://{HOST}:{server.server_port}/index.html"

    print(f"Currículum disponible en: {url}")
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
