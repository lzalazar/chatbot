"""Formateo de respuestas para WhatsApp (compartido entre handlers)."""

from app.domain.models import MenuItem

AYUDA = (
    "Comandos disponibles:\n"
    "• *menu* — ver el menú\n"
    "• *<nro>* o *<nro> x <cantidad>* — agregar un producto (ej: 2 x3)\n"
    "• *ver* — ver tu pedido actual\n"
    "• *confirmar* — confirmar el pedido\n"
    "• *cancelar* — vaciar el pedido"
)


def render_menu(items: list[MenuItem]) -> str:
    lines = ["📋 *Menú*"]
    for item in items:
        lines.append(f"{item.id}. {item.name} — ${item.price:,.0f}")
    lines.append("\nPara pedir, escribí el número del producto (ej: *1* o *1 x2*).")
    return "\n".join(lines)


def render_cart(cart_items: list[tuple[MenuItem, int]], total: float) -> str:
    if not cart_items:
        return "Tu pedido está vacío. Escribí *menu* para ver las opciones."
    lines = ["🛒 *Tu pedido:*"]
    for item, qty in cart_items:
        lines.append(f"• {item.name} x{qty} — ${item.price * qty:,.0f}")
    lines.append(f"\n*Total: ${total:,.0f}*")
    lines.append("Escribí *confirmar* para cerrar el pedido o seguí agregando productos.")
    return "\n".join(lines)
