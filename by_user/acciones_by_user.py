"""Acciones sencillas usadas por el menu de demostracion."""


def oceanos() -> None:
    print("\n✅ Rios de España.")


def montañas() -> None:
    print("\n✅ Sistemas Montañosos.")


def alta_edad() -> None:
    print("\n✅ Alta Edad Media.")


def baja_edad() -> None:
    print("\n✅ Baja Edad Media.")


def _guerra_mundial(numero: int) -> None:
    # ■ UNA SOLA FUNCION CONSERVA EL MISMO MENSAJE PARA LAS DOS GUERRAS.
    print(f"\n✅ {numero}ª Guerra Mundial.")


def primera_guerra_mundial() -> None:
    _guerra_mundial(1)


def segunda_guerra_mundial() -> None:
    _guerra_mundial(2)
