# XindeX Web

Aplicación web reutilizable para convertir un menú externo en un menú XindeX y ejecutar acciones Python desde el navegador mediante PyScript.

El proyecto incluye una demostración basada en `CajasDraw`, pero el motor web no depende de esa clase. Para probar otro modelo, la mayor parte del trabajo se realiza dentro de `by_user/`.

## Estructura del proyecto

```text
indice_web/
├── xindex_web/
│   ├── __init__.py
│   ├── xindex/
│   │   ├── __init__.py
│   │   ├── classXindeX.py
│   │   ├── Franky.py
│   │   └── Sdata.py
│   ├── terminal/
│   │   ├── __init__.py
│   │   ├── prep_menu.py
│   │   └── web_terminal.py
│   └── css/
│       └── styles.css
├── by_user/
│   ├── __init__.py
│   ├── classCajasDraw.py
│   ├── acciones_by_user.py
│   ├── menu.txt
│   └── menu.json
├── index.html
├── web_app.py
├── pyscript.json
├── servidor_local.py
└── README.md
```

## Responsabilidad de cada parte

| Ruta | Responsabilidad | ¿Se cambia para otro proyecto? |
|---|---|---:|
| `xindex_web/xindex/` | Motor original de XindeX. | No |
| `xindex_web/terminal/` | Lectura del menú, preguntas al usuario y adaptación web. | No |
| `xindex_web/css/` | Apariencia de la terminal. | Opcional |
| `by_user/classCajasDraw.py` | Modelo utilizado en la demostración actual. | Sí |
| `by_user/acciones_by_user.py` | Acciones, validaciones y flujos del proyecto actual. | Sí |
| `by_user/menu.txt` | Jerarquía y nombres de acciones del menú. | Sí |
| `by_user/menu.json` | Representación alternativa del menú. | Opcional |
| `web_app.py` | Crea y conecta las piezas. | Normalmente no |
| `pyscript.json` | Indica qué archivos debe cargar PyScript. | Solo si se renombran archivos |
| `index.html` | Contenido visual y carga de PyScript. | Opcional |

## Flujo general

```text
index.html
    ↓
web_app.py
    ↓
crear_objeto() de by_user/acciones_by_user.py
    ↓
lectura de by_user/menu.txt
    ↓
prep_menu.py convierte el texto en una estructura Python
    ↓
prep_menu.py crea los menús mediante XindeX.addX()
    ↓
web_terminal.py recibe los comandos del usuario
    ↓
AccionesByUser ejecuta el método indicado en menu.txt
    ↓
el modelo consulta o modifica sus datos
```

## Ejecutar la aplicación

No abras `index.html` directamente con `file://`. PyScript necesita que los archivos se sirvan por HTTP.

Desde la raíz del proyecto:

```powershell
python servidor_local.py
```

También se puede usar:

```powershell
python -m http.server 8000
```

Después abre:

```text
http://127.0.0.1:8000/
```

La primera carga puede tardar porque el navegador debe descargar e inicializar Python.

## Archivos que hay que cambiar para usar otra clase

Para sustituir Cajas por otro modelo hay que modificar principalmente:

1. El archivo del modelo dentro de `by_user/`.
2. `by_user/acciones_by_user.py`.
3. `by_user/menu.txt`.

Solo hay que modificar `pyscript.json` si se cambia el nombre del archivo del modelo.

`web_terminal.py`, `prep_menu.py` y XindeX no deben conocer la clase concreta.

## Formato de `menu.txt`

La jerarquía se representa con cuatro espacios por nivel:

```text
Consultar tareas
    Listar tareas ► listar_tareas
Modificar tareas
    Añadir tarea ► anadir_tarea
    Modificar tarea ► modificar_tarea
```

Reglas importantes:

- Cada nivel utiliza exactamente cuatro espacios.
- No se necesitan guiones.
- `►` separa el título visible del nombre del método.
- Un elemento puede tener acción y submenús simultáneamente.
- Si no se escribe una acción, XindeX recibe `None`.
- `► None`, `► ""` y la ausencia de `►` son equivalentes.
- Una acción inexistente también se convierte en `None`.
- Una línea mal indentada se ignora y se registra en los avisos del conversor.

Ejemplo de elementos sin acción:

```text
Administración
    Opción todavía no implementada
    Otra opción ► None
```

## Relación entre el menú y `AccionesByUser`

El nombre situado después de `►` debe coincidir con un método público de `AccionesByUser`.

```text
Ver resumen ► ver_resumen
```

Debe encontrar un método llamado:

```python
def ver_resumen(self):
    ...
```

XindeX recibe ese método directamente. Por eso el comando `?` muestra `ver_resumen` y no `<lambda>`.

Si el método no existe, la opción se conserva en el menú, pero su acción queda a `None`.

## Ejemplo completo con otra clase

El siguiente ejemplo sustituye Cajas por una lista de tareas sencilla.

### 1. Crear el modelo

Se puede crear `by_user/classListaTareas.py`:

```python
class ListaTareas:
    def __init__(self):
        self.tareas = []

    def listar(self):
        return list(self.tareas)

    def anadir(self, descripcion):
        if not descripcion:
            return False
        self.tareas.append(descripcion)
        return True

    def existe(self, indice):
        return 0 <= indice < len(self.tareas)

    def modificar(self, indice, descripcion):
        if not self.existe(indice) or not descripcion:
            return False
        self.tareas[indice] = descripcion
        return True
```

Si se crea este archivo con un nombre nuevo, debe sustituirse en `pyscript.json`:

```text
./by_user/classCajasDraw.py
```

por:

```text
./by_user/classListaTareas.py
```

### 2. Preparar `acciones_by_user.py`

El módulo debe proporcionar siempre dos puntos de entrada:

- `crear_objeto()`: crea el modelo actual.
- `AccionesByUser`: ofrece los métodos escritos en `menu.txt`.

Ejemplo básico:

```python
from .classListaTareas import ListaTareas


def crear_objeto():
    return ListaTareas()


class AccionesByUser:
    def __init__(self, objeto, terminal):
        self.objeto = objeto
        self.terminal = terminal

    def listar_tareas(self):
        tareas = self.objeto.listar()
        if not tareas:
            print("No hay tareas.")
            return

        for indice, tarea in enumerate(tareas):
            print(f"{indice}: {tarea}")
```

`listar_tareas()` es una acción directa: XindeX la ejecuta y la terminal captura sus `print()`.

### 3. Acción que pide un dato

Para añadir una tarea, la terminal se encarga de preguntar y repetir. La validación permanece en el archivo del usuario:

```python
class AccionesByUser:
    # ...

    def anadir_tarea(self):
        self.terminal.ask_and_validate(
            "Introduce la descripción de la tarea:",
            self._guardar_tarea,
        )

    def _guardar_tarea(self, descripcion):
        if not self.objeto.anadir(descripcion):
            print("La descripción no puede estar vacía.")
            return False

        print("Tarea añadida.")
        return True
```

El callback devuelve:

- `True` cuando el dato es válido y termina la pregunta.
- `False` cuando debe volver a preguntarse.

El usuario puede escribir `cancelar` en cualquier pregunta.

### 4. Acción con varios pasos

Para modificar una tarea necesitamos primero el índice y después la nueva descripción:

```python
class AccionesByUser:
    # ...

    def modificar_tarea(self):
        pasos = [
            {
                "name": "indice",
                "prompt": "Introduce el índice:",
                "validator": self._validar_indice,
            },
            {
                "name": "descripcion",
                "prompt": "Introduce la nueva descripción:",
            },
        ]

        self.terminal.ask_steps(pasos, self._completar_modificacion)

    def _validar_indice(self, texto):
        if not texto.isdigit():
            print("El índice debe ser numérico.")
            return False

        if not self.objeto.existe(int(texto)):
            print("La tarea no existe.")
            return False

        return True

    def _completar_modificacion(self, respuestas):
        indice = int(respuestas["indice"])
        descripcion = respuestas["descripcion"]

        if self.objeto.modificar(indice, descripcion):
            print("Tarea modificada.")
        else:
            print("No se pudo modificar la tarea.")
```

La terminal controla el orden, la repetición y la cancelación. El archivo del usuario controla qué datos se piden y cómo se validan.

### 5. Crear el menú de tareas

Contenido de `by_user/menu.txt`:

```text
Consultar tareas
    Listar tareas ► listar_tareas
Modificar tareas
    Añadir tarea ► anadir_tarea
    Modificar tarea ► modificar_tarea
```

Los nombres deben coincidir exactamente con los métodos públicos de `AccionesByUser`.

### 6. Personalizar el título

La aplicación seguirá funcionando sin modificar `index.html`, aunque los textos visuales continuarán mencionando Cajas.

Para personalizar completamente el proyecto se pueden cambiar:

- El título utilizado al crear `XindeXWebTerminal` en `web_app.py`.
- `<title>`, `<h1>` y la descripción de `index.html`.
- Los colores de `xindex_web/css/styles.css`.

## Usar `menu.json`

`prep_menu.py` admite TXT y JSON. En JSON, `None` se escribe como `null`:

```json
[
    {
        "titulo": "Consultar tareas",
        "accion": null,
        "submenus": [
            {
                "titulo": "Listar tareas",
                "accion": "listar_tareas",
                "submenus": []
            }
        ]
    }
]
```

La aplicación utiliza por defecto `by_user/menu.txt`. Para utilizar JSON debe cambiarse `ARCHIVO_MENU` en `web_app.py`.

## Verificar cambios

Para comprobar la sintaxis de los archivos del usuario:

```powershell
python -m py_compile by_user\classCajasDraw.py by_user\acciones_by_user.py
```

Después inicia el servidor y prueba:

- Que el menú se muestra completo.
- Que `?` enseña nombres de métodos y no `<lambda>`.
- Que las acciones directas imprimen resultados.
- Que las preguntas se repiten al introducir un dato inválido.
- Que `cancelar` abandona una pregunta pendiente.
- Que las acciones no implementadas aparecen sin ejecutar ninguna función.

## Principio de diseño

```text
menu.txt decide qué opciones existen.
AccionesByUser decide qué hace cada opción.
El modelo gestiona los datos.
web_terminal.py gestiona la conversación.
prep_menu.py conecta el menú con XindeX.
web_app.py solamente crea y conecta las piezas.
```
