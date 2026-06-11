"""Tests end-to-end del flujo por comandos vía el webhook."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
PHONE = "5491122334455"


def send(message: str, phone: str = PHONE) -> str:
    response = client.post("/webhook", json={"phone": phone, "message": message})
    assert response.status_code == 200
    return response.json()["reply"]


def test_saludo_inicial_muestra_menu():
    reply = send("hola")
    assert "Menú" in reply
    assert "Empanada de carne" in reply


def test_flujo_completo_de_pedido():
    send("hola")
    reply = send("1 x2")
    assert "Empanada de carne x2" in reply

    reply = send("4")
    assert "Gaseosa 500ml x1" in reply
    assert "$3,100" in reply  # 800*2 + 1500

    reply = send("confirmar")
    assert "#1" in reply
    assert "confirmado" in reply

    orders = client.get("/orders").json()
    assert len(orders) == 1
    assert orders[0]["phone"] == PHONE
    assert orders[0]["total"] == 3100


def test_confirmar_sin_items():
    send("hola")
    reply = send("confirmar")
    assert "no agregaste nada" in reply.lower()
    assert client.get("/orders").json() == []


def test_cancelar_vacia_el_carrito():
    send("hola")
    send("2")
    send("cancelar")
    reply = send("ver")
    assert "vacío" in reply


def test_producto_inexistente():
    send("hola")
    reply = send("99")
    assert "No tengo el producto 99" in reply


def test_mensaje_no_entendido_muestra_ayuda():
    send("hola")
    reply = send("quiero algo rico")
    assert "Comandos disponibles" in reply


def test_sesiones_independientes_por_telefono():
    send("hola")
    send("1")
    send("hola", phone="5491199887766")
    reply = send("ver", phone="5491199887766")
    assert "vacío" in reply
