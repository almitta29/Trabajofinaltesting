import sys
import os
from datetime import date, timedelta

import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from pages.registro_page import RegistroPage
from pages.login_page import LoginPage
from pages.turnos_page import TurnosPage


def fecha_futura(dias=7):
    """Devuelve una fecha dentro de X días (puede ser negativo para fechas pasadas)."""
    return (date.today() + timedelta(days=dias)).strftime("%Y-%m-%d")


def login_previo(driver, usuario):
    reg = RegistroPage(driver)
    reg.open()
    reg.registrar(usuario["nombre"], usuario["email"], usuario["password"])
    login = LoginPage(driver)
    login.open()
    login.login(usuario["email"], usuario["password"])


def test_reserva_motivo_limite_100(driver, usuario):
    """Detecta el bug en el límite de caracteres (RF-03)."""
    login_previo(driver, usuario)
    turnos = TurnosPage(driver)
    turnos.crear_turno(fecha_futura(), "10:00", "A" * 100)
    assert "Turno reservado correctamente" in turnos.get_flash_message()


def test_no_permite_dos_turnos_mismo_horario(driver, usuario):
    """RF-03: no puede haber dos turnos en el mismo horario."""
    login_previo(driver, usuario)
    turnos = TurnosPage(driver)
    fecha = fecha_futura()

    turnos.crear_turno(fecha, "11:00", "Primer turno")
    assert "Turno reservado correctamente" in turnos.get_flash_message()

    turnos.crear_turno(fecha, "11:00", "Segundo turno")
    assert "Turno reservado correctamente" not in turnos.get_flash_message()
    assert turnos.contar_turnos_tabla() == 1


def test_acceso_admin_sin_login(driver):
    """Detecta la falta de seguridad en la ruta de administración (RF-06 / RF-07)."""
    driver.get("http://127.0.0.1:5000/admin")
    assert "/login" in driver.current_url


# ---------- Verificación de bugs conocidos (regresión) ----------

@pytest.mark.parametrize("dias, duracion, motivo", [
    (-1, "30", "Control"),    # BUG-04: fecha pasada
    (7, "-30", "Control"),    # BUG-05: duración negativa
    (7, "0", "Control"),      # BUG-06: duración cero
    (7, "30", ""),            # BUG-07: motivo vacío
], ids=["BUG-04_fecha_pasada", "BUG-05_duracion_negativa",
        "BUG-06_duracion_cero", "BUG-07_motivo_vacio"])
def test_turno_invalido_no_se_reserva(driver, usuario, dias, duracion, motivo):
    login_previo(driver, usuario)
    turnos = TurnosPage(driver)
    turnos.crear_turno(fecha_futura(dias), "10:00", motivo, duracion)
    assert "Turno reservado correctamente" not in turnos.get_flash_message_o_vacio()
    assert turnos.contar_turnos_tabla() == 0