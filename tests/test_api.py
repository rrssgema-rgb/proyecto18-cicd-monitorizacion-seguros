
import logging

from fastapi.testclient import TestClient

from app import main
from app.main import app
from app.provider import Clasificacion, ErrorProveedor

client = TestClient(app)


class DobleCorrecto:
    """Simula una respuesta correcta del proveedor."""

    modelo = "doble-de-test"

    async def clasificar(self, texto):
        return Clasificacion(
            categoria="siniestro",
            prioridad="alta",
            respuesta="Incidencia ficticia recibida correctamente.",
        )


class DobleCaido:
    """Simula un fallo del proveedor de IA."""

    modelo = "doble-de-test"

    async def clasificar(self, texto):
        raise ErrorProveedor("proveedor_timeout", 504)


def test_health_devuelve_estado_correcto():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["estado"] == "ok"
    assert response.json()["version"] == "desarrollo-local"


def test_respuesta_valida(monkeypatch):
    monkeypatch.setattr(main, "proveedor", DobleCorrecto())

    response = client.post(
        "/clasificar",
        json={"texto": "He tenido un accidente con mi vehículo"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["resultado"]["categoria"] == "siniestro"
    assert data["resultado"]["prioridad"] == "alta"
    assert data["modelo"] == "doble-de-test"

    assert data["request_id"] == response.headers["X-Request-ID"]


def test_entrada_invalida(monkeypatch):
    doble = DobleCorrecto()
    monkeypatch.setattr(main, "proveedor", doble)

    response = client.post(
        "/clasificar",
        json={"texto": ""},
    )

    assert response.status_code == 422


def test_fallo_del_proveedor_no_inventa_respuesta(monkeypatch):
    monkeypatch.setattr(main, "proveedor", DobleCaido())

    response = client.post(
        "/clasificar",
        json={"texto": "Incidencia ficticia de seguros"},
    )

    assert response.status_code == 504
    assert response.json()["error"] == "proveedor_timeout"
    assert "resultado" not in response.json()


def test_log_no_contiene_texto_del_usuario(caplog):
    texto_privado = "TEXTO_FICTICIO_QUE_NO_DEBE_APARECER"

    with caplog.at_level(logging.INFO, logger="api-seguros"):
        response = client.post(
            "/clasificar",
            json={"texto": texto_privado},
        )

    assert response.status_code == 200
    assert texto_privado not in caplog.text
    assert "request_id=" in caplog.text
    assert "version=desarrollo-local" in caplog.text


#def test_fallo_deliberado_ci():
#    assert False, 'Fallo deliberado para comprobar el pipeline CI' 
