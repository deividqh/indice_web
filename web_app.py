import acciones_cajas as ACCIONES
from web_terminal import XindeXWebTerminal


# 1. Instanciamos la terminal genérica y el objeto de negocio
terminal = XindeXWebTerminal(title="Cajas Web")
CAJAS = ACCIONES.crear_cajas()


# 2. Funciones auxiliares para flujos interactivos de varios pasos
def pedir_y_validar_dato(prompt: str, accion_fn) -> None:
    """Patrón reutilizable para consultas de un solo paso."""

    def _procesar(entrada: str) -> None:
        exito = accion_fn(CAJAS, entrada.strip())
        if not exito:
            # Si falla la validación, volvemos a pedir el dato
            terminal.ask_user(prompt, _procesar)

    terminal.ask_user(prompt, _procesar)


def iniciar_actualizacion() -> None:
    """Flujo de dos pasos: primero pide la clave y luego el nuevo valor."""

    def _paso_1_clave(entrada_clave: str) -> None:
        clave = entrada_clave.strip()
        if not ACCIONES.validar_clave(CAJAS, clave):
            terminal.ask_user("Vuelve a introducir una clave válida:", _paso_1_clave)
            return

        print(f"Clave seleccionada: {clave}")

        def _paso_2_valor(nuevo_valor: str) -> None:
            ACCIONES.actualizar_valor(CAJAS, clave, nuevo_valor)

        terminal.ask_user("Introduce el nuevo valor:", _paso_2_valor)

    terminal.ask_user("Introduce la clave que quieres actualizar:", _paso_1_clave)


# 3. Estructura declarativa del menú de Cajas
MENU_CAJAS = [
    {
        "titulo": "MenuPpal",
        "padre": None,
        "ipadre": None,
        "items": [
            ("Conocer la estructura", None),
            ("Consultar la estructura", None),
            ("Modificar los valores", None),
            ("Recorridos e impresión", None),
            ("Pruebas completas", None),
        ],
    },
    {
        "titulo": "Menu_Estructura",
        "padre": "MenuPpal",
        "ipadre": "Conocer la estructura",
        "items": [
            ("Ver estructura de ejemplo", lambda: ACCIONES.ver_estructura_ejemplo(CAJAS)),
            ("Ver resumen", lambda: ACCIONES.ver_resumen_estructura(CAJAS)),
            ("Ver claves planas", lambda: ACCIONES.ver_claves_planas(CAJAS)),
            ("Ver índice clave-posición", lambda: ACCIONES.ver_indice_clave_posicion(CAJAS)),
            ("Ver valores actuales", lambda: ACCIONES.ver_valores_actuales(CAJAS)),
            ("Ver estado completo del objeto", lambda: ACCIONES.ver_estado_completo(CAJAS)),
        ],
    },
    {
        "titulo": "Menu_Consultas",
        "padre": "MenuPpal",
        "ipadre": "Consultar la estructura",
        "items": [
            (
                "Obtener fila",
                lambda: pedir_y_validar_dato("Introduce el índice de la fila", ACCIONES.obtener_fila),
            ),
            (
                "Buscar posición de una clave",
                lambda: pedir_y_validar_dato(
                    "Introduce la clave, por ejemplo c:0", ACCIONES.buscar_posicion
                ),
            ),
            (
                "Obtener item por posición",
                lambda: pedir_y_validar_dato(
                    "Introduce una ruta, por ejemplo 0.1.0.1", ACCIONES.obtener_item_por_posicion
                ),
            ),
            (
                "Obtener valor por clave",
                lambda: pedir_y_validar_dato(
                    "Introduce la clave que quieres consultar", ACCIONES.obtener_valor_por_clave
                ),
            ),
            (
                "Obtener valor por índice",
                lambda: pedir_y_validar_dato(
                    "Introduce el índice de la clave", ACCIONES.obtener_valor_por_indice
                ),
            ),
        ],
    },
    {
        "titulo": "Menu_Valores",
        "padre": "MenuPpal",
        "ipadre": "Modificar los valores",
        "items": [
            ("Actualizar un valor", iniciar_actualizacion),
            ("Inicializar valores a None", lambda: ACCIONES.iniciar_valores_caja(CAJAS)),
            ("Restaurar valores originales", lambda: ACCIONES.restaurar_valores_originales(CAJAS)),
            ("Ver valores actuales", lambda: ACCIONES.ver_valores_actuales(CAJAS)),
        ],
    },
    {
        "titulo": "Menu_Recorridos",
        "padre": "MenuPpal",
        "ipadre": "Recorridos e impresión",
        "items": [
            ("Ver base recursiva", lambda: ACCIONES.ver_base_recursiva(CAJAS)),
            ("Ver datos recursivos", lambda: ACCIONES.obtener_datos_recursivos(CAJAS)),
            ("Imprimir tabla de datos", lambda: ACCIONES.imprimir_tabla_datos(CAJAS)),
        ],
    },
    {
        "titulo": "Menu_Pruebas",
        "padre": "MenuPpal",
        "ipadre": "Pruebas completas",
        "items": [
            ("Ejecutar prueba completa automática", lambda: ACCIONES.ejecutar_pruebas_completas(CAJAS)),
        ],
    },
]

# 4. Registramos el menú y arrancamos la terminal web
terminal.build_menu_from_structure(MENU_CAJAS)
terminal.start()
