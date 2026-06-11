"""Errores de negocio del dominio."""


class DomainError(Exception):
    """Base de los errores de negocio."""


class ItemNotFoundError(DomainError):
    def __init__(self, item_id: int):
        self.item_id = item_id
        super().__init__(f"No existe el producto {item_id} en el menú")


class InvalidQuantityError(DomainError):
    def __init__(self, quantity: int):
        self.quantity = quantity
        super().__init__("La cantidad tiene que ser al menos 1")


class EmptyCartError(DomainError):
    def __init__(self):
        super().__init__("El carrito está vacío")
