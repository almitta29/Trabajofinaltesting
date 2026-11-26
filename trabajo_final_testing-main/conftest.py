import os
import uuid
from datetime import datetime

import pytest
from selenium import webdriver


@pytest.fixture
def driver():
    """Abre el navegador para cada test y lo cierra al terminar."""
    options = webdriver.ChromeOptions()
    if os.getenv("HEADLESS") == "1":
        options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--window-size=1280,800")
    drv = webdriver.Chrome(options=options)
    yield drv
    drv.quit()


@pytest.fixture
def usuario():
    """Datos de un usuario nuevo y único para cada test (no deja basura entre corridas)."""
    return {
        "nombre": "Tester QA",
        "email": f"qa_{uuid.uuid4().hex[:8]}@mail.com",
        "password": "Clave123",
    }


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Si un test falla, saca una captura y la agrega al reporte HTML."""
    outcome = yield
    report = outcome.get_result()

    if report.when == "call" and report.failed:
        drv = item.funcargs.get("driver")
        if drv:
            os.makedirs("reports/screenshots", exist_ok=True)
            hora = datetime.now().strftime("%Y%m%d_%H%M%S")
            ruta = f"reports/screenshots/{item.name}_{hora}.png"
            drv.save_screenshot(ruta)

            pytest_html = item.config.pluginmanager.getplugin("html")
            if pytest_html:
                extras = getattr(report, "extras", [])
                extras.append(pytest_html.extras.png(drv.get_screenshot_as_base64()))
                report.extras = extras