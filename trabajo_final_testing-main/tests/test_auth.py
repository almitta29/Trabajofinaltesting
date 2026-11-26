import sys
import os
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from pages.registro_page import RegistroPage
from pages.login_page import LoginPage


@pytest.mark.parametrize("nombre, email, password", [
    ("", "test@mail.com", "123456"),
    ("Juan", "", "123456"),
    ("Juan", "test@mail.com", ""),
])
def test_registro_campos_vacios(driver, nombre, email, password):
    reg = RegistroPage(driver)
    reg.open()
    reg.registrar(nombre, email, password)
    assert reg.es_campo_invalido_html5() or "Completá todos los campos" in reg.get_flash_message()


def test_login_correcto(driver, usuario):
    reg = RegistroPage(driver)
    reg.open()
    reg.registrar(usuario["nombre"], usuario["email"], usuario["password"])

    login = LoginPage(driver)
    login.login(usuario["email"], usuario["password"])
    assert "/turnos" in driver.current_url


# ---------- Verificación de bugs conocidos (regresión) ----------

@pytest.mark.parametrize("email", ["sinarroba.com", "usuario@", "@mail.com"],
                        ids=["sin_arroba", "sin_dominio", "sin_usuario"])
def test_bug02_email_invalido_no_registra(driver, usuario, email):
    """BUG-02: el registro no debe aceptar emails con formato inválido."""
    reg = RegistroPage(driver)
    reg.open()
    reg.registrar(usuario["nombre"], email, usuario["password"])
    assert "/registro" in driver.current_url


@pytest.mark.parametrize("password", ["1", "12", "abc"],
                        ids=["1_char", "2_chars", "3_chars"])
def test_bug03_password_corta_no_registra(driver, usuario, password):
    """BUG-03: el registro debe exigir una contraseña con un mínimo de caracteres."""
    reg = RegistroPage(driver)
    reg.open()
    reg.registrar(usuario["nombre"], usuario["email"], password)
    assert "/registro" in driver.current_url