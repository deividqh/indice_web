import ast
import re
from dataclasses import dataclass
from typing import Any, Callable


# ■ DISTINGUE UN CAMPO SIN DEFAULT DE UN DEFAULT DEFINIDO COMO NONE.
SIN_VALOR_POR_DEFECTO = object()


@dataclass(frozen=True)
class ResultadoValidacion:
    """Resultado común de validar y convertir un solo dato."""

    valido: bool
    valor: Any = None
    error: str = ""


@dataclass(frozen=True)
class ResultadoDatos:
    """Resultado de validar todos los campos de un formulario."""

    valido: bool
    datos: dict[str, Any]
    errores: dict[str, str]


def validar_datos(
    datos: dict[str, Any],
    campos: list[dict[str, Any]],
) -> ResultadoDatos:
    """Valida un diccionario completo usando el esquema de pedir_datos_user."""
    if not isinstance(datos, dict):
        raise TypeError("Los datos deben ser un diccionario.")
    if not isinstance(campos, list):
        raise TypeError("Los campos deben ser una lista.")

    datos_validados: dict[str, Any] = {}
    errores: dict[str, str] = {}

    for campo in campos:
        nombre = campo["nombre"]
        resultado = validar_dato(
            valor=datos.get(nombre),
            tipo=campo.get("tipo", str),
            obligatorio=campo.get("obligatorio", True),
            valor_por_defecto=campo.get(
                "valor_por_defecto",
                SIN_VALOR_POR_DEFECTO,
            ),
            opciones=campo.get("opciones"),
            convertidor=campo.get("convertidor"),
            validador=campo.get("validador"),
            limpiar=campo.get("limpiar", True),
        )

        if resultado.valido:
            datos_validados[nombre] = resultado.valor
        else:
            errores[nombre] = resultado.error

    return ResultadoDatos(
        valido=not errores,
        datos=datos_validados,
        errores=errores,
    )


def validar_dato(
    valor: Any,
    tipo: Any = str,
    obligatorio: bool = True,
    valor_por_defecto: Any = SIN_VALOR_POR_DEFECTO,
    opciones: list[Any] | None = None,
    convertidor: Callable[[Any], Any] | None = None,
    validador: Callable[[Any], Any] | None = None,
    limpiar: bool = True,
) -> ResultadoValidacion:
    """Convierte un valor sin conocer el formulario ni la clase del usuario."""
    tipo_normalizado = _normalizar_tipo(tipo)
    valor_preparado = _preparar_valor(valor, limpiar)
    entrada_vacia = valor_preparado is None or (
        isinstance(valor_preparado, str) and not valor_preparado.strip()
    )

    if entrada_vacia:
        if obligatorio:
            return ResultadoValidacion(False, error="El dato es obligatorio.")
        if valor_por_defecto is SIN_VALOR_POR_DEFECTO:
            return ResultadoValidacion(True, None)
        valor_preparado = valor_por_defecto

    try:
        if convertidor is not None:
            valor_tipado = convertidor(valor_preparado)
        else:
            valor_tipado = _convertir_tipo(
                valor_preparado,
                tipo_normalizado,
                opciones,
            )
    except (TypeError, ValueError, SyntaxError):
        valor_tipado = None

    # ■ EN UN LITERAL, NONE ES UN VALOR VÁLIDO Y NO UN ERROR DE CONVERSIÓN.
    if (
        valor_tipado is None
        and valor_preparado is not None
        and tipo_normalizado != "LITERAL"
    ):
        return ResultadoValidacion(
            False,
            error=f"El valor no es válido para {_nombre_tipo(tipo_normalizado)}.",
        )

    if validador is not None:
        resultado_personalizado = _aplicar_validador(validador, valor_tipado)
        if not resultado_personalizado.valido:
            return resultado_personalizado
        valor_tipado = resultado_personalizado.valor

    return ResultadoValidacion(True, valor_tipado)


def convertir_matriz(valor: Any) -> list[list[Any]] | None:
    """Convierte una lista de listas sin ejecutar el texto recibido."""
    if isinstance(valor, str):
        try:
            valor = ast.literal_eval(valor)
        except (SyntaxError, ValueError):
            return None

    # ■ COMO EN TECLADO: PUEDE SER VACÍA, IRREGULAR Y CONTENER TIPOS MIXTOS.
    if not isinstance(valor, list):
        return None
    if not all(isinstance(fila, list) for fila in valor):
        return None
    return valor


def _convertir_tipo(valor: Any, tipo: Any, opciones: list[Any] | None) -> Any:
    """Aplica las conversiones genéricas disponibles para cualquier proyecto."""
    if tipo is str:
        return str(valor)
    if tipo is int:
        return _convertir_entero(valor)
    if tipo is float:
        return _convertir_decimal(valor)
    if tipo is bool:
        return _convertir_booleano(valor)
    if tipo in (list, tuple, set):
        coleccion = _convertir_coleccion(valor)
        return tipo(coleccion) if coleccion is not None else None
    if tipo == "LITERAL":
        return _convertir_literal(str(valor).strip())
    if tipo == "BETWEEN":
        return _convertir_opcion(valor, opciones)
    if tipo in ("MATRIX", "MATRIZ"):
        return convertir_matriz(valor)
    return None


def _convertir_entero(valor: Any) -> int | None:
    if isinstance(valor, bool):
        return None
    if isinstance(valor, int):
        return valor
    texto = str(valor).strip()
    return int(texto) if re.fullmatch(r"-?\d+", texto) else None


def _convertir_decimal(valor: Any) -> float | None:
    if isinstance(valor, bool):
        return None
    if isinstance(valor, (int, float)):
        return float(valor)
    texto = str(valor).strip()
    patron = r"[+-]?(?:\d*\.\d+|\d+\.\d*|\d+)"
    return float(texto) if re.fullmatch(patron, texto) else None


def _convertir_booleano(valor: Any) -> bool | None:
    if isinstance(valor, bool):
        return valor
    texto = str(valor).strip().lower()
    if texto in ("v", "verdad", "verdadero", "t", "true", "y", "yes", "si", "sí", "s", "1"):
        return True
    if texto in ("f", "false", "no", "n", "falso", "0"):
        return False
    return None


def _convertir_coleccion(valor: Any) -> list[Any] | None:
    if isinstance(valor, (list, tuple, set)):
        return list(valor)
    if not isinstance(valor, str):
        return None

    texto = valor.strip()
    if not texto:
        return None

    try:
        estructura = ast.literal_eval(texto)
    except (SyntaxError, ValueError):
        estructura = None

    if isinstance(estructura, (list, tuple, set)):
        return list(estructura)

    # ■ UN CORCHETE MAL CERRADO NO DEBE CONVERTIRSE EN UNA LISTA DE TEXTOS.
    if "[" in texto or "]" in texto:
        return None

    # ■ TAMBIÉN ADMITE LA FORMA HUMANA: 1, DOS, TRUE.
    elementos = [_convertir_literal(item.strip()) for item in texto.split(",")]
    return elementos if elementos and all(item != "" for item in elementos) else None


def _convertir_literal(valor: str) -> Any:
    try:
        return ast.literal_eval(valor)
    except (SyntaxError, ValueError):
        return valor


def _convertir_opcion(valor: Any, opciones: list[Any] | None) -> Any:
    for opcion in opciones or []:
        if isinstance(opcion, dict):
            valor_opcion = opcion.get("valor", opcion.get("value"))
        else:
            valor_opcion = opcion
        if str(valor_opcion).strip().upper() == str(valor).strip().upper():
            return valor_opcion
    return None


def _aplicar_validador(
    validador: Callable[[Any], Any],
    valor: Any,
) -> ResultadoValidacion:
    """Admite validadores booleanos o que devuelvan un mensaje concreto."""
    resultado = validador(valor)
    if isinstance(resultado, ResultadoValidacion):
        return resultado
    if isinstance(resultado, tuple) and len(resultado) == 2:
        valido, error = resultado
        return ResultadoValidacion(bool(valido), valor, "" if valido else str(error))
    if isinstance(resultado, str):
        return ResultadoValidacion(False, valor, resultado)
    if resultado:
        return ResultadoValidacion(True, valor)
    return ResultadoValidacion(False, valor, "El valor no cumple la validación requerida.")


def _preparar_valor(valor: Any, limpiar: bool) -> Any:
    if limpiar and isinstance(valor, str):
        return valor.strip()
    return valor


def _normalizar_tipo(tipo: Any) -> Any:
    return tipo.strip().upper() if isinstance(tipo, str) else tipo


def _nombre_tipo(tipo: Any) -> str:
    return tipo.__name__.upper() if isinstance(tipo, type) else str(tipo)
