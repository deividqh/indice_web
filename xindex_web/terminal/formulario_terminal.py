import io
from contextlib import redirect_stderr, redirect_stdout
from html import escape
from typing import Any, Callable

from pyscript import document, when


class FormularioTerminal:
    """Panel inferior genérico para recoger datos dentro de la terminal."""

    def __init__(self) -> None:
        # ■ El HTML es único; cada acción cambia solamente su contenido.
        self.layer = document.querySelector("#terminal-form-layer")
        self.title = document.querySelector("#action-form-title")
        self.description = document.querySelector("#action-form-description")
        self.fields_container = document.querySelector("#action-fields")
        self.alert = document.querySelector("#action-form-alert")
        self.submit_button = document.querySelector("#action-submit")
        self.discard_box = document.querySelector("#discard-confirm")

        self.fields: list[dict[str, Any]] = []
        self.on_submit: Callable[[dict[str, str]], Any] | None = None
        self.on_cancel: Callable[[], Any] | None = None
        self.is_open = False
        self.is_dirty = False

        self._connect_events()

    def _connect_events(self) -> None:
        """Conecta una sola vez todos los eventos del panel."""

        @when("submit", "#action-form")
        def _submit(event: Any) -> None:
            event.preventDefault()
            self._submit_form()

        @when("input", "#action-form")
        def _mark_dirty(event: Any) -> None:
            self.is_dirty = True

        @when("click", "#action-cancel")
        def _cancel(event: Any) -> None:
            self._request_cancel()

        @when("click", "#action-close")
        def _close(event: Any) -> None:
            self._request_cancel()

        @when("click", "#terminal-form-backdrop")
        def _backdrop(event: Any) -> None:
            self._request_cancel()

        @when("click", "#discard-continue")
        def _continue_editing(event: Any) -> None:
            self.discard_box.hidden = True
            self._focus_first_field()

        @when("click", "#discard-confirm-button")
        def _confirm_discard(event: Any) -> None:
            self._cancel_form()

        @when("keydown", document)
        def _keyboard(event: Any) -> None:
            if self.is_open and str(event.key) == "Escape":
                event.preventDefault()
                self._request_cancel()

    def open(
        self,
        title: str,
        fields: list[dict[str, Any]],
        on_submit: Callable[[dict[str, str]], Any],
        on_cancel: Callable[[], Any],
        description: str = "",
        submit_label: str = "Ejecutar",
    ) -> None:
        """Construye los campos y muestra el panel desde la parte inferior."""
        self.fields = fields
        self.on_submit = on_submit
        self.on_cancel = on_cancel
        self.is_open = True
        self.is_dirty = False

        self.title.textContent = title
        self.description.textContent = description
        self.description.hidden = not bool(description)
        self.submit_button.textContent = submit_label
        self.alert.hidden = True
        self.alert.textContent = ""
        self.discard_box.hidden = True
        self.fields_container.innerHTML = "".join(self._field_html(field) for field in fields)

        self.layer.hidden = False
        self.layer.setAttribute("aria-hidden", "false")
        self.layer.classList.add("is-open")
        self._focus_first_field()

    def close(self) -> None:
        """Cierra el panel y elimina el estado de la acción anterior."""
        self.layer.classList.remove("is-open")
        self.layer.hidden = True
        self.layer.setAttribute("aria-hidden", "true")
        self.fields_container.innerHTML = ""
        self.fields = []
        self.on_submit = None
        self.on_cancel = None
        self.is_open = False
        self.is_dirty = False

    def mostrar_errores(self, errores: dict[str, str]) -> None:
        """Muestra los errores tipados junto al campo que los ha producido."""
        first_invalid = None
        for nombre, mensaje in errores.items():
            control = document.querySelector(f"#field-{nombre}")
            error_node = document.querySelector(f"#{nombre}-error")
            if control is None or error_node is None:
                continue
            control.setAttribute("aria-invalid", "true")
            error_node.textContent = mensaje
            if first_invalid is None:
                first_invalid = control

        self.alert.textContent = "Revisa los campos señalados antes de continuar."
        self.alert.hidden = False
        if first_invalid is not None:
            first_invalid.focus()

    def _field_html(self, field: dict[str, Any]) -> str:
        """Devuelve el HTML de un campo usando únicamente su descripción."""
        name = escape(str(field["name"]), quote=True)
        label = escape(str(field.get("label", name)))
        example = escape(str(field.get("example", "")))
        value = escape(str(field.get("value", "")), quote=True)
        field_type = field.get("type", "text")
        required = bool(field.get("required", False))
        required_mark = ' <span aria-hidden="true">*</span>' if required else ""
        required_attr = " required" if required else ""
        described_by = f"{name}-help {name}-error"

        if field_type == "textarea":
            control = (
                f'<textarea id="field-{name}" name="{name}" rows="4"'
                f' aria-describedby="{described_by}"{required_attr}>{value}</textarea>'
            )
        elif field_type == "select":
            options = []
            for option in field.get("options", []):
                option_value = str(option.get("value", option.get("label", "")))
                option_label = str(option.get("label", option_value))
                selected = " selected" if option_value == str(field.get("value", "")) else ""
                options.append(
                    f'<option value="{escape(option_value, quote=True)}"{selected}>'
                    f'{escape(option_label)}</option>'
                )
            control = (
                f'<select id="field-{name}" name="{name}"'
                f' aria-describedby="{described_by}"{required_attr}>{"".join(options)}</select>'
            )
        else:
            html_type = "number" if field_type == "number" else "text"
            control = (
                f'<input id="field-{name}" name="{name}" type="{html_type}" value="{value}"'
                f' aria-describedby="{described_by}" autocomplete="off"{required_attr}>'
            )

        help_text = f"Ejemplo: {example}" if example else ""
        return (
            '<div class="action-field">'
            f'<label for="field-{name}">{label}{required_mark}</label>'
            f'{control}'
            f'<small id="{name}-help" class="action-field__help">{help_text}</small>'
            f'<small id="{name}-error" class="action-field__error" aria-live="polite"></small>'
            '</div>'
        )

    def _submit_form(self) -> None:
        """Valida los campos y entrega todas las respuestas a Python."""
        answers: dict[str, str] = {}
        first_invalid = None

        for field in self.fields:
            name = str(field["name"])
            control = document.querySelector(f"#field-{name}")
            error_node = document.querySelector(f"#{name}-error")
            value = str(control.value)
            if field.get("strip", True):
                value = value.strip()

            control.removeAttribute("aria-invalid")
            error_node.textContent = ""
            error = self._validate_field(field, value)
            if error:
                control.setAttribute("aria-invalid", "true")
                error_node.textContent = error
                if first_invalid is None:
                    first_invalid = control
            else:
                answers[name] = value

        if first_invalid is not None:
            self.alert.textContent = "Revisa los campos señalados antes de continuar."
            self.alert.hidden = False
            first_invalid.focus()
            return

        self.alert.hidden = True
        if self.on_submit is None:
            return

        result = self.on_submit(answers)
        if result is not False:
            self.close()

    def _validate_field(self, field: dict[str, Any], value: str) -> str:
        """Ejecuta la validación común y la validación propia de la acción."""
        if field.get("required", False) and not value:
            return "Este campo es obligatorio."

        validator = field.get("validator")
        if validator is None or (not value and not field.get("required", False)):
            return ""

        buffer = io.StringIO()
        try:
            with redirect_stdout(buffer), redirect_stderr(buffer):
                valid = validator(value)
        except Exception as error:
            return str(error)

        if valid:
            return ""

        message = buffer.getvalue().strip()
        return message or "El valor introducido no es válido."

    def _request_cancel(self) -> None:
        """Solicita confirmación solamente cuando existen cambios."""
        if not self.is_open:
            return
        if self.is_dirty:
            self.discard_box.hidden = False
            document.querySelector("#discard-continue").focus()
            return
        self._cancel_form()

    def _cancel_form(self) -> None:
        """Anula la acción pendiente y después limpia el panel."""
        callback = self.on_cancel
        self.close()
        if callback is not None:
            callback()

    def _focus_first_field(self) -> None:
        """Lleva el foco al primer dato para facilitar teclado y móvil."""
        if not self.fields:
            return
        first_name = self.fields[0]["name"]
        control = document.querySelector(f"#field-{first_name}")
        if control is not None:
            control.focus()
