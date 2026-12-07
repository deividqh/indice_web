from ast import literal_eval
from typing import Any, Callable

from .Franky import F_r_a_n_k_y, Rango


def crear_objeto() -> F_r_a_n_k_y:
    """Crea el tablero Franky usado durante toda la sesion web."""
    return F_r_a_n_k_y(
        dimension="8x10",
        head_datapush="Mensaje Head: opcional: str, lista o matriz",
        pie_datapush="Mensaje Pie: usa < para volver al menu",
        pad_x=5,
    )


def _entero(texto: str, permite_vacio: bool = False) -> int | None:
    """Convierte un texto en entero y explica el error sin lanzar excepciones."""
    texto = texto.strip()
    if permite_vacio and not texto:
        return None
    try:
        return int(texto)
    except ValueError:
        print(f"'{texto}' no es un numero entero valido.")
        return None


def _booleano(texto: str) -> bool | None:
    """Acepta las formas booleanas mas naturales para el usuario."""
    valor = texto.strip().lower()
    if valor in ("true", "1", "si", "sí", "s", "yes", "y"):
        return True
    if valor in ("false", "0", "no", "n"):
        return False
    print("Escribe True/False, si/no o 1/0.")
    return None


def _valor(texto: str) -> Any:
    """Interpreta tipos Python sencillos y conserva como texto lo demas."""
    texto = texto.strip()
    if not texto:
        return ""
    try:
        return literal_eval(texto)
    except (ValueError, SyntaxError):
        return texto


def _lista(texto: str, permite_vacio: bool = False) -> list[Any] | None:
    """Lee una lista Python o una sucesion sencilla separada por comas."""
    texto = texto.strip()
    if not texto and permite_vacio:
        return None
    try:
        valor = literal_eval(texto)
        if isinstance(valor, (list, tuple)):
            return list(valor)
    except (ValueError, SyntaxError):
        pass

    if texto and "[" not in texto and "]" not in texto:
        return [_valor(item) for item in texto.split(",")]

    print("Introduce una lista, por ejemplo [1, 2, 3] o 1, 2, 3.")
    return None


def _matriz(texto: str) -> list[list[Any]] | None:
    """Valida una matriz escrita como lista de listas."""
    try:
        valor = literal_eval(texto.strip())
    except (ValueError, SyntaxError):
        valor = None

    if isinstance(valor, list) and valor and all(isinstance(fila, list) for fila in valor):
        return valor

    print("Introduce una matriz como [[1, 2], [3, 4]].")
    return None


class AccionesByUser:
    """Acciones de Franky que el menu externo localiza por su nombre."""

    def __init__(self, franky: F_r_a_n_k_y, terminal: Any) -> None:
        # ■ El objeto y la terminal se guardan juntos para evitar variables globales.
        self.franky = franky
        self.terminal = terminal

    def _pedir(
        self,
        prompt: str,
        accion: Callable[[str], bool],
        *,
        titulo: str,
        descripcion: str = "",
        ejemplo: str = "",
        tipo: str = "text",
        boton: str = "Ejecutar",
        obligatorio: bool = True,
    ) -> None:
        """Describe una acción de un dato y la delega en la terminal web."""
        self.terminal.ask_and_validate(
            prompt,
            accion,
            title=titulo,
            description=descripcion,
            example=ejemplo,
            field_type=tipo,
            submit_label=boton,
            required=obligatorio,
        )

    def _pasos(
        self,
        pasos: list[dict[str, Any]],
        al_terminar: Callable[[dict[str, str]], Any],
        *,
        titulo: str,
        descripcion: str = "",
        boton: str = "Ejecutar",
    ) -> None:
        """Presenta todos los datos de una acción en el mismo formulario."""
        self.terminal.ask_steps(
            pasos,
            al_terminar,
            title=titulo,
            description=descripcion,
            submit_label=boton,
        )

    @staticmethod
    def _valida_entero(texto: str) -> bool:
        return _entero(texto) is not None

    @staticmethod
    def _valida_entero_opcional(texto: str) -> bool:
        return not texto.strip() or _entero(texto) is not None

    @staticmethod
    def _valida_booleano(texto: str) -> bool:
        return _booleano(texto) is not None

    @staticmethod
    def _valida_lista(texto: str) -> bool:
        return _lista(texto) is not None

    @staticmethod
    def _valida_lista_opcional(texto: str) -> bool:
        return not texto.strip() or _lista(texto, permite_vacio=True) is not None

    @staticmethod
    def _valida_matriz(texto: str) -> bool:
        return _matriz(texto) is not None

    # ■ INFORMACION Y CREACION
    def info_TABLERO(self) -> None:
        print(
            "FRANKY representa un tablero formado por celdas.\n"
            "Permite crear e inicializar tableros, imprimirlos, consultar, "
            "insertar y borrar datos, y trabajar con rangos."
        )

    def info_begin(self) -> None:
        print(
            "COMO EMPEZAR\n"
            f"El tablero actual tiene dimension {self.franky.dimension}.\n"
            "Puedes crear un nuevo Tablero o Usar el que ya existe.\n"
            "Empieza Imprimiendo el tablero con cualquier accion de impresion. \n"
            "Luego Inserta datos en el Tablero\n"
            "Luego Vuelve a Imprimir y Juega con todas las Opciones que hay.\n"
            "Cada accion que necesita datos los solicita en esta misma terminal.\n"
            ""
        )


    def crear_tablero(self) -> None:
        pasos = [
            {"name": "filas", "prompt": "Número de filas", "type": "number", "example": "8", "validator": self._valida_entero},
            {"name": "columnas", "prompt": "Número de columnas", "type": "number", "example": "10", "validator": self._valida_entero},
            {"name": "pad", "prompt": "Pad derecho", "type": "number", "value": "5", "example": "5", "validator": self._valida_entero},
            {"name": "head", "prompt": "Mensaje de cabecera", "example": "Mi tablero", "strip": False},
            {"name": "pie", "prompt": "Mensaje del pie", "example": "Fin del tablero", "strip": False},
            {"name": "confirmar", "prompt": "Confirmar creación", "type": "select", "value": "si", "options": [{"value": "si", "label": "Sí, crear el tablero"}, {"value": "no", "label": "No, cancelar"}], "validator": self._valida_booleano},
        ]

        def completar(datos: dict[str, str]) -> None:
            if not _booleano(datos["confirmar"]):
                print("Creacion cancelada.")
                return
            self.franky = F_r_a_n_k_y(
                dimension=f"{int(datos['filas'])}x{int(datos['columnas'])}",
                head_datapush=datos["head"] or None,
                pie_datapush=datos["pie"] or None,
                pad_x=int(datos["pad"]),
            )
            print(f"Tablero Franky creado: {self.franky.dimension}.")

        self._pasos(
            pasos,
            completar,
            titulo="Crear tablero Franky",
            descripcion="Crea un tablero nuevo y sustituye el tablero actual.",
            boton="Crear tablero",
        )

    def iniciar_tablero(self) -> None:
        pasos = [
            {"name": "valor", "prompt": "Valor inicial para todas las celdas", "example": "-", "strip": False},
            {"name": "confirmar", "prompt": "Confirmar inicialización", "type": "select", "value": "si", "options": [{"value": "si", "label": "Sí, inicializar"}, {"value": "no", "label": "No, cancelar"}], "validator": self._valida_booleano},
        ]

        def completar(datos: dict[str, str]) -> None:
            if not _booleano(datos["confirmar"]):
                print("Inicializacion cancelada.")
                return
            self.franky.iniciar(valor=_valor(datos["valor"]))
            print("Tablero inicializado.")

        self._pasos(
            pasos,
            completar,
            titulo="Inicializar tablero",
            descripcion="Coloca el mismo valor inicial en todas las celdas.",
            boton="Inicializar",
        )

    def mode_excel(self) -> None:
        def completar(texto: str) -> bool:
            valor = _booleano(texto)
            if valor is None:
                return False
            activo = self.franky.set_excel(b_excel=valor)
            print(f"Modo Excel {'activado' if activo else 'desactivado'}.")
            return True

        self._pedir(
            "Activar modo Excel (True/False)", completar,
            titulo="Cambiar modo Excel",
            descripcion="Activa o desactiva las referencias de filas y columnas.",
            ejemplo="True",
            boton="Cambiar modo",
        )

    # ■ IMPRESION
    def info_IMPRIMIR(self) -> None:
        print(
            "IMPRIMIR\n"
            "MAX ajusta cada columna al contenido; LITERAL usa ancho 0; "
            "FIXED usa un ancho comun; LISTA permite un ancho por columna."
        )

    def print_max(self) -> None:
        def completar(texto: str) -> bool:
            espacio = _entero(texto)
            if espacio is None:
                return False
            self.franky.imprimir(sp_between=espacio)
            return True

        self._pedir(
            "Espacio entre columnas", completar,
            titulo="Imprimir modo MAX", ejemplo="2", tipo="number", boton="Imprimir",
        )

    def print_literal(self) -> None:
        def completar(texto: str) -> bool:
            espacio = _entero(texto)
            if espacio is None:
                return False
            self.franky.imprimir(ancho_columna=0, sp_between=espacio)
            return True

        self._pedir(
            "Espacio entre columnas", completar,
            titulo="Imprimir modo literal o mosaico", ejemplo="1", tipo="number", boton="Imprimir",
        )

    def print_fixed(self) -> None:
        pasos = [
            {"name": "ancho", "prompt": "Ancho fijo de las columnas", "type": "number", "example": "8", "validator": self._valida_entero},
            {"name": "espacio", "prompt": "Espacio entre columnas", "type": "number", "example": "2", "validator": self._valida_entero},
        ]
        self._pasos(
            pasos,
            lambda datos: self.franky.imprimir(
                ancho_columna=int(datos["ancho"]), sp_between=int(datos["espacio"])
            ),
            titulo="Imprimir modo FIXED",
            descripcion="Aplica el mismo ancho a todas las columnas.",
            boton="Imprimir",
        )

    def print_personal(self) -> None:
        pasos = [
            {"name": "anchos", "prompt": "Lista de anchos", "example": "3, 5, 8", "validator": self._valida_lista},
            {"name": "resto", "prompt": "Ancho del resto (opcional)", "type": "number", "example": "6", "validator": self._valida_entero_opcional, "required": False},
            {"name": "espacio", "prompt": "Espacio entre columnas", "type": "number", "example": "2", "validator": self._valida_entero},
        ]

        def completar(datos: dict[str, str]) -> None:
            anchos = _lista(datos["anchos"])
            self.franky.imprimir(
                lista=[int(ancho) for ancho in anchos or []],
                ancho_columna=_entero(datos["resto"], permite_vacio=True),
                sp_between=int(datos["espacio"]),
            )

        self._pasos(
            pasos, completar,
            titulo="Imprimir con lista de anchos",
            descripcion="Define anchos particulares para las primeras columnas.",
            boton="Imprimir",
        )

    def print_from_to(self) -> None:
        pasos = [
            {"name": "desde", "prompt": "Fila inicial (opcional)", "type": "number", "example": "0", "validator": self._valida_entero_opcional, "required": False},
            {"name": "hasta", "prompt": "Fila final (opcional)", "type": "number", "example": "5", "validator": self._valida_entero_opcional, "required": False},
            {"name": "anchos", "prompt": "Lista de anchos (opcional)", "example": "3, 5, 8", "validator": self._valida_lista_opcional, "required": False},
            {"name": "ancho", "prompt": "Ancho fijo (opcional)", "type": "number", "example": "8", "validator": self._valida_entero_opcional, "required": False},
            {"name": "espacio", "prompt": "Espacio entre columnas", "type": "number", "example": "2", "validator": self._valida_entero},
        ]

        def completar(datos: dict[str, str]) -> None:
            lista = _lista(datos["anchos"], permite_vacio=True)
            self.franky.imprimir(
                fila_from=_entero(datos["desde"], permite_vacio=True) or 0,
                fila_to=_entero(datos["hasta"], permite_vacio=True),
                lista=[int(ancho) for ancho in lista] if lista else None,
                ancho_columna=_entero(datos["ancho"], permite_vacio=True),
                sp_between=int(datos["espacio"]),
            )

        self._pasos(
            pasos, completar,
            titulo="Imprimir desde una fila hasta otra",
            descripcion="Combina el intervalo de filas con las opciones de anchura.",
            boton="Imprimir",
        )

    # ■ CONSULTAS GET
    def info_GETTING(self) -> None:
        print(
            "GET permite obtener celdas o valores por nombre, fila, columna "
            "y rangos de filas o columnas. Los indices empiezan en 0."
        )

    def get_celda(self) -> None:
        pasos = [
            {"name": "celda", "prompt": "Nombre de celda", "example": "B:2", "required": True},
            {"name": "tipo", "prompt": "Resultado que quieres obtener", "type": "select", "value": "1", "options": [{"value": "1", "label": "Valor de la celda"}, {"value": "2", "label": "Objeto Celda"}], "required": True},
        ]

        def completar(datos: dict[str, str]) -> None:
            if datos["tipo"] not in ("1", "2"):
                print("Tipo no valido. Usa 1 o 2.")
                return
            resultado = self.franky.getting(celda=datos["celda"], b_valor=datos["tipo"] == "1")
            print(resultado if resultado is not None else "Celda no encontrada.")

        self._pasos(
            pasos, completar,
            titulo="Obtener valor u objeto por celda",
            descripcion="Consulta una celda utilizando su nombre.",
            boton="Obtener",
        )

    def get_fila_columna(self) -> None:
        pasos = [
            {"name": "fila", "prompt": "Fila", "type": "number", "example": "2", "validator": self._valida_entero},
            {"name": "columna", "prompt": "Columna (número o letra)", "example": "B", "required": True},
        ]

        def completar(datos: dict[str, str]) -> None:
            resultado = self.franky.getting(
                fila=int(datos["fila"]), columna=_valor(datos["columna"]), b_valor=False
            )
            print(resultado if resultado is not None else "Celda no encontrada.")

        self._pasos(
            pasos, completar,
            titulo="Obtener celda por fila y columna",
            boton="Obtener",
        )

    def get_fila(self) -> None:
        pasos = [
            {"name": "desde", "prompt": "Fila inicial", "type": "number", "example": "0", "validator": self._valida_entero},
            {"name": "hasta", "prompt": "Fila final", "type": "number", "example": "3", "validator": self._valida_entero},
        ]
        self._pasos(
            pasos,
            lambda datos: print(self.franky.getting(
                fila=int(datos["desde"]), fila_to=int(datos["hasta"]), b_valor=True
            )),
            titulo="Obtener filas",
            boton="Obtener",
        )

    def get_columna(self) -> None:
        pasos = [
            {"name": "desde", "prompt": "Columna inicial", "type": "number", "example": "0", "validator": self._valida_entero},
            {"name": "hasta", "prompt": "Columna final", "type": "number", "example": "3", "validator": self._valida_entero},
        ]
        self._pasos(
            pasos,
            lambda datos: print(self.franky.getting(
                columna=int(datos["desde"]), columna_to=int(datos["hasta"]), b_valor=True
            )),
            titulo="Obtener columnas",
            boton="Obtener",
        )

    def get_matriz_values(self) -> None:
        print(self.franky.get_values())

    # ■ ESCRITURA PUSH
    def info_push(self) -> None:
        print(
            "PUSH introduce valores, listas o matrices desde una celda. "
            "Las listas pueden escribirse en horizontal (X) o vertical (Y)."
        )

    def matriz_to_tablero(self) -> None:
        pasos = [
            {"name": "celda", "prompt": "Celda inicial", "example": "A:0", "required": True},
            {"name": "matriz", "prompt": "Matriz", "type": "textarea", "example": "[[1, 2], [3, 4]]", "validator": self._valida_matriz},
        ]

        def completar(datos: dict[str, str]) -> None:
            self.franky.push(data_push=_matriz(datos["matriz"]), celda_inicio=datos["celda"])
            self.franky.imprimir(ancho_columna=0, sp_between=0)

        self._pasos(
            pasos, completar,
            titulo="Insertar matriz",
            descripcion="Escribe una lista de listas y elige su celda inicial.",
            boton="Insertar matriz",
        )

    def push_lista(self) -> None:
        pasos = [
            {"name": "lista", "prompt": "Lista", "example": "1, 2, 3", "validator": self._valida_lista},
            {"name": "celda", "prompt": "Celda inicial", "example": "A:0", "required": True},
            {"name": "eje", "prompt": "Dirección", "type": "select", "value": "X", "options": [{"value": "X", "label": "X — Horizontal"}, {"value": "Y", "label": "Y — Vertical"}], "required": True},
        ]

        def completar(datos: dict[str, str]) -> None:
            eje = datos["eje"].upper()
            if eje not in ("X", "Y"):
                print("Eje no valido. Usa X o Y.")
                return
            self.franky.push(
                data_push=_lista(datos["lista"]), celda_inicio=datos["celda"],
                b_lineal=True, eje=eje,
            )

        self._pasos(
            pasos, completar,
            titulo="Insertar lista",
            descripcion="Introduce una lista en horizontal o vertical.",
            boton="Insertar lista",
        )

    def push_valor_over_fila(self) -> None:
        pasos = [
            {"name": "fila", "prompt": "Fila", "type": "number", "example": "2", "validator": self._valida_entero},
            {"name": "valor", "prompt": "Valor", "example": "Pendiente", "strip": False, "required": True},
        ]

        def completar(datos: dict[str, str]) -> None:
            celda = self.franky.getting(celda=f"{self.franky.celda_inicio.letra}:{datos['fila']}")
            if not celda:
                print("Fila no encontrada.")
                return
            self.franky.push(
                data_push=_valor(datos["valor"]), celda_inicio=celda.nombre_celda,
                b_lineal=False, eje="X", repetir=True,
            )

        self._pasos(
            pasos, completar,
            titulo="Repetir valor sobre una fila",
            boton="Insertar valor",
        )

    def push_valor_over_columna(self) -> None:
        pasos = [
            {"name": "columna", "prompt": "Columna", "type": "number", "example": "2", "validator": self._valida_entero},
            {"name": "valor", "prompt": "Valor", "example": "Pendiente", "strip": False, "required": True},
        ]

        def completar(datos: dict[str, str]) -> None:
            celda = self.franky.getting(columna=int(datos["columna"]), fila=0)
            if not celda:
                print("Columna no encontrada.")
                return
            self.franky.push(
                data_push=_valor(datos["valor"]), celda_inicio=celda.nombre_celda,
                b_lineal=False, eje="Y", repetir=True,
            )

        self._pasos(
            pasos, completar,
            titulo="Repetir valor sobre una columna",
            boton="Insertar valor",
        )

    def push_celda(self) -> None:
        pasos = [
            {"name": "celda", "prompt": "Celda inicial", "example": "C:3", "required": True},
            {"name": "valor", "prompt": "Valor", "example": "Hola Franky", "strip": False, "required": True},
            {"name": "modo", "prompt": "Tratamiento del texto", "type": "select", "value": "C", "options": [{"value": "C", "label": "Conservar la cadena"}, {"value": "L", "label": "Separar el texto"}], "required": True},
        ]

        def completar(datos: dict[str, str]) -> None:
            modo = datos["modo"].upper()
            if modo not in ("L", "C"):
                print("Modo no valido. Usa L o C.")
                return
            self.franky.push(
                data_push=_valor(datos["valor"]), celda_inicio=datos["celda"], b_lineal=modo == "L"
            )

        self._pasos(
            pasos, completar,
            titulo="Insertar valor por nombre de celda",
            boton="Insertar valor",
        )

    def push_fila_columna(self) -> None:
        pasos = [
            {"name": "fila", "prompt": "Fila", "type": "number", "example": "2", "validator": self._valida_entero},
            {"name": "columna", "prompt": "Columna", "type": "number", "example": "3", "validator": self._valida_entero},
            {"name": "valor", "prompt": "Valor", "example": "Hola", "strip": False, "required": True},
        ]

        def completar(datos: dict[str, str]) -> None:
            celda = self.franky.getting(fila=int(datos["fila"]), columna=int(datos["columna"]))
            if not celda:
                print("Celda no encontrada.")
                return
            self.franky.push(
                data_push=_valor(datos["valor"]), celda_inicio=celda.nombre_celda, b_lineal=False
            )

        self._pasos(
            pasos, completar,
            titulo="Insertar valor por fila y columna",
            boton="Insertar valor",
        )

    # ■ BORRADO
    def info_DEL(self) -> None:
        print("DEL repone el valor inicial de una celda, una fila o una columna.")

    def del_celda(self) -> None:
        pasos = [
            {"name": "fila", "prompt": "Fila a borrar", "type": "number", "example": "2", "validator": self._valida_entero},
            {"name": "columna", "prompt": "Columna a borrar (número o letra)", "example": "B", "required": True},
        ]
        self._pasos(
            pasos,
            lambda datos: self.franky.delete(
                fila=int(datos["fila"]), columna=_valor(datos["columna"])
            ),
            titulo="Borrar una celda",
            descripcion="La celda recuperará el valor inicial del tablero.",
            boton="Borrar celda",
        )

    def del_fila(self) -> None:
        pasos = [
            {"name": "fila", "prompt": "Fila a borrar", "type": "number", "example": "2", "validator": self._valida_entero},
            {"name": "confirmar", "prompt": "Confirmar borrado", "type": "select", "value": "no", "options": [{"value": "no", "label": "No, conservar la fila"}, {"value": "si", "label": "Sí, borrar la fila"}], "validator": self._valida_booleano},
        ]

        def completar(datos: dict[str, str]) -> None:
            if _booleano(datos["confirmar"]):
                self.franky.delete(fila=int(datos["fila"]))
                print("Fila borrada.")
            else:
                print("Borrado cancelado.")

        self._pasos(
            pasos, completar,
            titulo="Borrar una fila",
            descripcion="Todos sus valores volverán al valor inicial.",
            boton="Aplicar",
        )

    def del_columna(self) -> None:
        pasos = [
            {"name": "columna", "prompt": "Columna a borrar (número o letra)", "example": "B", "required": True},
            {"name": "confirmar", "prompt": "Confirmar borrado", "type": "select", "value": "no", "options": [{"value": "no", "label": "No, conservar la columna"}, {"value": "si", "label": "Sí, borrar la columna"}], "validator": self._valida_booleano},
        ]

        def completar(datos: dict[str, str]) -> None:
            if not _booleano(datos["confirmar"]):
                print("Borrado cancelado.")
                return
            celda = self.franky.get_celda(fila=0, columna=_valor(datos["columna"]))
            if not celda:
                print("Columna no encontrada.")
                return
            self.franky.delete(columna=celda.columna)
            print("Columna borrada.")

        self._pasos(
            pasos, completar,
            titulo="Borrar una columna",
            descripcion="Todos sus valores volverán al valor inicial.",
            boton="Aplicar",
        )

    # ■ RANGOS
    def info_RANGO(self) -> None:
        print(
            "Un rango agrupa celdas con nombre, celda inicial y dimension. "
            "Puede consultarse, imprimirse, eliminarse y sincronizarse con PULL."
        )

    def crear_rango(self) -> None:
        pasos = [
            {"name": "nombre", "prompt": "Nombre del rango", "example": "zona_ventas", "required": True},
            {"name": "celda", "prompt": "Celda inicial", "example": "A:0", "required": True},
            {"name": "dimension", "prompt": "Dimensión o celda final", "example": "3x4 o M:8", "required": True},
        ]

        def completar(datos: dict[str, str]) -> None:
            rango = self.franky.crear_rango(
                nombre=datos["nombre"], celda_inicio=datos["celda"], dimension=datos["dimension"]
            )
            print("Rango creado." if rango else "No se pudo crear el rango.")

        self._pasos(
            pasos, completar,
            titulo="Crear rango",
            descripcion="Crea un rango con nombre dentro del tablero actual.",
            boton="Crear rango",
        )

    def buscar_rango(self) -> None:
        def completar(nombre: str) -> bool:
            resultado = self.franky if not nombre.strip() else self.franky.buscar_rango(nombre_rango=nombre)
            print(resultado if resultado else "Rango no encontrado.")
            return True

        self._pedir(
            "Nombre del rango", completar,
            titulo="Buscar rango", ejemplo="zona_ventas", boton="Buscar",
            obligatorio=False,
        )

    def delete_rango(self) -> None:
        def completar(nombre: str) -> bool:
            resultado = self.franky.delete(rango=nombre, b_rango=True)
            print(resultado if resultado else "Rango no encontrado.")
            return True

        self._pedir(
            "Nombre del rango a eliminar", completar,
            titulo="Eliminar rango", ejemplo="zona_ventas", boton="Eliminar rango",
        )

    def print_rango(self) -> None:
        def completar(nombre: str) -> bool:
            rango = self.franky.buscar_rango(nombre_rango=nombre)
            if not rango:
                print("Rango no encontrado.")
                return False
            rango.imprimir(sp_between=2)
            return True

        self._pedir(
            "Nombre del rango a imprimir", completar,
            titulo="Imprimir rango", ejemplo="zona_ventas", boton="Imprimir",
        )

    def ver_info_rangos(self) -> None:
        pasos = [
            {"name": "nombre", "prompt": "Nombre exacto (opcional)", "example": "zona_ventas"},
            {"name": "like", "prompt": "Filtro parcial LIKE (opcional)", "example": "zona"},
            {"name": "flag", "prompt": "Flag (opcional)", "example": "ROW_SYS"},
        ]
        self._pasos(
            pasos,
            lambda datos: self.franky.ver_rangos(
                nombre_rango=datos["nombre"], like_name=datos["like"], flag=datos["flag"]
            ),
            titulo="Ver información de rangos",
            descripcion="Puedes usar uno de los filtros o dejarlos todos vacíos.",
            boton="Consultar",
        )

    def pull(self) -> None:
        def completar(nombre: str) -> bool:
            if nombre.strip():
                self.franky.pull(rango=nombre)
            else:
                self.franky.pull_all()
            print("Datos enviados al rango o rangos seleccionados.")
            return True

        self._pedir(
            "Nombre del rango", completar,
            titulo="Llevar datos a rango",
            descripcion="Si lo dejas vacío se actualizarán todos los rangos.",
            ejemplo="zona_ventas", boton="Actualizar", obligatorio=False,
        )

    # ■ MISCELANEA (sin opciones de color)
    def push_masivo(self) -> None:
        matriz = [[False, None, "Kun"], [4, 5.5, 6, "Ey You"], [True, 1, "Vygostsky"]]

        def completar(celda: str) -> bool:
            self.franky.push(data_push=matriz, celda_inicio=celda)
            print(f"Matriz insertada: {matriz}")
            self.franky.imprimir(ancho_columna=0, sp_between=0)
            return True

        self._pedir(
            "Celda inicial para la matriz", completar,
            titulo="Push masivo de ejemplo", ejemplo="A:0", boton="Insertar ejemplo",
        )

    # def impresion_masiva(self) -> None:
    #     matriz = [["wIP", 12, "14", 16], [23, "25", 27], [True, "WIP", None]]
    #     rango = Rango(
    #         nombre_rango="r2d2", celda_inicio="B:0", dimension="5x5", valor_default="-"
    #     )
    #     rango.push(data_push=matriz, celda_inicio="C:2")
    #     print("Rango de demostracion en modo MAX:")
    #     rango.imprimir(sp_between=2)

    def get_datos_generales(self) -> None:
        print(f"Ultima fila usada: {self.franky.last_fila_used()}")
        print(f"Ultima columna usada: {self.franky.get_last_columna_used()}")
        print(f"Maximos por columna: {self.franky.get_lst_max_columnas()}")
        print(f"Longitudes por fila: {self.franky.get_lstlen_valores_xfila()}")

    def cambia_cabecera(self) -> None:
        def completar(texto: str) -> bool:
            if not texto:
                print("Cabecera sin cambios.")
                return True
            self.franky.set_head(data_push=texto)
            print("Cabecera actualizada.")
            return True

        self._pedir(
            "Nueva cabecera", completar,
            titulo="Cambiar cabecera", ejemplo="Resumen de ventas",
            boton="Cambiar cabecera", obligatorio=False,
        )

    def cambia_pie(self) -> None:
        def completar(texto: str) -> bool:
            if not texto.strip():
                print("Pie sin cambios.")
                return True
            valores = _lista(texto)
            if valores is None:
                return False
            self.franky.set_pie(data_push=valores)
            print("Pie actualizado.")
            return True

        self._pedir(
            "Nuevo pie", completar,
            titulo="Cambiar pie",
            descripcion="Escribe una lista Python o varios valores separados por comas.",
            ejemplo="Página 1, Fin", boton="Cambiar pie", obligatorio=False,
        )

    def set_estilo_marco(self) -> None:
        def completar(estilo: str) -> bool:
            if not estilo.strip():
                print("Escribe un nombre de estilo.")
                return False
            self.franky.style(estilo=estilo.strip())
            print(f"Estilo cambiado a {estilo.strip()}.")
            self.franky.imprimir()
            return True

        self._pedir(
            "Estilo del marco", completar,
            titulo="Cambiar tipo de marco",
            descripcion="Estilos disponibles: franky, default, unicode, doble, vacío, moderno y elegante.",
            ejemplo="unicode", boton="Cambiar estilo",
        )
