from by_user import acciones_by_user as ACCIONES
from xindex_web.terminal.prep_menu import class_txt_to_menu
from xindex_web.terminal.web_terminal import XindeXWebTerminal


""" Mantiene el nombre web_app.py para que no tengas que modificar index.html.
La estructura se lee desde menu.txt y acciones_by_user aporta las funciones.
"""

# 1. Instanciamos la terminal genérica y el objeto de negocio
terminal = XindeXWebTerminal(title="Franky Web")
OBJETO = ACCIONES.crear_objeto()


# 2. El proveedor expone métodos con los mismos nombres escritos en menu.txt
acciones_usuario = ACCIONES.AccionesByUser(OBJETO, terminal)


# 3. Ejemplo usado si el archivo externo no esta disponible
ARCHIVO_MENU = "by_user/menu.txt"
MENU_EJEMPLO = """Menu principal
    Primera opcion ► primera_accion
    Submenu de ejemplo
        Segunda opcion ► segunda_accion"""


def cargar_estructura_menu() -> tuple[list[dict], str]:
    """Carga menu.txt o devuelve un menu minimo con instrucciones."""
    conversor = class_txt_to_menu()

    try:
        estructura = conversor.interpretar_menu_externo(ARCHIVO_MENU)
    except FileNotFoundError:
        mensaje = (
            f"No se encontro el archivo externo {ARCHIVO_MENU}.\n"
            "Puedes crear uno usando este formato:\n\n"
            f"{MENU_EJEMPLO}\n\n"
        )
        return conversor.texto_a_estructura(MENU_EJEMPLO), mensaje

    mensaje = ""
    if conversor.avisos:
        mensaje = "AVISOS DEL MENU EXTERNO\n" + "\n".join(conversor.avisos) + "\n\n"

    return estructura, mensaje


# 4. Interpretamos el archivo, construimos XindeX y arrancamos la terminal
estructura_menu, mensaje_inicio = cargar_estructura_menu()
conversor_menu = class_txt_to_menu()
conversor_menu.puente_to_menu(
    estructura_menu,
    terminal.menu,
    acciones_usuario,
)


def mostrar_mensaje_inicio() -> None:
    """Muestra avisos o el ejemplo del menu cuando sean necesarios."""
    if mensaje_inicio:
        print(mensaje_inicio)


terminal.start(init_callback=mostrar_mensaje_inicio)
