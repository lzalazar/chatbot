"""Tests unitarios de las reglas de negocio."""

import pytest

from app.domain.exceptions import EmptyCartError, InvalidQuantityError, ItemNotFoundError
from app.infrastructure.memory import InMemoryStore
from app.services.order_service import OrderService

PHONE = "549112233"


@pytest.fixture
def service():
    store = InMemoryStore()
    return OrderService(menu=store, sessions=store, orders=store)


def test_agregar_acumula_cantidades(service):
    service.add_item(PHONE, 1, 2)
    service.add_item(PHONE, 1, 1)
    assert service.cart_items(PHONE)[0][1] == 3
    assert service.cart_total(PHONE) == 2400


def test_agregar_item_inexistente(service):
    with pytest.raises(ItemNotFoundError):
        service.add_item(PHONE, 99)


def test_cantidad_invalida(service):
    with pytest.raises(InvalidQuantityError):
        service.add_item(PHONE, 1, 0)


def test_confirmar_calcula_total_y_vacia_carrito(service):
    service.add_item(PHONE, 2)
    order = service.confirm(PHONE)
    assert order.total == 7500
    assert order.items == {2: 1}
    assert service.cart_items(PHONE) == []


def test_confirmar_carrito_vacio(service):
    with pytest.raises(EmptyCartError):
        service.confirm(PHONE)


def test_cancelar(service):
    service.add_item(PHONE, 3)
    service.cancel(PHONE)
    assert service.cart_items(PHONE) == []
