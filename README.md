# Cajas Web

Adaptación para navegador del proyecto [Cajas](https://github.com/deividqh/Cajas).

La aplicación ejecuta Python dentro del navegador mediante PyScript y Pyodide. El motor de menús utiliza la versión moderna de XindeX incluida en `XindeX/`; la lógica de estructuras permanece en `classCajasDraw.py`.

## Probar la aplicación

- Web publicada: <https://deividqh.github.io/cajas_web/>
- Versión CLI original: <https://github.com/deividqh/Cajas>

La primera carga tarda más porque el navegador descarga el entorno de Python. Cuando el estado cambia a **Python preparado**, se puede introducir una opción del menú como `a.1`.

Las acciones que necesitan información adicional utilizan el mismo campo de la terminal. Por ejemplo, al seleccionar una consulta la aplicación solicita después una clave, un índice o una posición. Escribe `cancelar` para abandonar una pregunta pendiente.

## Ejecutar en local

No abras `index.html` con `file://`. Inicia un servidor HTTP desde la raíz del proyecto:

```powershell
python -m http.server 8000
```

Después abre <http://127.0.0.1:8000/>.

## Estructura

```text
cajas_web/
├── index.html              # Interfaz y carga de PyScript
├── styles.css              # Diseño adaptable de la terminal
├── pyscript.json           # Dependencias y archivos Python
├── web_app.py              # Eventos, menú y preguntas interactivas
├── acciones_cajas.py       # Operaciones ofrecidas por la demostración
├── classCajasDraw.py       # Lógica de estructuras y valores
└── XindeX/                 # Motor moderno de menús
```

## Funcionamiento

1. `index.html` carga PyScript.
2. `pyscript.json` instala `colorama` y `pyfiglet` y prepara los módulos locales.
3. `web_app.py` crea un objeto `CajasDraw` y un menú `Over_Main`.
4. La salida de los `print()` se captura y se muestra en la terminal HTML.
5. El estado se conserva en memoria mientras la pestaña permanezca abierta.

La versión web no modifica ni sustituye el repositorio CLI original.
