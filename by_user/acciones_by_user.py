import copy
from pprint import pprint
from typing import Any

from .classCajasDraw import CajasDraw


# eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee
# Estructura usada en todas las opciones y pruebas de esta aplicacion web.
LISTA_ESTRUCTURA_EJEMPLO = [
    [["c:0", "c:x"], [["f:3", "f:A"], "c:4"], ["f:5", "f:9"]],
    ["c:1", "c:6", "c:M"],
    ["c:2", "c:7", "c:8"],
]


_objeto: CajasDraw | None = None
_terminal: Any = None


def crear_objeto() -> CajasDraw:
    """Crea el objeto CajasDraw usado durante toda la sesion web."""
    return CajasDraw(listaEstructura=copy.deepcopy(LISTA_ESTRUCTURA_EJEMPLO))


def configurar_acciones(objeto: CajasDraw, terminal_web: Any) -> None:
    """Guarda las dos dependencias que compartirán las funciones del menú."""
    global _objeto, _terminal

    if not isinstance(objeto, CajasDraw):
        raise TypeError("El objeto de trabajo debe ser CajasDraw.")
    if not callable(getattr(terminal_web, "pedir_datos_user", None)):
        raise TypeError("La terminal debe contener pedir_datos_user().")

    # ■ WEB_APP CONFIGURA EL CONTEXTO UNA SOLA VEZ AL INICIAR.
    _objeto = objeto
    _terminal = terminal_web


# -------------------------------------------------------------------------
# Pequeñas ayudas para no repetir validaciones en los formularios.
def _cajas() -> CajasDraw:
    if _objeto is None:
        raise RuntimeError("Las acciones de Cajas todavía no están configuradas.")
    return _objeto


def _validar_clave(clave: str) -> tuple[bool, str]:
    if clave in _cajas().listaKeys:
        return True, ""
    return False, f"La clave {clave!r} no existe."


def _validar_fila(indice: int) -> tuple[bool, str]:
    limite = _cajas().numFilas
    if 0 <= indice < limite:
        return True, ""
    return False, f"Usa un índice entre 0 y {limite - 1}."


def _validar_indice_clave(indice: int) -> tuple[bool, str]:
    limite = len(_cajas().listaKeys)
    if 0 <= indice < limite:
        return True, ""
    return False, f"Usa un índice entre 0 y {limite - 1}."


def _convertir_posicion(texto: str) -> list[int]:
    partes = str(texto).strip().split(".")
    if not partes or any(not parte.isdigit() for parte in partes):
        raise ValueError("La posición debe contener números separados por puntos.")
    return [int(parte) for parte in partes]


def _validar_posicion(posicion: list[int]) -> tuple[bool, str]:
    item = _cajas().getItem_ByPosicion(_cajas().listaEstructura, posicion)
    if item is not None:
        return True, ""
    return False, "La posición no existe dentro de la estructura."


# =========================================================================
# 1. CONOCER LA ESTRUCTURA
def ver_estructura_ejemplo() -> None:
    print("\nESTRUCTURA DE EJEMPLO")
    pprint(_cajas().listaEstructura, width=100, sort_dicts=False)


def ver_resumen_estructura() -> None:
    cajas = _cajas()
    print("\nRESUMEN DE LA ESTRUCTURA")
    print(f"Filas de primer nivel : {cajas.numFilas}")
    print(f"Listas internas       : {cajas.numListasInternas}")
    print(f"Numero de claves      : {len(cajas.listaKeys)}")
    print(f"Prefijos validos      : {cajas.get_lst_valid_char()}")


def ver_claves_planas() -> None:
    print("\nCLAVES EN ORDEN DE RECORRIDO")
    for indice, clave in enumerate(_cajas().listaKeys):
        print(f"[{indice:02}] {clave}")


def ver_indice_clave_posicion() -> None:
    print("\nINDICE COMPLETO: CLAVE -> POSICION")
    for clave, posicion in _cajas().dictEstructura.items():
        print(f"{clave:<6} -> {posicion}")


def ver_valores_actuales() -> None:
    print("\nLISTA DE VALORES ACTUALES")
    pprint(_cajas().get_VALStrcTK(), width=100, sort_dicts=False)


def ver_estado_completo() -> None:
    print(_cajas())


# =========================================================================
# 2. CONSULTAR LA ESTRUCTURA
def obtener_fila() -> None:
    _terminal.pedir_datos_user(
        titulo="Obtener fila",
        campos=[
            {
                "nombre": "indice",
                "etiqueta": "Índice de la fila",
                "tipo": int,
                "ejemplo": "1",
                "validador": _validar_fila,
            }
        ],
        al_completar=_obtener_fila,
        texto_boton="Obtener fila",
    )


def _obtener_fila(datos: dict[str, Any]) -> None:
    indice = datos["indice"]
    print(f"Fila {indice}: {_cajas().getFila(indice)}")


def buscar_posicion() -> None:
    _terminal.pedir_datos_user(
        titulo="Buscar posición de una clave",
        campos=[
            {
                "nombre": "clave",
                "etiqueta": "Clave de la estructura",
                "tipo": str,
                "ejemplo": "f:A",
                "validador": _validar_clave,
            }
        ],
        al_completar=_buscar_posicion,
        texto_boton="Buscar posición",
    )


def _buscar_posicion(datos: dict[str, Any]) -> None:
    clave = datos["clave"]
    print(f"Posicion de {clave}: {_cajas().getPosicion_ByObj(clave)}")


def obtener_item_por_posicion() -> None:
    _terminal.pedir_datos_user(
        titulo="Obtener item por posición",
        campos=[
            {
                "nombre": "posicion",
                "etiqueta": "Ruta separada por puntos",
                "tipo": str,
                "ejemplo": "0.1.0.1",
                "convertidor": _convertir_posicion,
                "validador": _validar_posicion,
            }
        ],
        al_completar=_obtener_item_por_posicion,
        descripcion="Cada número representa un índice dentro de la lista anidada.",
        texto_boton="Obtener item",
    )


def _obtener_item_por_posicion(datos: dict[str, Any]) -> None:
    posicion = datos["posicion"]
    item = _cajas().getItem_ByPosicion(_cajas().listaEstructura, posicion)
    print(f"Item en {posicion}: {item}")


def obtener_valor_por_clave() -> None:
    _terminal.pedir_datos_user(
        titulo="Obtener valor por clave",
        campos=[
            {
                "nombre": "clave",
                "etiqueta": "Clave de la estructura",
                "tipo": str,
                "ejemplo": "c:4",
                "validador": _validar_clave,
            }
        ],
        al_completar=_obtener_valor_por_clave,
        texto_boton="Obtener valor",
    )


def _obtener_valor_por_clave(datos: dict[str, Any]) -> None:
    clave = datos["clave"]
    print(f"Valor de {clave}: {_cajas().getValue(clave)}")


def obtener_valor_por_indice() -> None:
    _terminal.pedir_datos_user(
        titulo="Obtener valor por índice",
        campos=[
            {
                "nombre": "indice",
                "etiqueta": "Índice de la clave",
                "tipo": int,
                "ejemplo": "3",
                "validador": _validar_indice_clave,
            }
        ],
        al_completar=_obtener_valor_por_indice,
        texto_boton="Obtener valor",
    )


def _obtener_valor_por_indice(datos: dict[str, Any]) -> None:
    indice = datos["indice"]
    clave = _cajas().listaKeys[indice]
    print(f"Indice {indice} -> {clave} -> {_cajas().getValue(clave)}")


# =========================================================================
# 3. MODIFICAR LOS VALORES
def actualizar_valor() -> None:
    _terminal.pedir_datos_user(
        titulo="Actualizar un valor",
        campos=[
            {
                "nombre": "clave",
                "etiqueta": "Clave que quieres actualizar",
                "tipo": str,
                "ejemplo": "f:3",
                "validador": _validar_clave,
            },
            {
                "nombre": "valor",
                "etiqueta": "Nuevo valor",
                "tipo": str,
                "ejemplo": "Nuevo contenido",
                "obligatorio": False,
                "valor_por_defecto": "",
                "limpiar": False,
            },
        ],
        al_completar=_actualizar_valor,
        texto_boton="Actualizar valor",
    )


def _actualizar_valor(datos: dict[str, Any]) -> None:
    clave = datos["clave"]
    if _cajas().updtVal(clave, datos["valor"]):
        print(f"Valor actualizado. {clave} -> {_cajas().getValue(clave)}")
    else:
        print(f"No se pudo actualizar {clave}.")


def iniciar_valores_caja() -> None:
    _cajas().iniValues()
    print("Todos los valores han sido inicializados a None.")


def restaurar_valores_originales() -> None:
    _cajas().listaValues = copy.deepcopy(_cajas().listaEstructura)
    print("Los valores vuelven a coincidir con la estructura de ejemplo.")


# =========================================================================
# 4. RECORRIDOS E IMPRESION
def ver_base_recursiva() -> None:
    # Reinicio el contador para que cada ejecucion comience igual.
    _cajas().cuentaRcsvBase = 0
    _cajas().BaseRCSV(_cajas().listaEstructura)


def obtener_datos_recursivos() -> None:
    datos = _cajas().getData_RCSV(_cajas().listaEstructura)
    pprint(datos, width=120, sort_dicts=False)


def imprimir_tabla_datos() -> None:
    _cajas().imprDiccDATA()


# =========================================================================
# 5. PRUEBAS COMPLETAS
def ejecutar_pruebas_completas() -> bool:
    cajas = _cajas()
    valores_antes = cajas.get_VALStrcTK()
    resultados: list[tuple[str, bool]] = []

    def comprobar(nombre: str, condicion: Any) -> None:
        resultados.append((nombre, bool(condicion)))
        estado = "OK" if condicion else "ERROR"
        print(f"[{estado:<5}] {nombre}")

    print("\nPRUEBA COMPLETA DE CAJAS")
    try:
        claves_esperadas = cajas.getListaPlana_ByEstructura(cajas.listaEstructura)
        comprobar("Aplanar la estructura", claves_esperadas == cajas.listaKeys)
        comprobar("Todas las claves son unicas", len(set(cajas.listaKeys)) == len(cajas.listaKeys))
        comprobar("Validar la estructura", cajas.validaEstructura())
        comprobar("Obtener una fila", cajas.getFila(1) == LISTA_ESTRUCTURA_EJEMPLO[1])

        for clave in cajas.listaKeys:
            posicion = cajas.getPosicion_ByObj(clave)
            item = cajas.getItem_ByPosicion(cajas.listaEstructura, posicion)
            comprobar(f"Localizar {clave}", item == clave)

        clave_prueba = cajas.listaKeys[0]
        posicion_prueba = cajas.getPosicion_ByObj(clave_prueba)
        valor_esperado = cajas.getItem_ByPosicion(valores_antes, posicion_prueba)
        comprobar("Consultar un valor", cajas.getValue(clave_prueba) == valor_esperado)
        comprobar("Actualizar un valor", cajas.updtVal(clave_prueba, "VALOR_DE_PRUEBA"))
        comprobar("Leer el valor actualizado", cajas.getValue(clave_prueba) == "VALOR_DE_PRUEBA")
        comprobar("Rechazar una clave inexistente", not cajas.updtVal("c:NO_EXISTE", "X"))

        cajas.iniValues()
        valores_vacios = cajas.getListaPlana_ByEstructura(cajas.get_VALStrcTK())
        comprobar("Inicializar todos los valores", all(valor is None for valor in valores_vacios))

        datos = cajas.getData_RCSV(cajas.listaEstructura)
        comprobar("Generar datos recursivos", len(datos) == len(cajas.listaKeys))
        comprobar("Conservar la estructura original", cajas.listaEstructura == LISTA_ESTRUCTURA_EJEMPLO)
    except Exception as error:
        resultados.append((f"Excepcion inesperada: {error}", False))
        print(f"[ERROR] Excepcion inesperada: {error}")
    finally:
        # La prueba no debe cambiar los datos que ya tuviera el usuario.
        cajas.listaValues = valores_antes

    correctas = sum(resultado for _, resultado in resultados)
    print(f"\nResultado: {correctas}/{len(resultados)} comprobaciones correctas.")
    print("Los valores anteriores a la prueba han sido restaurados.")
    return correctas == len(resultados)
