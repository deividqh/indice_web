import copy
from pprint import pprint
from typing import Any, Callable

from .classCajasDraw import CajasDraw


# Estructura usada en todas las opciones de la demostración web.
LISTA_ESTRUCTURA_EJEMPLO = [
    [["c:0", "c:x"], [["f:3", "f:A"], "c:4"], ["f:5", "f:9"]],
    ["c:1", "c:6", "c:M"],
    ["c:2", "c:7", "c:8"],
]


def crear_cajas() -> CajasDraw:
    """Crea la instancia de CajasDraw usada durante toda la sesión web.

    Returns:
        Instancia con la estructura de ejemplo y su copia de valores.
    """
    # La clase conserva la estructura original y una copia con los valores.
    return CajasDraw(listaEstructura=LISTA_ESTRUCTURA_EJEMPLO)


def crear_objeto() -> CajasDraw:
    """Punto de entrada genérico que web_app usa para crear el modelo actual."""
    return crear_cajas()


def ver_estructura_ejemplo(cajas: CajasDraw) -> None:
    """Imprime la estructura anidada original.

    Args:
        cajas: Instancia activa que contiene la estructura.
    """
    print("\nESTRUCTURA DE EJEMPLO")
    pprint(cajas.listaEstructura, width=100, sort_dicts=False)


def ver_resumen_estructura(cajas: CajasDraw) -> None:
    """Imprime las medidas principales de la estructura.

    Args:
        cajas: Instancia activa que aporta filas, claves y niveles.
    """
    print("\nRESUMEN DE LA ESTRUCTURA")
    print(f"Filas de primer nivel : {cajas.numFilas}")
    print(f"Listas internas       : {cajas.numListasInternas}")
    print(f"Número de claves      : {len(cajas.listaKeys)}")
    print(f"Prefijos válidos      : {cajas.get_lst_valid_char()}")


def ver_claves_planas(cajas: CajasDraw) -> None:
    """Imprime las claves en su orden de recorrido.

    Args:
        cajas: Instancia activa que contiene la lista plana de claves.
    """
    print("\nCLAVES EN ORDEN DE RECORRIDO")
    for indice, clave in enumerate(cajas.listaKeys):
        print(f"[{indice:02}] {clave}")


def ver_indice_clave_posicion(cajas: CajasDraw) -> None:
    """Imprime la relación entre cada clave y su posición interna.

    Args:
        cajas: Instancia activa que contiene el índice de posiciones.
    """
    print("\nÍNDICE COMPLETO: CLAVE -> POSICIÓN")
    for clave, posicion in cajas.dictEstructura.items():
        print(f"{clave:<6} -> {posicion}")


def ver_valores_actuales(cajas: CajasDraw) -> None:
    """Imprime la copia de valores vigente en la sesión.

    Args:
        cajas: Instancia activa cuyos valores se quieren consultar.
    """
    print("\nLISTA DE VALORES ACTUALES")
    pprint(cajas.get_VALStrcTK(), width=100, sort_dicts=False)


def ver_estado_completo(cajas: CajasDraw) -> None:
    """Imprime la representación completa del objeto CajasDraw.

    Args:
        cajas: Instancia activa que se va a representar.
    """
    print(cajas)


def obtener_fila(cajas: CajasDraw, texto_indice: str) -> bool:
    """Consulta una fila de primer nivel a partir de texto introducido.

    Args:
        cajas: Instancia activa que contiene las filas.
        texto_indice: Índice recibido desde la terminal web.

    Returns:
        True si la fila existe; False si el índice no es válido.
    """
    indice = validar_indice(texto_indice, cajas.numFilas)
    if indice is None:
        return False

    print(f"Fila {indice}: {cajas.getFila(indice)}")
    return True


def buscar_posicion(cajas: CajasDraw, clave: str) -> bool:
    """Busca e imprime la posición interna de una clave.

    Args:
        cajas: Instancia activa donde se realiza la búsqueda.
        clave: Identificador de la estructura, por ejemplo ``c:0``.

    Returns:
        True si la clave existe; False en caso contrario.
    """
    if not validar_clave(cajas, clave):
        return False

    print(f"Posición de {clave}: {cajas.getPosicion_ByObj(clave)}")
    return True


def obtener_item_por_posicion(cajas: CajasDraw, texto_posicion: str) -> bool:
    """Obtiene un elemento mediante una ruta separada por puntos.

    Args:
        cajas: Instancia activa que contiene la estructura.
        texto_posicion: Ruta textual, por ejemplo ``0.1.0.1``.

    Returns:
        True si la ruta contiene un elemento; False si no es válida.
    """
    try:
        posicion = [int(indice) for indice in texto_posicion.split(".")]
    except ValueError:
        print("Posición no válida. Usa solamente números y puntos, por ejemplo 0.1.0.1.")
        return False

    item = cajas.getItem_ByPosicion(cajas.listaEstructura, posicion)
    if item is None:
        print(f"No existe ningún elemento en la posición {posicion}.")
        return False

    print(f"Item en {posicion}: {item}")
    return True


def obtener_valor_por_clave(cajas: CajasDraw, clave: str) -> bool:
    """Consulta el valor actual asociado a una clave.

    Args:
        cajas: Instancia activa que almacena los valores.
        clave: Clave cuyo valor se quiere recuperar.

    Returns:
        True si la clave existe; False en caso contrario.
    """
    if not validar_clave(cajas, clave):
        return False

    print(f"Valor de {clave}: {cajas.getValue(clave)}")
    return True


def obtener_valor_por_indice(cajas: CajasDraw, texto_indice: str) -> bool:
    """Consulta un valor usando el índice de su clave en la lista plana.

    Args:
        cajas: Instancia activa que contiene claves y valores.
        texto_indice: Índice recibido como texto desde el formulario.

    Returns:
        True si el índice es válido; False en caso contrario.
    """
    indice = validar_indice(texto_indice, len(cajas.listaKeys))
    if indice is None:
        return False

    clave = cajas.listaKeys[indice]
    print(f"Índice {indice} -> {clave} -> {cajas.getValue(clave)}")
    return True


def actualizar_valor(cajas: CajasDraw, clave: str, nuevo_valor: object) -> bool:
    """Actualiza el valor asociado a una clave sin alterar la estructura.

    Args:
        cajas: Instancia activa que conserva los valores de la sesión.
        clave: Clave que identifica la posición que se va a modificar.
        nuevo_valor: Valor recibido desde la terminal web.

    Returns:
        True cuando se actualiza el valor; False si la clave no existe.
    """
    if not validar_clave(cajas, clave):
        return False

    if cajas.updtVal(clave, nuevo_valor):
        print(f"Valor actualizado. {clave} -> {cajas.getValue(clave)}")
        return True

    print(f"No se pudo actualizar {clave}.")
    return False


def iniciar_valores_caja(cajas: CajasDraw) -> None:
    """Inicializa a None todos los valores de la instancia.

    Args:
        cajas: Instancia activa cuyos valores se van a reiniciar.
    """
    cajas.iniValues()
    print("Todos los valores han sido inicializados a None.")


def restaurar_valores_originales(cajas: CajasDraw) -> None:
    """Restaura los valores para que coincidan con la estructura original.

    Args:
        cajas: Instancia activa que se va a restaurar.
    """
    cajas.listaValues = copy.deepcopy(cajas.listaEstructura)
    print("Los valores vuelven a coincidir con la estructura de ejemplo.")


def ver_base_recursiva(cajas: CajasDraw) -> None:
    """Ejecuta e imprime el recorrido recursivo básico.

    Args:
        cajas: Instancia activa cuya estructura se va a recorrer.
    """
    # Reiniciamos el contador para que cada ejecución comience igual.
    cajas.cuentaRcsvBase = 0
    cajas.BaseRCSV(cajas.listaEstructura)


def obtener_datos_recursivos(cajas: CajasDraw) -> None:
    """Genera e imprime los metadatos del recorrido recursivo.

    Args:
        cajas: Instancia activa de la que se obtienen los datos.
    """
    datos = cajas.getData_RCSV(cajas.listaEstructura)
    pprint(datos, width=120, sort_dicts=False)


def imprimir_tabla_datos(cajas: CajasDraw) -> None:
    """Imprime los metadatos en la tabla proporcionada por CajasDraw.

    Args:
        cajas: Instancia activa que genera la tabla.
    """
    cajas.imprDiccDATA()


def ejecutar_pruebas_completas(cajas: CajasDraw) -> bool:
    """Ejecuta las comprobaciones funcionales y restaura el estado anterior.

    Args:
        cajas: Instancia activa que se somete a las comprobaciones.

    Returns:
        True si todas las comprobaciones terminan correctamente.
    """
    valores_antes = cajas.get_VALStrcTK()
    resultados: list[tuple[str, bool]] = []

    def comprobar(nombre: str, condicion: object) -> None:
        """Registra e imprime el resultado booleano de una comprobación.

        Args:
            nombre: Descripción legible de la comprobación.
            condicion: Expresión cuyo valor se interpreta como booleano.
        """
        resultados.append((nombre, bool(condicion)))
        estado = "OK" if condicion else "ERROR"
        print(f"[{estado:<5}] {nombre}")

    print("\nPRUEBA COMPLETA DE CAJAS")
    try:
        claves_esperadas = cajas.getListaPlana_ByEstructura(cajas.listaEstructura)
        comprobar("Aplanar la estructura", claves_esperadas == cajas.listaKeys)
        comprobar("Todas las claves son únicas", len(set(cajas.listaKeys)) == len(cajas.listaKeys))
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
        resultados.append((f"Excepción inesperada: {error}", False))
        print(f"[ERROR] Excepción inesperada: {error}")
    finally:
        # La prueba no debe cambiar los datos que ya tuviera el usuario.
        cajas.listaValues = valores_antes

    correctas = sum(resultado for _, resultado in resultados)
    print(f"\nResultado: {correctas}/{len(resultados)} comprobaciones correctas.")
    print("Los valores anteriores a la prueba han sido restaurados.")
    return correctas == len(resultados)


def validar_clave(cajas: CajasDraw, clave: str) -> bool:
    """Comprueba que una clave pertenece a la estructura activa.

    Args:
        cajas: Instancia activa que contiene las claves válidas.
        clave: Clave que se quiere validar.

    Returns:
        True si la clave existe; False en caso contrario.
    """
    if clave in cajas.listaKeys:
        return True

    print(f"La clave '{clave}' no existe.")
    return False


def validar_indice(texto_indice: str, limite: int) -> int | None:
    """Convierte y valida un índice textual dentro de un límite exclusivo.

    Args:
        texto_indice: Valor introducido por el usuario.
        limite: Cantidad total de posiciones disponibles.

    Returns:
        Índice convertido cuando es válido; None en caso contrario.
    """
    try:
        indice = int(texto_indice)
    except ValueError:
        print(f"'{texto_indice}' no es un índice numérico.")
        return None

    if 0 <= indice < limite:
        return indice

    print(f"Índice fuera de rango. Usa un valor entre 0 y {limite - 1}.")
    return None


class AccionesByUser:
    """Proveedor de métodos que XindeX puede localizar por su nombre."""

    def __init__(self, cajas: CajasDraw, terminal: Any) -> None:
        # ■ El proveedor conserva las instancias sin convertirlas en variables globales.
        self.cajas = cajas
        self.terminal = terminal

    def _pedir_dato(
        self,
        prompt: str,
        action_function: Callable[[CajasDraw, str], bool],
    ) -> None:
        """Conecta una acción de Cajas con la pregunta genérica de la terminal."""

        def _process_answer(answer: str) -> bool:
            return action_function(self.cajas, answer)

        self.terminal.ask_and_validate(prompt, _process_answer)

    # ■ Los métodos públicos coinciden con los nombres escritos en menu.txt.
    # ■ XindeX mostrará estos nombres en vez de mostrar <lambda>.
    def ver_estructura_ejemplo(self) -> None:
        ver_estructura_ejemplo(self.cajas)

    def ver_resumen_estructura(self) -> None:
        ver_resumen_estructura(self.cajas)

    def ver_claves_planas(self) -> None:
        ver_claves_planas(self.cajas)

    def ver_indice_clave_posicion(self) -> None:
        ver_indice_clave_posicion(self.cajas)

    def ver_valores_actuales(self) -> None:
        ver_valores_actuales(self.cajas)

    def ver_estado_completo(self) -> None:
        ver_estado_completo(self.cajas)

    def obtener_fila(self) -> None:
        self._pedir_dato("Introduce el índice de la fila", obtener_fila)

    def buscar_posicion(self) -> None:
        self._pedir_dato(
            "Introduce la clave, por ejemplo c:0",
            buscar_posicion,
        )

    def obtener_item_por_posicion(self) -> None:
        self._pedir_dato(
            "Introduce una ruta, por ejemplo 0.1.0.1",
            obtener_item_por_posicion,
        )

    def obtener_valor_por_clave(self) -> None:
        self._pedir_dato(
            "Introduce la clave que quieres consultar",
            obtener_valor_por_clave,
        )

    def obtener_valor_por_indice(self) -> None:
        self._pedir_dato(
            "Introduce el índice de la clave",
            obtener_valor_por_indice,
        )

    def iniciar_actualizacion(self) -> None:
        """Describe la actualización; web_terminal ejecuta y repite sus pasos."""
        steps = [
            {
                "name": "clave",
                "prompt": "Introduce la clave que quieres actualizar:",
                "retry_prompt": "Vuelve a introducir una clave válida:",
                "validator": self._validar_clave,
                "on_valid": self._mostrar_clave_seleccionada,
            },
            {
                "name": "nuevo_valor",
                "prompt": "Introduce el nuevo valor:",
                # El valor se conserva tal como lo escribió el usuario.
                "strip": False,
            },
        ]
        self.terminal.ask_steps(steps, self._completar_actualizacion)

    def _validar_clave(self, clave: str) -> bool:
        """Delega la validación en la función específica de Cajas."""
        return validar_clave(self.cajas, clave)

    def _mostrar_clave_seleccionada(self, clave: str) -> None:
        print(f"Clave seleccionada: {clave}")

    def _completar_actualizacion(self, answers: dict[str, str]) -> None:
        """Actualiza Cajas cuando la terminal ya ha recogido los dos datos."""
        actualizar_valor(
            self.cajas,
            answers["clave"],
            answers["nuevo_valor"],
        )

    def iniciar_valores_caja(self) -> None:
        iniciar_valores_caja(self.cajas)

    def restaurar_valores_originales(self) -> None:
        restaurar_valores_originales(self.cajas)

    def ver_base_recursiva(self) -> None:
        ver_base_recursiva(self.cajas)

    def obtener_datos_recursivos(self) -> None:
        obtener_datos_recursivos(self.cajas)

    def imprimir_tabla_datos(self) -> None:
        imprimir_tabla_datos(self.cajas)

    def ejecutar_pruebas_completas(self) -> bool:
        return ejecutar_pruebas_completas(self.cajas)
