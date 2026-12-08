from typing import Any

from .Franky import F_r_a_n_k_y


def crear_objeto() -> F_r_a_n_k_y:
    """Crea el tablero Franky usado durante toda la sesion web."""
    dimension = "8x10"
    head_datapush="Mensaje Head: (Opcional pero recomendado)"
    pie_datapush="Mensaje Pie: (Opcional pero recomendado)"
    pad_x = 5
    return F_r_a_n_k_y( dimension="8x10", head_datapush=head_datapush, pie_datapush=pie_datapush, pad_x=5, )


_objeto: F_r_a_n_k_y | None = None
_terminal: Any = None


def configurar_acciones(objeto: F_r_a_n_k_y, terminal_web: Any) -> None:
    """Guarda las dos dependencias que compartirán las funciones del menú."""
    global _objeto, _terminal

    if objeto is None:
        raise ValueError("El objeto de trabajo no puede ser None.")
    if not callable(getattr(terminal_web, "pedir_datos_user", None)):
        raise TypeError("La terminal debe contener pedir_datos_user().")

    # ■ WEB_APP CONFIGURA EL CONTEXTO UNA SOLA VEZ AL INICIAR.
    _objeto = objeto
    _terminal = terminal_web


def _reemplazar_objeto(nuevo_objeto: F_r_a_n_k_y) -> None:
    """Sustituye el objeto activo cuando una acción crea un tablero nuevo."""
    global _objeto
    _objeto = nuevo_objeto


# ■ INFORMACION Y CREACION
def info_TABLERO() -> None:
    print(
        "FRANKY representa un tablero formado por celdas.\n"
        "Permite crear e inicializar tableros, imprimirlos, consultar valores, "
        f"• El tablero actual tiene dimension {_objeto.dimension}.\n"
        "• Inserta datos en el Tablero\n"
        "• Luego Vuelve a Imprimir y Juega con todas las Opciones que hay.\n\n"
        "...Cada accion que necesita datos los solicita en esta misma terminal."
    )

def info_begin() -> None:
    print(
        "COMO EMPEZAR\n"
        f"El tablero actual tiene dimension {_objeto.dimension}.\n"
        "Empieza Imprimiendo el tablero con cualquier accion VER. \n"
        "Luego Inserta datos en el Tablero\n"
        "Luego Vuelve a Imprimir y Juega con todas las Opciones que hay.\n"
        "Cada accion que necesita datos los solicita en esta misma terminal.\n"
        ""
    )


def crear_tablero() -> None:
    campos = [
        {"nombre": "filas", "etiqueta": "Número de filas", "tipo": int, "ejemplo": "8"},
        {"nombre": "columnas", "etiqueta": "Número de columnas", "tipo": int, "ejemplo": "10"},
        {"nombre": "pad", "etiqueta": "Pad derecho", "tipo": int, "valor_inicial": "5", "ejemplo": "5"},
        {"nombre": "head", "etiqueta": "Mensaje de cabecera", "tipo": str, "ejemplo": "Mi tablero", "obligatorio": False, "limpiar": False},
        {"nombre": "pie", "etiqueta": "Mensaje del pie", "tipo": str, "ejemplo": "Fin del tablero", "obligatorio": False, "limpiar": False},
        {"nombre": "confirmar", "etiqueta": "Confirmar creación", "tipo": bool, "valor_inicial": "si", "opciones": [{"valor": "si", "etiqueta": "Sí, crear el tablero"}, {"valor": "no", "etiqueta": "No, cancelar"}]},
    ]

    def completar(datos: dict[str, Any]) -> None:
        if not datos["confirmar"]:
            print("Creacion cancelada.")
            return
        nuevo_objeto = F_r_a_n_k_y(
            dimension=f"{datos['filas']}x{datos['columnas']}",
            head_datapush=datos["head"] or None,
            pie_datapush=datos["pie"] or None,
            pad_x=datos["pad"],
        )
        _reemplazar_objeto(nuevo_objeto)
        print(f"Tablero Franky creado: {nuevo_objeto.dimension}.")

    _terminal.pedir_datos_user(
        titulo="Crear tablero Franky",
        campos=campos,
        al_completar=completar,
        descripcion="Crea un tablero nuevo y sustituye el tablero actual.",
        texto_boton="Crear tablero",
    )

def iniciar_tablero() -> None:
    campos = [
        {
            "nombre": "valor",
            "etiqueta": "Valor inicial para todas las celdas",
            "tipo": "LITERAL",
            "ejemplo": "-",
            "obligatorio": False,
            "valor_por_defecto": "",
        },
        {
            "nombre": "confirmar",
            "etiqueta": "Confirmar inicialización",
            "tipo": bool,
            "valor_inicial": "si",
            "opciones": [
                {"valor": "si", "etiqueta": "Sí, inicializar"},
                {"valor": "no", "etiqueta": "No, cancelar"},
            ],
        },
    ]

    def completar(datos: dict[str, Any]) -> None:
        if not datos["confirmar"]:
            print("Inicializacion cancelada.")
            return
        _objeto.iniciar(valor=datos["valor"])
        print("Tablero inicializado.")

    _terminal.pedir_datos_user(
        titulo="Inicializar tablero",
        campos=campos,
        al_completar=completar,
        descripcion="Coloca el mismo valor inicial en todas las celdas.",
        texto_boton="Inicializar",
    )

def mode_excel() -> None:
    def completar(datos: dict[str, Any]) -> None:
        activo = _objeto.set_excel(b_excel=datos["activo"])
        print(f"Modo Excel {'activado' if activo else 'desactivado'}.")

    _terminal.pedir_datos_user(
        titulo="Cambiar modo Excel",
        campos=[
            {
                "nombre": "activo",
                "etiqueta": "Estado del modo Excel",
                "tipo": bool,
                "valor_inicial": "si",
                "opciones": [
                    {"valor": "si", "etiqueta": "Activado"},
                    {"valor": "no", "etiqueta": "Desactivado"},
                ],
            }
        ],
        al_completar=completar,
        descripcion="Activa o desactiva las referencias de filas y columnas.",
        texto_boton="Cambiar modo",
    )

# ■ IMPRESION
def info_IMPRIMIR() -> None:
    print(
        "IMPRIMIR\n"
        "MAX ajusta cada columna al contenido; \nLITERAL usa ancho de columna 0; \n"
        "FIXED usa un ancho de columna fijo ; \nLISTA permite un ancho por columna.\n"
        "Desde/Hasta permite imprimir un rango de filas y columnas con las opciones anteriores."
    )

def print_max() -> None:
    def completar(datos: dict[str, Any]) -> bool:
        _objeto.imprimir(sp_between=datos["espacio"])
        return True

    _terminal.pedir_datos_user(
        titulo="Imprimir modo MAX",
        campos=[ { "nombre": "espacio", "etiqueta": "Espacio entre columnas","tipo": int,"ejemplo": "2", } ],
        al_completar=completar,
        texto_boton="Imprimir",
    )

def print_literal() -> None:
    def completar(datos: dict[str, Any]) -> None:
        _objeto.imprimir(ancho_columna=0, sp_between=datos["espacio"])

    _terminal.pedir_datos_user(
        titulo="Imprimir modo literal o mosaico",
        campos=[ { "nombre": "espacio", "etiqueta": "Espacio entre columnas", "tipo": int, "ejemplo": "1", } ],
        al_completar=completar,
        texto_boton="Imprimir",
    )

def print_fixed() -> None:
    campos = [
        {"nombre": "ancho", "etiqueta": "Ancho fijo de las columnas", "tipo": int, "ejemplo": "8"},
        {"nombre": "espacio", "etiqueta": "Espacio entre columnas", "tipo": int, "ejemplo": "2"},
    ]

    def completar(datos: dict[str, Any]) -> None:
        _objeto.imprimir(
            ancho_columna=datos["ancho"],
            sp_between=datos["espacio"],
        )

    _terminal.pedir_datos_user(
        titulo="Imprimir modo FIXED",
        campos=campos,
        al_completar=completar,
        descripcion="Aplica el mismo ancho a todas las columnas.",
        texto_boton="Imprimir",
    )

def print_personal() -> None:
    campos = [
        {"nombre": "anchos", "etiqueta": "Lista de anchos", "tipo": list, "ejemplo": "3, 5, 8"},
        {"nombre": "resto", "etiqueta": "Ancho del resto (opcional)", "tipo": int, "ejemplo": "6", "obligatorio": False},
        {"nombre": "espacio", "etiqueta": "Espacio entre columnas", "tipo": int, "ejemplo": "2"},
    ]

    def completar(datos: dict[str, Any]) -> None:
        _objeto.imprimir(
            lista=[int(ancho) for ancho in datos["anchos"]],
            ancho_columna=datos["resto"],
            sp_between=datos["espacio"],
        )

    _terminal.pedir_datos_user(
        titulo="Imprimir con lista de anchos",
        campos=campos,
        al_completar=completar,
        descripcion="Define anchos particulares para las primeras columnas.",
        texto_boton="Imprimir",
    )

def print_from_to() -> None:
    campos = [
        {"nombre": "desde", "etiqueta": "Fila inicial (opcional)", "tipo": int, "ejemplo": "0", "obligatorio": False},
        {"nombre": "hasta", "etiqueta": "Fila final (opcional)", "tipo": int, "ejemplo": "5", "obligatorio": False},
        {"nombre": "anchos", "etiqueta": "Lista de anchos (opcional)", "tipo": list, "ejemplo": "3, 5, 8", "obligatorio": False},
        {"nombre": "ancho", "etiqueta": "Ancho fijo (opcional)", "tipo": int, "ejemplo": "8", "obligatorio": False},
        {"nombre": "espacio", "etiqueta": "Espacio entre columnas", "tipo": int, "ejemplo": "2"},
    ]

    def completar(datos: dict[str, Any]) -> None:
        _objeto.imprimir(
            fila_from=datos["desde"] if datos["desde"] is not None else 0,
            fila_to=datos["hasta"],
            lista=[int(ancho) for ancho in datos["anchos"]] if datos["anchos"] else None,
            ancho_columna=datos["ancho"],
            sp_between=datos["espacio"],
        )

    _terminal.pedir_datos_user(
        titulo="Imprimir desde una fila hasta otra",
        campos=campos,
        al_completar=completar,
        descripcion="Combina el intervalo de filas con las opciones de anchura.",
        texto_boton="Imprimir",
    )

# ■ CONSULTAS GET
def info_GETTING() -> None:
    print(
        "GET permite obtener celdas o valores por nombre, fila, columna "
        "y rangos de filas o columnas. Los indices empiezan en 0."
    )

def get_celda() -> None:
    campos = [
        {"nombre": "celda", "etiqueta": "Nombre de celda", "tipo": str, "ejemplo": "B:2"},
        {
            "nombre": "tipo",
            "etiqueta": "Resultado que quieres obtener",
            "tipo": "BETWEEN",
            "valor_inicial": "1",
            "opciones": [
                {"valor": "1", "etiqueta": "Valor de la celda"},
                {"valor": "2", "etiqueta": "Objeto Celda"},
            ],
        },
    ]

    def completar(datos: dict[str, Any]) -> None:
        resultado = _objeto.getting(celda=datos["celda"], b_valor=datos["tipo"] == "1")
        print(resultado if resultado is not None else "Celda no encontrada.")

    _terminal.pedir_datos_user(
        titulo="Obtener valor u objeto por celda",
        campos=campos,
        al_completar=completar,
        descripcion="Consulta una celda utilizando su nombre.",
        texto_boton="Obtener",
    )

def get_fila_columna() -> None:
    campos = [
        {"nombre": "fila", "etiqueta": "Fila", "tipo": int, "ejemplo": "2"},
        {"nombre": "columna", "etiqueta": "Columna (número o letra)", "tipo": "LITERAL", "ejemplo": "B"},
    ]

    def completar(datos: dict[str, Any]) -> None:
        resultado = _objeto.getting(
            fila=datos["fila"], columna=datos["columna"], b_valor=False
        )
        print(resultado if resultado is not None else "Celda no encontrada.")

    _terminal.pedir_datos_user(
        titulo="Obtener celda por fila y columna",
        campos=campos,
        al_completar=completar,
        texto_boton="Obtener",
    )

def get_fila() -> None:
    campos = [
        {"nombre": "desde", "etiqueta": "Fila inicial", "tipo": int, "ejemplo": "0"},
        {"nombre": "hasta", "etiqueta": "Fila final", "tipo": int, "ejemplo": "3"},
    ]

    def completar(datos: dict[str, Any]) -> None:
        print(_objeto.getting(
            fila=datos["desde"], fila_to=datos["hasta"], b_valor=True
        ))

    _terminal.pedir_datos_user(
        titulo="Obtener filas",
        campos=campos,
        al_completar=completar,
        texto_boton="Obtener",
    )

def get_columna() -> None:
    campos = [
        {"nombre": "desde", "etiqueta": "Columna inicial", "tipo": int, "ejemplo": "0"},
        {"nombre": "hasta", "etiqueta": "Columna final", "tipo": int, "ejemplo": "3"},
    ]

    def completar(datos: dict[str, Any]) -> None:
        print(_objeto.getting(
            columna=datos["desde"], columna_to=datos["hasta"], b_valor=True
        ))

    _terminal.pedir_datos_user(
        titulo="Obtener columnas",
        campos=campos,
        al_completar=completar,
        texto_boton="Obtener",
    )

def get_matriz_values() -> None:
    print(_objeto.get_values())

# ■ ESCRITURA PUSH
def info_push() -> None:
    print(
        "PUSH introduce valores, listas o matrices desde una celda. "
        "Las listas pueden escribirse en horizontal (X) o vertical (Y)."
    )

def matriz_to_tablero() -> None:
    campos = [
        {"nombre": "celda", "etiqueta": "Celda inicial", "tipo": str, "ejemplo": "A:0"},
        {"nombre": "matriz", "etiqueta": "Matriz", "tipo": "MATRIX", "ejemplo": "[[1, 2], [3, 4]]"},
    ]

    def completar(datos: dict[str, Any]) -> None:
        _objeto.push(data_push=datos["matriz"], celda_inicio=datos["celda"])
        _objeto.imprimir(ancho_columna=0, sp_between=0)

    _terminal.pedir_datos_user(
        titulo="Insertar matriz",
        campos=campos,
        al_completar=completar,
        descripcion="Escribe una lista de listas y elige su celda inicial.",
        texto_boton="Insertar matriz",
    )

def push_lista() -> None:
    campos = [
        {"nombre": "lista", "etiqueta": "Lista", "tipo": list, "ejemplo": "1, 2, 3"},
        {"nombre": "celda", "etiqueta": "Celda inicial", "tipo": str, "ejemplo": "A:0"},
        {
            "nombre": "eje",
            "etiqueta": "Dirección",
            "tipo": "BETWEEN",
            "valor_inicial": "X",
            "opciones": [
                {"valor": "X", "etiqueta": "X — Horizontal"},
                {"valor": "Y", "etiqueta": "Y — Vertical"},
            ],
        },
    ]

    def completar(datos: dict[str, Any]) -> None:
        _objeto.push(
            data_push=datos["lista"], celda_inicio=datos["celda"],
            b_lineal=True, eje=datos["eje"],
        )

    _terminal.pedir_datos_user(
        titulo="Insertar lista",
        campos=campos,
        al_completar=completar,
        descripcion="Introduce una lista en horizontal o vertical.",
        texto_boton="Insertar lista",
    )

def push_valor_over_fila() -> None:
    campos = [
        {"nombre": "fila", "etiqueta": "Fila", "tipo": int, "ejemplo": "2"},
        {"nombre": "valor", "etiqueta": "Valor", "tipo": "LITERAL", "ejemplo": "Pendiente"},
    ]

    def completar(datos: dict[str, Any]) -> None:
        celda = _objeto.getting(celda=f"{_objeto.celda_inicio.letra}:{datos['fila']}")
        if not celda:
            print("Fila no encontrada.")
            return
        _objeto.push(
            data_push=datos["valor"], celda_inicio=celda.nombre_celda,
            b_lineal=False, eje="X", repetir=True,
        )

    _terminal.pedir_datos_user(
        titulo="Repetir valor sobre una fila",
        campos=campos,
        al_completar=completar,
        texto_boton="Insertar valor",
    )

def push_valor_over_columna() -> None:
    campos = [
        {"nombre": "columna", "etiqueta": "Columna", "tipo": int, "ejemplo": "2"},
        {"nombre": "valor", "etiqueta": "Valor", "tipo": "LITERAL", "ejemplo": "Pendiente"},
    ]

    def completar(datos: dict[str, Any]) -> None:
        celda = _objeto.getting(columna=datos["columna"], fila=0)
        if not celda:
            print("Columna no encontrada.")
            return
        _objeto.push(
            data_push=datos["valor"], celda_inicio=celda.nombre_celda,
            b_lineal=False, eje="Y", repetir=True,
        )

    _terminal.pedir_datos_user(
        titulo="Repetir valor sobre una columna",
        campos=campos,
        al_completar=completar,
        texto_boton="Insertar valor",
    )

def push_celda() -> None:
    campos = [
        {"nombre": "celda", "etiqueta": "Celda inicial", "tipo": str, "ejemplo": "C:3"},
        {"nombre": "valor", "etiqueta": "Valor", "tipo": "LITERAL", "ejemplo": "Hola Franky"},
        {
            "nombre": "modo",
            "etiqueta": "Tratamiento del texto",
            "tipo": "BETWEEN",
            "valor_inicial": "C",
            "opciones": [
                {"valor": "C", "etiqueta": "Conservar la cadena"},
                {"valor": "L", "etiqueta": "Separar el texto"},
            ],
        },
    ]

    def completar(datos: dict[str, Any]) -> None:
        _objeto.push(
            data_push=datos["valor"],
            celda_inicio=datos["celda"],
            b_lineal=datos["modo"] == "L",
        )

    _terminal.pedir_datos_user(
        titulo="Insertar valor por nombre de celda",
        campos=campos,
        al_completar=completar,
        texto_boton="Insertar valor",
    )

def push_fila_columna() -> None:
    campos = [
        {"nombre": "fila", "etiqueta": "Fila", "tipo": int, "ejemplo": "2"},
        {"nombre": "columna", "etiqueta": "Columna", "tipo": int, "ejemplo": "3"},
        {"nombre": "valor", "etiqueta": "Valor", "tipo": "LITERAL", "ejemplo": "Hola"},
    ]

    def completar(datos: dict[str, Any]) -> None:
        celda = _objeto.getting(fila=datos["fila"], columna=datos["columna"])
        if not celda:
            print("Celda no encontrada.")
            return
        _objeto.push(
            data_push=datos["valor"], celda_inicio=celda.nombre_celda, b_lineal=False
        )

    _terminal.pedir_datos_user(
        titulo="Insertar valor por fila y columna",
        campos=campos,
        al_completar=completar,
        texto_boton="Insertar valor",
    )

# ■ BORRADO
def info_DEL() -> None:
    print("DEL repone el valor inicial de una celda, una fila o una columna.")

def del_celda() -> None:
    campos = [
        {"nombre": "fila", "etiqueta": "Fila a borrar", "tipo": int, "ejemplo": "2"},
        {"nombre": "columna", "etiqueta": "Columna a borrar (número o letra)", "tipo": "LITERAL", "ejemplo": "B"},
    ]

    def completar(datos: dict[str, Any]) -> None:
        _objeto.delete(fila=datos["fila"], columna=datos["columna"])

    _terminal.pedir_datos_user(
        titulo="Borrar una celda",
        campos=campos,
        al_completar=completar,
        descripcion="La celda recuperará el valor inicial del tablero.",
        texto_boton="Borrar celda",
    )

def del_fila() -> None:
    campos = [
        {"nombre": "fila", "etiqueta": "Fila a borrar", "tipo": int, "ejemplo": "2"},
        {
            "nombre": "confirmar",
            "etiqueta": "Confirmar borrado",
            "tipo": bool,
            "valor_inicial": "no",
            "opciones": [
                {"valor": "no", "etiqueta": "No, conservar la fila"},
                {"valor": "si", "etiqueta": "Sí, borrar la fila"},
            ],
        },
    ]

    def completar(datos: dict[str, Any]) -> None:
        if datos["confirmar"]:
            _objeto.delete(fila=datos["fila"])
            print("Fila borrada.")
        else:
            print("Borrado cancelado.")

    _terminal.pedir_datos_user(
        titulo="Borrar una fila",
        campos=campos,
        al_completar=completar,
        descripcion="Todos sus valores volverán al valor inicial.",
        texto_boton="Aplicar",
    )

def del_columna() -> None:
    campos = [
        {"nombre": "columna", "etiqueta": "Columna a borrar (número o letra)", "tipo": "LITERAL", "ejemplo": "B"},
        {
            "nombre": "confirmar",
            "etiqueta": "Confirmar borrado",
            "tipo": bool,
            "valor_inicial": "no",
            "opciones": [
                {"valor": "no", "etiqueta": "No, conservar la columna"},
                {"valor": "si", "etiqueta": "Sí, borrar la columna"},
            ],
        },
    ]

    def completar(datos: dict[str, Any]) -> None:
        if not datos["confirmar"]:
            print("Borrado cancelado.")
            return
        celda = _objeto.get_celda(fila=0, columna=datos["columna"])
        if not celda:
            print("Columna no encontrada.")
            return
        _objeto.delete(columna=celda.columna)
        print("Columna borrada.")

    _terminal.pedir_datos_user(
        titulo="Borrar una columna",
        campos=campos,
        al_completar=completar,
        descripcion="Todos sus valores volverán al valor inicial.",
        texto_boton="Aplicar",
    )

# ■ RANGOS
def info_RANGO() -> None:
    print(
        "Un rango agrupa celdas con nombre, celda inicial y dimension. "
        "Puede consultarse, imprimirse, eliminarse y sincronizarse con PULL."
    )

def crear_rango() -> None:
    campos = [
        {"nombre": "nombre", "etiqueta": "Nombre del rango", "tipo": str, "ejemplo": "zona_ventas"},
        {"nombre": "celda", "etiqueta": "Celda inicial", "tipo": str, "ejemplo": "A:0"},
        {"nombre": "dimension", "etiqueta": "Dimensión o celda final", "tipo": str, "ejemplo": "3x4 o M:8"},
    ]

    def completar(datos: dict[str, Any]) -> None:
        rango = _objeto.crear_rango(
            nombre=datos["nombre"], celda_inicio=datos["celda"], dimension=datos["dimension"]
        )
        print("Rango creado." if rango else "No se pudo crear el rango.")

    _terminal.pedir_datos_user(
        titulo="Crear rango",
        campos=campos,
        al_completar=completar,
        descripcion="Crea un rango con nombre dentro del tablero actual.",
        texto_boton="Crear rango",
    )

def buscar_rango() -> None:
    def completar(datos: dict[str, Any]) -> None:
        nombre = datos["nombre"]
        resultado = _objeto if not nombre else _objeto.buscar_rango(nombre_rango=nombre)
        print(resultado if resultado else "Rango no encontrado.")

    _terminal.pedir_datos_user(
        titulo="Buscar rango",
        campos=[
            {
                "nombre": "nombre",
                "etiqueta": "Nombre del rango",
                "tipo": str,
                "ejemplo": "zona_ventas",
                "obligatorio": False,
                "valor_por_defecto": "",
            }
        ],
        al_completar=completar,
        texto_boton="Buscar",
    )

def delete_rango() -> None:
    def completar(datos: dict[str, Any]) -> None:
        resultado = _objeto.delete(rango=datos["nombre"], b_rango=True)
        print(resultado if resultado else "Rango no encontrado.")

    _terminal.pedir_datos_user(
        titulo="Eliminar rango",
        campos=[
            {"nombre": "nombre", "etiqueta": "Nombre del rango a eliminar", "tipo": str, "ejemplo": "zona_ventas"}
        ],
        al_completar=completar,
        texto_boton="Eliminar rango",
    )

def print_rango() -> None:
    def completar(datos: dict[str, Any]) -> bool:
        rango = _objeto.buscar_rango(nombre_rango=datos["nombre"])
        if not rango:
            print("Rango no encontrado.")
            return False
        rango.imprimir(sp_between=2)
        return True

    _terminal.pedir_datos_user(
        titulo="Imprimir rango",
        campos=[
            {"nombre": "nombre", "etiqueta": "Nombre del rango a imprimir", "tipo": str, "ejemplo": "zona_ventas"}
        ],
        al_completar=completar,
        texto_boton="Imprimir",
    )

def ver_info_rangos() -> None:
    campos = [
        {"nombre": "nombre", "etiqueta": "Nombre exacto (opcional)", "tipo": str, "ejemplo": "zona_ventas", "obligatorio": False, "valor_por_defecto": ""},
        {"nombre": "like", "etiqueta": "Filtro parcial LIKE (opcional)", "tipo": str, "ejemplo": "zona", "obligatorio": False, "valor_por_defecto": ""},
        {"nombre": "flag", "etiqueta": "Flag (opcional)", "tipo": str, "ejemplo": "ROW_SYS", "obligatorio": False, "valor_por_defecto": ""},
    ]

    def completar(datos: dict[str, Any]) -> None:
        _objeto.ver_rangos(
            nombre_rango=datos["nombre"], like_name=datos["like"], flag=datos["flag"]
        )

    _terminal.pedir_datos_user(
        titulo="Ver información de rangos",
        campos=campos,
        al_completar=completar,
        descripcion="Puedes usar uno de los filtros o dejarlos todos vacíos.",
        texto_boton="Consultar",
    )

def pull() -> None:
    def completar(datos: dict[str, Any]) -> None:
        if datos["nombre"]:
            _objeto.pull(rango=datos["nombre"])
        else:
            _objeto.pull_all()
        print("Datos enviados al rango o rangos seleccionados.")

    _terminal.pedir_datos_user(
        titulo="Llevar datos a rango",
        campos=[
            {
                "nombre": "nombre",
                "etiqueta": "Nombre del rango",
                "tipo": str,
                "ejemplo": "zona_ventas",
                "obligatorio": False,
                "valor_por_defecto": "",
            }
        ],
        al_completar=completar,
        descripcion="Si lo dejas vacío se actualizarán todos los rangos.",
        texto_boton="Actualizar",
    )

# ■ MISCELANEA (sin opciones de color)
def push_masivo() -> None:
    matriz = [[False, None, "Kun"], [4, 5.5, 6, "Ey You"], [True, 1, "Vygostsky"]]

    def completar(datos: dict[str, Any]) -> None:
        _objeto.push(data_push=matriz, celda_inicio=datos["celda"])
        print(f"Matriz insertada: {matriz}")
        _objeto.imprimir(ancho_columna=0, sp_between=0)

    _terminal.pedir_datos_user(
        titulo="Push masivo de ejemplo",
        campos=[
            {"nombre": "celda", "etiqueta": "Celda inicial para la matriz", "tipo": str, "ejemplo": "A:0"}
        ],
        al_completar=completar,
        texto_boton="Insertar ejemplo",
    )

def get_datos_generales() -> None:
    print(f"Ultima fila usada: {_objeto.last_fila_used()}")
    print(f"Ultima columna usada: {_objeto.get_last_columna_used()}")
    print(f"Maximos por columna: {_objeto.get_lst_max_columnas()}")
    print(f"Longitudes por fila: {_objeto.get_lstlen_valores_xfila()}")

def cambia_cabecera() -> None:
    def completar(datos: dict[str, Any]) -> None:
        if not datos["cabecera"]:
            print("Cabecera sin cambios.")
            return
        _objeto.set_head(data_push=datos["cabecera"])
        print("Cabecera actualizada.")

    _terminal.pedir_datos_user(
        titulo="Cambiar cabecera",
        campos=[
            {
                "nombre": "cabecera",
                "etiqueta": "Nueva cabecera",
                "tipo": str,
                "ejemplo": "Resumen de ventas",
                "obligatorio": False,
                "valor_por_defecto": "",
            }
        ],
        al_completar=completar,
        texto_boton="Cambiar cabecera",
    )

def cambia_pie() -> None:
    def completar(datos: dict[str, Any]) -> None:
        if datos["pie"] is None:
            print("Pie sin cambios.")
            return
        _objeto.set_pie(data_push=datos["pie"])
        print("Pie actualizado.")

    _terminal.pedir_datos_user(
        titulo="Cambiar pie",
        campos=[
            {
                "nombre": "pie",
                "etiqueta": "Nuevo pie",
                "tipo": list,
                "ejemplo": "Página 1, Fin",
                "obligatorio": False,
            }
        ],
        al_completar=completar,
        descripcion="Escribe una lista Python o varios valores separados por comas.",
        texto_boton="Cambiar pie",
    )

def set_estilo_marco() -> None:
    def completar(datos: dict[str, Any]) -> None:
        _objeto.style(estilo=datos["estilo"])
        print(f"Estilo cambiado a {datos['estilo']}.")
        _objeto.imprimir()

    _terminal.pedir_datos_user(
        titulo="Cambiar tipo de marco",
        campos=[
            {"nombre": "estilo", "etiqueta": "Estilo del marco", "tipo": str, "ejemplo": "unicode"}
        ],
        al_completar=completar,
        descripcion="Estilos disponibles: franky, default, unicode, doble, vacío, moderno y elegante.",
        texto_boton="Cambiar estilo",
    )
