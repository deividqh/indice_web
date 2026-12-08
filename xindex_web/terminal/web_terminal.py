import io
import re
from contextlib import redirect_stderr, redirect_stdout
from typing import Any, Callable

from pyscript import document, when
from xindex_web.terminal.formulario_terminal import FormularioTerminal
from xindex_web.terminal.validacion_datos import validar_datos
from xindex_web.xindex.classXindeX import Over_Main
""" • Este archivo contiene la clase XindeXWebTerminal. Puedes copiarlo y usarlo exactamente igual en cualquier otro proyecto web futuro que utilice XindeX. 
• La clase XindeXWebTerminal encapsula la lógica de la terminal web y la interacción con el DOM, 
permitiendo que tu aplicación web se comunique con el motor XindeX sin depender de un bucle de entrada estándar."""

class XindeXWebTerminal:
    """ 
    ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
    Motor genérico para ejecutar menús XindeX en una terminal web con PyScript.
    ■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■■
    """

    ANSI_PATTERN = re.compile(r"\x1b(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])")
    DISABLED_PREFIXES = ("=>", "[")
    DISABLED_COMMANDS = ("list", "listar", "stop", "kill", "@", "$")

    def __init__(
        self,
        title: str = "Web Terminal",
        root_menu_title: str = "MenuPpal",
        tipo_index: str = "a",
        pad_x: int = 5,
        default_placeholder: str = "Escribe una opción, por ejemplo a.1",
        selectors: dict[str, str] | None = None,
    ) -> None:
        self.title = title
        self.root_menu_title = root_menu_title
        self.pad_x = pad_x
        self.default_placeholder = default_placeholder

        # Selectores del DOM por defecto (coinciden con tu index.html)
        dom_selectors = {
            "output": "#terminal-output",
            "status": "#runtime-status",
            "form": "#command-form",
            "input": "#command-input",
            "submit": "#command-submit",
        }
        if selectors:
            dom_selectors.update(selectors)

        self.selectors = dom_selectors
        self.terminal_output = document.querySelector(dom_selectors["output"])
        self.runtime_status = document.querySelector(dom_selectors["status"])
        self.command_input = document.querySelector(dom_selectors["input"])
        self.command_submit = document.querySelector(dom_selectors["submit"])

        # Motor XindeX sin bucle input()
        self.menu = Over_Main(tipo_index=tipo_index, b_mode_all=True, b_loop=True)

        # ■ El formulario es genérico y no conoce ni XindeX ni el objeto del usuario.
        self.formulario = FormularioTerminal()
        self._active_form_title = ""

        # Estado para conversaciones de varios pasos: almacena la función que procesará la respuesta
        self._pending_callback: Callable[[str], None] | None = None

    def clean_text(self, value: object) -> str:
        """Elimina códigos ANSI (Colorama) y retornos de carro."""
        return self.ANSI_PATTERN.sub("", str(value)).replace("\r", "")

    def capture_output( self, callback: Callable[..., Any], *args: Any, **kwargs: Any  ) -> tuple[Any, str]:
        """
        Ejecuta una función capturando todo lo que imprime por stdout/stderr.
        """
        buffer = io.StringIO()
        with redirect_stdout(buffer), redirect_stderr(buffer):
            result = callback(*args, **kwargs)
        return result, self.clean_text(buffer.getvalue())

    def append_output(self, value: object) -> None:
        """Añade texto al final de la terminal web y desplaza el scroll."""
        text = self.clean_text(value)
        if not text:
            return

        current = self.terminal_output.textContent
        separator = "" if not current or current.endswith("\n") else "\n"
        self.terminal_output.textContent = f"{current}{separator}{text}"
        self.terminal_output.scrollTop = self.terminal_output.scrollHeight

    def replace_output(self, value: object) -> None:
        """Sustituye todo el contenido de la terminal web."""
        self.terminal_output.textContent = self.clean_text(value)
        self.terminal_output.scrollTop = 0

    def ask_user(self, prompt: str, next_callback: Callable[[str], None]) -> None:
        """Pide un dato adicional al usuario y registra qué función lo procesará."""
        self._pending_callback = next_callback
        self.command_input.placeholder = prompt
        print(f"{prompt}\nEscribe 'cancelar' para volver al menú.")

    def ask_form(
        self,
        title: str,
        fields: list[dict[str, Any]],
        on_complete: Callable[[dict[str, str]], Any],
        description: str = "",
        submit_label: str = "Ejecutar",
    ) -> None:
        """Abre el panel inferior y conserva la terminal como historial."""
        self._active_form_title = title
        self.command_input.disabled = True
        self.command_submit.disabled = True
        self.append_output(
            f"Acción pendiente: {title}.\nCompleta los datos en el panel inferior."
        )

        self.formulario.open(
            title=title,
            fields=fields,
            description=description,
            submit_label=submit_label,
            on_submit=lambda answers: self._complete_form(on_complete, answers),
            on_cancel=self._cancel_form,
        )

    def pedir_datos_user(
        self,
        titulo: str,
        campos: list[dict[str, Any]],
        al_completar: Callable[[dict[str, Any]], Any],
        descripcion: str = "",
        texto_boton: str = "Ejecutar",
    ) -> None:
        """Pide datos, los valida y entrega valores correctamente tipados."""
        if not isinstance(titulo, str) or not titulo.strip():
            raise ValueError("El título del formulario no puede estar vacío.")
        if not isinstance(campos, list) or not campos:
            raise ValueError("El formulario debe contener al menos un campo.")
        if not callable(al_completar):
            raise TypeError("al_completar debe ser una función.")

        # ■ La API pública usa nombres claros en español y aquí se traduce
        #   al formato interno que ya entiende FormularioTerminal.
        campos_formulario = []
        nombres_usados = set()
        for campo in campos:
            campo_normalizado = self._normalizar_campo_user(campo)
            nombre = campo_normalizado["name"]
            if nombre in nombres_usados:
                raise ValueError(f"El campo {nombre!r} está repetido.")
            nombres_usados.add(nombre)
            campos_formulario.append(campo_normalizado)

        def _validar_y_completar(respuestas: dict[str, str]) -> Any:
            resultado = validar_datos(respuestas, campos)
            if not resultado.valido:
                self.formulario.mostrar_errores(resultado.errores)
                return False
            return al_completar(resultado.datos)

        self.ask_form(
            title=titulo.strip(),
            fields=campos_formulario,
            on_complete=_validar_y_completar,
            description=descripcion,
            submit_label=texto_boton,
        )

    def _normalizar_campo_user(self, campo: dict[str, Any]) -> dict[str, Any]:
        """Traduce la descripción pública de un campo al formato visual interno."""
        if not isinstance(campo, dict):
            raise TypeError("Cada campo debe ser un diccionario.")

        nombre = campo.get("nombre")
        if not isinstance(nombre, str) or not nombre.strip():
            raise ValueError("Cada campo necesita un nombre no vacío.")

        opciones = []
        for opcion in campo.get("opciones", []):
            if isinstance(opcion, dict):
                valor = opcion.get("valor", opcion.get("value", ""))
                etiqueta = opcion.get("etiqueta", opcion.get("label", valor))
            else:
                valor = opcion
                etiqueta = opcion
            opciones.append({"value": str(valor), "label": str(etiqueta)})

        tipo_dato = campo.get("tipo", str)
        control = campo.get("control") or self._control_por_tipo(
            tipo_dato,
            tiene_opciones=bool(opciones),
        )

        return {
            "name": nombre.strip(),
            "label": campo.get("etiqueta", nombre.strip()),
            "example": campo.get("ejemplo", ""),
            "type": control,
            "options": opciones,
            "value": campo.get("valor_inicial", ""),
            "required": campo.get("obligatorio", True),
            # ■ LA VALIDACIÓN TIPADA SE HACE AL ENVIAR TODO EL FORMULARIO.
            "validator": None,
            "strip": campo.get("limpiar", True),
        }

    @staticmethod
    def _control_por_tipo(tipo: Any, tiene_opciones: bool = False) -> str:
        """Elige un control razonable sin convertir todavía el valor recibido."""
        tipo_normalizado = tipo.upper() if isinstance(tipo, str) else tipo
        if tiene_opciones or tipo_normalizado in (bool, "BETWEEN"):
            return "select"
        if tipo_normalizado in (int, float):
            return "number"
        if tipo_normalizado in (list, tuple, set, "MATRIX", "MATRIZ"):
            return "textarea"
        return "text"

    def _complete_form(
        self,
        callback: Callable[[dict[str, str]], Any],
        answers: dict[str, str],
    ) -> bool:
        """Ejecuta la acción, muestra su salida y recupera la caja de comandos."""
        try:
            result, output = self.capture_output(callback, answers)
        except Exception as error:
            self.formulario.alert.textContent = f"No se pudo ejecutar la acción: {error}"
            self.formulario.alert.hidden = False
            return False

        if output:
            self.append_output(output)

        if result is False:
            if self.formulario.alert.hidden:
                self.formulario.alert.textContent = (
                    output.strip() or "Revisa los datos antes de continuar."
                )
                self.formulario.alert.hidden = False
            return False

        self.append_output(f"Acción completada: {self._active_form_title}.")
        self._restore_command_input()
        return True

    def _cancel_form(self) -> None:
        """Anula por completo el comando asociado al formulario abierto."""
        title = self._active_form_title or "acción pendiente"
        self.append_output(f"Acción cancelada: {title}.")
        self._restore_command_input()

    def _restore_command_input(self) -> None:
        """Devuelve el foco y el estado normal a la terminal."""
        self._active_form_title = ""
        self.command_input.disabled = False
        self.command_submit.disabled = False
        self.command_input.placeholder = self.default_placeholder
        self.command_input.focus()

    def cancel_pending(self) -> None:
        """Cancela cualquier pregunta pendiente y restaura el estado normal."""
        self._pending_callback = None
        self.command_input.placeholder = self.default_placeholder

    def build_menu_from_structure(self, menu_structure: list[dict[str, Any]]) -> None:
        """Construye la jerarquía de menús XindeX a partir de una lista de diccionarios."""
        for branch in menu_structure:
            self.menu.addX(
                titulo=branch["titulo"],
                padre=branch.get("padre"),
                ipadre=branch.get("ipadre"),
                lst_items=branch["items"],
            )

    def render_menu(self) -> str:
        """Prepara el menú principal de XindeX y devuelve su representación en texto."""
        self.menu.head_datapush = self.title
        self.menu.pad_x = self.pad_x
        self.menu.menu_dvd = self.menu.get_menudvd(titulo=self.root_menu_title)
        self.menu.load_modulo_genetico_x(titulo=self.root_menu_title)

        _, output = self.capture_output(
            self.menu.load_modulo_impresion_x,
            menu_dvd=self.menu.menu_dvd,
            lista_m_i_l_a_n_p_i_f=self.menu.lst__men_itm_lev_ape_name_padr_ipadr_func,
            lst_keys=self.menu.lst_keys,
            lst_opts_ok=self.menu.lst_opts_ok,
        )
        return output

    def _build_response_dict(self, command: str) -> dict[str, Any]:
        """Traduce el comando textual al diccionario esperado por XindeX."""
        response: dict[str, Any] = {
            "pre": None,
            "respuesta": command,
            "pos": None,
            "xindex": None,
        }

        if command in ("<", "?", "??", "help", "#"):
            return response

        if command.startswith("="):
            response["pre"] = "="
            response["respuesta"] = command[1:].strip()
        elif command.startswith('"') and command.endswith('"') and len(command) > 1:
            response["pre"] = '"'
            response["respuesta"] = command[1:-1].strip()
            response["pos"] = '"'

        if response["pre"] is None or response["pre"] == "=":
            response["xindex"] = self.menu.get_xindex(
                menu_dvd=self.menu.menu_dvd,
                dicc_respuesta=response,
                lista_m_i_l_a_n_p_i_f=self.menu.lst__men_itm_lev_ape_name_padr_ipadr_func,
            )

        return response

    def process_command(self, raw_command: str) -> str:
        """Procesa un comando o una respuesta pendiente."""
        normalized = raw_command.strip()

        # 1. Si hay una pregunta pendiente en curso
        if self._pending_callback is not None:
            if normalized.lower() == "cancelar":
                self.cancel_pending()
                return "Acción cancelada. Escribe < para volver a mostrar el menú."

            callback = self._pending_callback
            # Limpiamos el estado antes de ejecutar; si el callback necesita otro paso,
            # volverá a llamar a self.ask_user()
            self.cancel_pending()
            _, output = self.capture_output(callback, raw_command)
            return output

        # 2. Validaciones estándar de comandos
        if not normalized:
            return "Escribe una opción antes de ejecutar."

        if normalized == "<<<":
            return "La sesión web permanece abierta. Escribe < para volver a mostrar el menú."

        lowered = normalized.lower()
        if normalized.startswith(self.DISABLED_PREFIXES) or lowered.startswith(self.DISABLED_COMMANDS):
            return (
                "Este comando utiliza procesos o funciones propias de la versión CLI. "
                "Está disponible en el repositorio original."
            )

        if normalized == "<":
            return self.render_menu()

        # 3. Ejecución en XindeX
        response = self._build_response_dict(normalized)
        is_direct = normalized in ("?", "??", "help", "#")
        is_search = response["pre"] == '"'

        if response["xindex"] is None and not is_direct and not is_search:
            return f"Opción no encontrada: {normalized}"

        _, output = self.capture_output(
            self.menu.terminator_executor,
            dicc_respuesta=response,
            titulo_menu=self.menu.menu_dvd.titulo,
        )
        if self.formulario.is_open:
            return output
        return output or f"Comando procesado: {normalized}"

    def start(self, init_callback: Callable[[], Any] | None = None) -> None:
        """Inicializa la terminal, conecta los eventos del DOM y muestra el menú."""

        @when("submit", self.selectors["form"])
        def _on_submit(event: Any) -> None:
            event.preventDefault()
            command = str(self.command_input.value)
            self.append_output(f"\n> {command}\n")

            try:
                self.append_output(self.process_command(command))
            except Exception as error:
                self.append_output(f"Error al procesar el comando: {error}")

            self.command_input.value = ""
            self.command_input.focus()

        try:
            init_output = ""
            if init_callback is not None:
                _, init_output = self.capture_output(init_callback)

            menu_output = self.render_menu()
            self.replace_output(f"{init_output}{menu_output}" or f"{self.title} preparado.")
            self.runtime_status.textContent = "Python preparado"
            self.runtime_status.dataset.state = "ready"
            self.command_input.disabled = False
            self.command_submit.disabled = False
            self.command_input.focus()
        except Exception as error:
            self.replace_output(f"No se pudo iniciar {self.title}:\n{error}")
            self.runtime_status.textContent = "Error de inicio"
            self.runtime_status.dataset.state = "error"
