import json
from pathlib import Path
from typing import Any


class class_txt_to_menu:
    """Convierte un menu anidado a texto indentado y realiza el proceso inverso.

    Cada elemento del menu debe contener siempre estas tres claves:
    - titulo: texto visible del elemento.
    - accion: identificador de la accion o None si no tiene accion.
    - submenus: lista con sus elementos hijos.

    Formato de cada linea:
        Titulo ► accion
    """

    CLAVES_ITEM = {"titulo", "accion", "submenus"}

    def __init__(self, espacios_por_nivel: int = 4, separador: str = " ► ") -> None:
        # ■ La indentacion debe ser fija para poder reconstruir cada nivel.
        if not isinstance(espacios_por_nivel, int) or espacios_por_nivel <= 0:
            raise ValueError("espacios_por_nivel debe ser un entero mayor que cero.")

        # ■ El separador permite distinguir el titulo de la accion.
        if not isinstance(separador, str) or not separador:
            raise ValueError("separador debe ser una cadena no vacia.")

        self.espacios_por_nivel = espacios_por_nivel
        self.separador = separador
        self.avisos: list[str] = []

    def interpretar_menu_externo(self, nombre_archivo: str | Path) -> list[dict[str, Any]]:
        """
            >>> Lee un menu .json o .txt y devuelve su estructura normalizada.
        """
        ruta_archivo = Path(nombre_archivo)
        extension = ruta_archivo.suffix.lower()

        if extension not in (".json", ".txt"):
            raise ValueError("El menu externo debe ser un archivo .json o .txt.")
        if not ruta_archivo.is_file():
            raise FileNotFoundError(f"No se encontro el archivo {ruta_archivo}.")

        if extension == ".txt":
            # ■ El lector de texto conserva sus avisos de indentacion.
            texto = ruta_archivo.read_text(encoding="utf-8")
            estructura = self.texto_a_estructura(texto)
        else:
            # ■ Un JSON incorrecto debe avisar claramente y no crear un menu parcial.
            self.avisos = []
            try:
                with ruta_archivo.open("r", encoding="utf-8") as archivo:
                    estructura = json.load(archivo)
            except json.JSONDecodeError as error:
                raise ValueError(
                    f"El archivo {ruta_archivo} no contiene un JSON valido."
                ) from error

        return self._normalizar_estructura(estructura)

    def estructura_a_texto(self, estructura: list[dict[str, Any]]) -> str:
        """Convierte una estructura de diccionarios y listas a texto indentado."""
        if not isinstance(estructura, list):
            raise TypeError("La estructura principal debe ser una lista.")

        lineas: list[str] = []
        self._agregar_lineas(estructura, nivel=0, lineas=lineas, ruta="menu")
        return "\n".join(lineas)

    def texto_a_estructura(self, texto: str) -> list[dict[str, Any]]:
        """Convierte un menu de texto indentado a diccionarios y listas."""
        if not isinstance(texto, str):
            raise TypeError("El menu de texto debe ser una cadena.")

        # ■ Los avisos pertenecen unicamente a la conversion actual.
        self.avisos = []
        raiz: list[dict[str, Any]] = []

        # ■ La pila conserva el ultimo elemento encontrado en cada nivel.
        pila: list[dict[str, Any]] = []
        nivel_bloqueado: int | None = None

        for numero_linea, linea in enumerate(texto.splitlines(), start=1):
            if not linea.strip():
                continue

            espacios = len(linea) - len(linea.lstrip(" "))
            nivel_aproximado = (
                espacios + self.espacios_por_nivel - 1
            ) // self.espacios_por_nivel

            # ■ Si un padre fue descartado, tampoco admitimos sus descendientes.
            if nivel_bloqueado is not None:
                if nivel_aproximado > nivel_bloqueado:
                    self._agregar_aviso(
                        numero_linea,
                        "no existe un padre valido para este elemento",
                    )
                    continue
                nivel_bloqueado = None

            if "\t" in linea:
                self._agregar_aviso(
                    numero_linea,
                    "usa espacios y no tabulaciones",
                )
                nivel_bloqueado = nivel_aproximado
                continue

            if espacios % self.espacios_por_nivel != 0:
                self._agregar_aviso(
                    numero_linea,
                    f"la indentacion debe ser multiplo de {self.espacios_por_nivel}",
                )
                nivel_bloqueado = nivel_aproximado
                continue

            nivel = espacios // self.espacios_por_nivel
            contenido = linea[espacios:].strip()

            # ■ Conservamos compatibilidad con los textos antiguos que usaban guion.
            if contenido.startswith("- "):
                contenido = contenido[2:].strip()

            separador_limpio = self.separador.strip()
            if separador_limpio in contenido:
                titulo, accion = contenido.split(separador_limpio, maxsplit=1)
                accion = self._normalizar_accion(accion)
            else:
                titulo = contenido
                accion = None

            titulo = titulo.strip()
            if not titulo:
                self._agregar_aviso(numero_linea, "el titulo esta vacio")
                nivel_bloqueado = nivel
                continue

            # ■ No se puede saltar un nivel porque faltaria el elemento padre.
            if nivel > len(pila):
                self._agregar_aviso(
                    numero_linea,
                    f"no se puede saltar directamente al nivel {nivel}",
                )
                nivel_bloqueado = nivel
                continue

            nuevo_item = {
                "titulo": titulo,
                "accion": accion,
                "submenus": [],
            }

            if nivel == 0:
                raiz.append(nuevo_item)
            else:
                padre = pila[nivel - 1]
                padre["submenus"].append(nuevo_item)

            # ■ Eliminamos ramas anteriores y guardamos el item actual.
            pila = pila[:nivel]
            pila.append(nuevo_item)

        return raiz

    def _normalizar_accion(self, accion: Any) -> str | None:
        """Convierte las distintas formas de accion vacia en None."""
        if accion is None:
            return None
        if not isinstance(accion, str):
            return accion

        accion_limpia = accion.strip()
        if accion_limpia.casefold() == "none" or accion_limpia in ("", '""', "''"):
            return None
        return accion_limpia

    def _agregar_aviso(self, numero_linea: int, mensaje: str) -> None:
        """Registra una linea invalida sin detener la conversion completa."""
        self.avisos.append(f"Linea {numero_linea} ignorada: {mensaje}.")

    def _normalizar_estructura(
        self,
        estructura: list[dict[str, Any]],
        ruta: str = "menu",
    ) -> list[dict[str, Any]]:
        """Valida el arbol y unifica todas las acciones vacias como None."""
        if not isinstance(estructura, list):
            raise TypeError("La estructura principal del menu debe ser una lista.")

        estructura_normalizada: list[dict[str, Any]] = []
        for indice, item in enumerate(estructura):
            ruta_item = f"{ruta}[{indice}]"
            self._validar_item(item, ruta_item)

            estructura_normalizada.append(
                {
                    "titulo": item["titulo"],
                    "accion": self._normalizar_accion(item["accion"]),
                    "submenus": self._normalizar_estructura( item["submenus"], ruta=f"{ruta_item}.submenus", ),
                }
            )

        return estructura_normalizada

    def puente_to_menu(
        self,
        origen: list[dict[str, Any]] | str,
        xindex: Any,
        acciones: Any = None,
        titulo_raiz: str = "MenuPpal",
    ) -> Any:
        """Convierte una estructura o texto indentado en menus XindeX."""
        if isinstance(origen, str):
            estructura = self._normalizar_estructura(
                self.texto_a_estructura(origen)
            )
        elif isinstance(origen, list):
            estructura = self._normalizar_estructura(origen)
        else:
            raise TypeError("origen debe ser una lista o un texto indentado.")

        if not estructura:
            raise ValueError("El menu no puede estar vacio.")
        if not callable(getattr(xindex, "addX", None)):
            raise TypeError("xindex debe contener un metodo addX().")
        if not isinstance(titulo_raiz, str) or not titulo_raiz.strip():
            raise ValueError("titulo_raiz debe ser una cadena no vacia.")

        # ■ El contador garantiza identificadores internos unicos para XindeX.
        contador_submenus = [0]
        self._crear_menu_xindex(
            elementos=estructura,
            xindex=xindex,
            acciones=acciones,
            titulo_menu=titulo_raiz.strip(),
            padre=None,
            ipadre=None,
            contador_submenus=contador_submenus,
            ruta="menu",
        )
        return xindex

    def _crear_menu_xindex(
        self,
        elementos: list[dict[str, Any]],
        xindex: Any,
        acciones: Any,
        titulo_menu: str,
        padre: str | None,
        ipadre: str | None,
        contador_submenus: list[int],
        ruta: str,
    ) -> None:
        """Crea un nivel de XindeX y despues procesa sus submenus."""
        items_xindex: list[tuple[str, Any]] = []
        titulos_vistos: set[str] = set()

        for indice, item in enumerate(elementos):
            ruta_item = f"{ruta}[{indice}]"
            self._validar_item(item, ruta_item)

            titulo = item["titulo"]
            titulo_comparable = titulo.casefold()
            if titulo_comparable in titulos_vistos:
                raise ValueError(
                    f"{ruta}: no puede contener titulos repetidos entre hermanos."
                )
            titulos_vistos.add(titulo_comparable)

            # ■ Una accion no registrada es valida y se envia a XindeX como None.
            nombre_accion = self._normalizar_accion(item["accion"])
            accion = self._resolver_accion(nombre_accion, acciones)
            if accion is not None and not callable(accion):
                raise TypeError(
                    f"La accion {nombre_accion!r} de {ruta_item} no es callable."
                )

            items_xindex.append((titulo, accion))

        menu_creado = xindex.addX(
            titulo=titulo_menu,
            padre=padre,
            ipadre=ipadre,
            lst_items=items_xindex,
        )
        if menu_creado is None or menu_creado is False:
            raise RuntimeError(f"XindeX no pudo crear el menu {titulo_menu!r}.")

        for indice, item in enumerate(elementos):
            if not item["submenus"]:
                continue

            contador_submenus[0] += 1
            titulo_submenu = (
                f"{titulo_menu}__{contador_submenus[0]}__{item['titulo']}"
            )
            self._crear_menu_xindex(
                elementos=item["submenus"],
                xindex=xindex,
                acciones=acciones,
                titulo_menu=titulo_submenu,
                padre=titulo_menu,
                ipadre=item["titulo"],
                contador_submenus=contador_submenus,
                ruta=f"{ruta}[{indice}].submenus",
            )

    def _resolver_accion(self, nombre_accion: str | None, acciones: Any) -> Any:
        """Busca una accion en un diccionario, un proveedor de métodos o None."""
        if nombre_accion is None or acciones is None:
            return None

        # ■ Conservamos compatibilidad con los registros antiguos en diccionarios.
        if isinstance(acciones, dict):
            return acciones.get(nombre_accion)

        # ■ El proveedor permite que XindeX reciba métodos con nombres legibles.
        return getattr(acciones, nombre_accion, None)

    def _agregar_lineas(
        self,
        elementos: list[dict[str, Any]],
        nivel: int,
        lineas: list[str],
        ruta: str,
    ) -> None:
        """Recorre recursivamente la estructura y crea sus lineas de texto."""
        for indice, item in enumerate(elementos):
            ruta_item = f"{ruta}[{indice}]"
            self._validar_item(item, ruta_item)

            titulo = item["titulo"].strip()
            accion = self._normalizar_accion(item["accion"])
            sangria = " " * (nivel * self.espacios_por_nivel)

            linea = f"{sangria}{titulo}"
            if accion is not None:
                linea += f"{self.separador}{accion}"
            lineas.append(linea)
            self._agregar_lineas(
                item["submenus"],
                nivel=nivel + 1,
                lineas=lineas,
                ruta=f"{ruta_item}.submenus",
            )

    def _validar_item(self, item: dict[str, Any], ruta: str) -> None:
        """Valida que un elemento pueda convertirse sin perder informacion."""
        if not isinstance(item, dict):
            raise TypeError(f"{ruta} debe ser un diccionario.")

        claves = set(item)
        if claves != self.CLAVES_ITEM:
            faltan = sorted(self.CLAVES_ITEM - claves)
            sobran = sorted(claves - self.CLAVES_ITEM)
            raise ValueError(
                f"{ruta} debe contener exactamente titulo, accion y submenus. "
                f"Faltan: {faltan}. Sobran: {sobran}."
            )

        titulo = item["titulo"]
        accion = item["accion"]
        submenus = item["submenus"]

        if not isinstance(titulo, str) or not titulo.strip():
            raise ValueError(f"{ruta}.titulo debe ser una cadena no vacia.")
        if accion is not None and not isinstance(accion, str):
            raise TypeError(f"{ruta}.accion debe ser una cadena o None.")
        if not isinstance(submenus, list):
            raise TypeError(f"{ruta}.submenus debe ser una lista.")

        if titulo != titulo.strip():
            raise ValueError(f"{ruta}.titulo no puede empezar o terminar con espacios.")
        if isinstance(accion, str) and accion and accion != accion.strip():
            raise ValueError(f"{ruta}.accion no puede empezar o terminar con espacios.")

        if "\n" in titulo or "\r" in titulo:
            raise ValueError(f"{ruta}.titulo no puede contener saltos de linea.")
        if isinstance(accion, str) and ("\n" in accion or "\r" in accion):
            raise ValueError(f"{ruta}.accion no puede contener saltos de linea.")
        if "\t" in titulo or (isinstance(accion, str) and "\t" in accion):
            raise ValueError(f"{ruta} no puede contener tabulaciones.")
        if self.separador.strip() in titulo:
            raise ValueError(
                f"{ruta}.titulo no puede contener el separador {self.separador!r}."
            )


