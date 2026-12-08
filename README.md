# XindeX Web

Aplicación web reutilizable para convertir un menú externo en un menú XindeX y ejecutar acciones Python desde el navegador mediante PyScript.

El proyecto incluye una demostración basada en `F_r_a_n_k_y`, pero el motor web no depende de esa clase. Para probar otro modelo, la mayor parte del trabajo se realiza dentro de `by_user/`.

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
│   │   ├── formulario_terminal.py
│   │   ├── validacion_datos.py
│   │   └── web_terminal.py
│   └── css/
│       └── styles.css
├── by_user/
│   ├── __init__.py
│   ├── Franky.py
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
| `xindex_web/terminal/prep_menu.py` | Lectura y conversión del menú externo. | No |
| `xindex_web/terminal/web_terminal.py` | Coordinación entre XindeX, la salida y los formularios. | No |
| `xindex_web/terminal/formulario_terminal.py` | Panel inferior genérico, campos, errores y cancelación. | No |
| `xindex_web/terminal/validacion_datos.py` | Conversión y validación genérica de los datos del formulario. | No |
| `xindex_web/css/` | Apariencia de la terminal. | Opcional |
| `by_user/Franky.py` | Modelo utilizado en la demostración actual. | Sí |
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
configurar_acciones() comparte el objeto y la terminal
    ↓
lectura de by_user/menu.txt
    ↓
prep_menu.py convierte el texto en una estructura Python
    ↓
prep_menu.py crea los menús mediante XindeX.addX()
    ↓
web_terminal.py recibe los comandos del usuario
    ↓
acciones_by_user.py ejecuta la función indicada en menu.txt
    ↓
si necesita datos, formulario_terminal.py muestra todos los campos
    ↓
validacion_datos.py convierte y valida todos los valores
    ↓
el modelo consulta o modifica sus datos
```

## Ejecutar la aplicación

No abras `index.html` directamente con `file://`. PyScript necesita que los archivos se sirvan por HTTP.

Desde la raíz del proyecto:

```powershell
python servidor_local.py
```

Este servidor desactiva la caché de los archivos locales para que PyScript no mezcle versiones diferentes durante el desarrollo.

También se puede usar:

```powershell
python -m http.server 8000
```

Si se utiliza el servidor genérico después de modificar Python, puede ser necesario recargar con `Ctrl+F5`.

Después abre:

```text
http://127.0.0.1:8000/
```

La primera carga puede tardar porque el navegador debe descargar e inicializar Python.

## Archivos que hay que cambiar para usar otra clase

Para sustituir Franky por otro modelo hay que modificar principalmente:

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
- `►` separa el título visible del nombre de la función.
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

## Relación entre el menú y `acciones_by_user.py`

El nombre situado después de `►` debe coincidir con una función del módulo `acciones_by_user.py`.

```text
Ver resumen ► ver_resumen
```

Debe encontrar un método llamado:

```python
def ver_resumen():
    ...
```

XindeX recibe esa función directamente. Por eso el comando `?` muestra `ver_resumen` y no `<lambda>`.

Si la función no existe, la opción se conserva en el menú, pero su acción queda a `None`.

## Ejemplo completo con otra clase

El siguiente ejemplo sustituye Franky por una lista de tareas sencilla.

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
./by_user/Franky.py
```

por:

```text
./by_user/classListaTareas.py
```

### 2. Preparar `acciones_by_user.py`

El módulo debe proporcionar dos puntos de entrada y las funciones del menú:

- `crear_objeto()`: crea el modelo actual.
- `configurar_acciones()`: guarda el objeto y la terminal al iniciar la aplicación.
- Funciones como `listar_tareas()`: coinciden con los nombres escritos en `menu.txt`.

Ejemplo básico:

```python
from .classListaTareas import ListaTareas


def crear_objeto():
    return ListaTareas()


_objeto = None
_terminal = None


def configurar_acciones(objeto, terminal_web):
    global _objeto, _terminal
    _objeto = objeto
    _terminal = terminal_web


def listar_tareas():
    tareas = _objeto.listar()
    if not tareas:
        print("No hay tareas.")
        return

    for indice, tarea in enumerate(tareas):
        print(f"{indice}: {tarea}")
```

`listar_tareas()` es una acción directa: XindeX la ejecuta y la terminal captura sus `print()`.

`web_app.py` ya llama a `configurar_acciones()` durante el arranque. Las variables `_objeto` y `_terminal` son internas del módulo: las funciones del usuario las utilizan, pero no es necesario modificar el motor web.

### 3. Acción que pide un dato

Para añadir una tarea, la terminal abre el panel inferior. Todas las preguntas utilizan `pedir_datos_user()`:

```python
def anadir_tarea():
    campos = [
        {
            "nombre": "descripcion",
            "etiqueta": "Descripción de la tarea",
            "tipo": str,
            "ejemplo": "Revisar el informe",
        }
    ]

    def completar(datos):
        _objeto.anadir(datos["descripcion"])
        print("Tarea añadida.")

    _terminal.pedir_datos_user(
        titulo="Añadir tarea",
        campos=campos,
        al_completar=completar,
        texto_boton="Añadir tarea",
    )
```

`datos["descripcion"]` ya es un texto validado. Si el campo obligatorio está vacío, el panel muestra el error y no ejecuta `completar()`.

Los tipos genéricos disponibles son:

| `tipo` | Resultado |
|---|---|
| `str`, `int`, `float`, `bool` | Valor simple ya convertido. |
| `list`, `tuple`, `set` | Colección escrita con sintaxis Python o separada por comas. |
| `"MATRIX"` o `"MATRIZ"` | Lista de listas; puede ser vacía, irregular o contener tipos mezclados. |
| `"BETWEEN"` | Uno de los valores declarados en `opciones`. |
| `"LITERAL"` | Interpreta `12`, `True`, `None`, listas, etc.; conserva como texto lo que no sea un literal Python. |

El usuario puede cancelar desde el panel. Si ya escribió datos, debe confirmar que quiere descartarlos.

### 4. Acción con varios pasos

Para modificar una tarea necesitamos el índice y la nueva descripción. Ambos se declaran en la misma lista y aparecen juntos:

```python
def _validar_indice(indice):
    if _objeto.existe(indice):
        return True
    return False, "La tarea no existe."


def modificar_tarea():
    campos = [
        {
            "nombre": "indice",
            "etiqueta": "Índice de la tarea",
            "tipo": int,
            "ejemplo": "0",
            "validador": _validar_indice,
        },
        {
            "nombre": "descripcion",
            "etiqueta": "Nueva descripción",
            "tipo": str,
            "ejemplo": "Publicar el informe",
        },
    ]

    def completar(datos):
        _objeto.modificar(datos["indice"], datos["descripcion"])
        print("Tarea modificada.")

    _terminal.pedir_datos_user(
        titulo="Modificar tarea",
        campos=campos,
        al_completar=completar,
        descripcion="Actualiza una tarea existente.",
        texto_boton="Guardar cambios",
    )
```

Primero se convierte `indice` a `int` y después se ejecuta la validación específica. La terminal presenta el mensaje junto al campo y mantiene abierto el panel si el índice no existe.

Las claves principales de cada campo son:

- `nombre`: clave con la que llegará el dato al callback.
- `etiqueta`: texto visible en el formulario.
- `tipo`: conversión que se aplicará.
- `ejemplo`: ayuda visible para el usuario.
- `obligatorio`: vale `True` por defecto.
- `valor_inicial`: contenido inicial del control.
- `opciones`: valores de un selector.
- `validador`: regla específica opcional del proyecto.

### 5. Crear el menú de tareas

Contenido de `by_user/menu.txt`:

```text
Consultar tareas
    Listar tareas ► listar_tareas
Modificar tareas
    Añadir tarea ► anadir_tarea
    Modificar tarea ► modificar_tarea
```

Los nombres deben coincidir exactamente con las funciones de `acciones_by_user.py`.

### 6. Personalizar el título

La aplicación seguirá funcionando sin modificar `index.html`, aunque los textos visuales continuarán mencionando Franky.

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
python -m py_compile by_user\Franky.py by_user\acciones_by_user.py
```

Después inicia el servidor y prueba:

- Que el menú se muestra completo.
- Que `?` enseña nombres de métodos y no `<lambda>`.
- Que las acciones directas imprimen resultados.
- Que los campos inválidos muestran su error sin cerrar el panel.
- Que cancelar anula el comando y pide confirmación si hay datos escritos.
- Que las acciones no implementadas aparecen sin ejecutar ninguna función.

## Principio de diseño

```text
menu.txt decide qué opciones existen.
acciones_by_user.py decide qué hace cada opción.
El modelo gestiona los datos.
web_terminal.py coordina la conversación.
formulario_terminal.py gestiona la entrada visual de datos.
prep_menu.py conecta el menú con XindeX.
web_app.py solamente crea y conecta las piezas.
```
