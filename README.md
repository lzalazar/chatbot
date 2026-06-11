# Chatbot de pedidos por WhatsApp (MVP)

Bot que toma pedidos por WhatsApp. Stack:

- **FastAPI** — API con el webhook.
- **Groq (LLM, free tier)** — atiende en lenguaje natural usando tool calling. Opcional: sin API key, responde el bot de comandos.
- **Base de datos en memoria** — sesiones y pedidos viven en diccionarios de Python (se pierden al reiniciar; ideal para un MVP).
- **pytest** — tests de negocio, webhook y handler LLM (con cliente fake, sin red).
- **whatsapp-web.js** (Node) — puente con WhatsApp Web: escaneás un QR con tu teléfono y listo. Gratis y sin cuentas de Meta/Twilio, perfecto para probar.

## Arquitectura

```
WhatsApp (tu teléfono)
   │  QR / WhatsApp Web
   ▼
bridge/index.js  (whatsapp-web.js)
   │  POST /webhook  { phone, message }
   ▼
FastAPI (app/main.py)
   ▼
factory.py ──► FallbackHandler ──► LLMHandler (Groq + tools) ──► OrderService ──► repos (memoria)
                     └──(si falla)──► CommandHandler ──────────────┘
```

### SOLID y patrones aplicados

| Pieza | Patrón / principio |
|---|---|
| `domain/repository.py` | **Repository** + interfaces segregadas (ISP): `MenuRepository`, `SessionRepository`, `OrderRepository`. La implementación en memoria (`infrastructure/memory.py`) se reemplaza por SQLite/Postgres sin tocar la lógica (DIP). |
| `services/order_service.py` | **Service layer** (SRP): única fuente de verdad de precios, totales y reglas del pedido. |
| `handlers/base.py` | **Strategy**: `MessageHandler` es el puerto de entrada; `CommandHandler` y `LLMHandler` son intercambiables (OCP/LSP). |
| `handlers/fallback.py` | **Decorator**: si el LLM falla (sin red, sin créditos), responde el bot de comandos. |
| `llm/client.py` | **Adapter** + DIP: el handler depende del protocolo `LLMClient`; `GroqClient` es una implementación. Cambiar de proveedor = un archivo nuevo. |
| `factory.py` | **Factory / composition root**: arma el grafo según `GROQ_API_KEY`. |

## 1. Levantar la API

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Modo LLM (opcional): creá una key gratis en https://console.groq.com
export GROQ_API_KEY=gsk_...
# export GROQ_MODEL=llama-3.3-70b-versatile  # default

uvicorn app.main:app --reload
```

Sin `GROQ_API_KEY` el bot atiende por comandos (`menu`, `1 x2`, `confirmar`...).
Con la key, atiende en lenguaje natural ("mandame dos empanadas y una coca")
y si la API de Groq falla cae automáticamente al modo comandos.

Endpoints útiles:

- `POST /webhook` — entrada de mensajes: `{"phone": "549...", "message": "hola"}`
- `GET /menu` — menú actual
- `GET /orders` — pedidos confirmados
- Docs interactivas en http://localhost:8000/docs

## 2. Probar sin WhatsApp

Con la API corriendo:

```bash
curl -X POST localhost:8000/webhook -H 'Content-Type: application/json' \
  -d '{"phone": "test", "message": "hola"}'
```

O corré los tests:

```bash
pytest
```

## 3. Conectar con WhatsApp Web

Requiere Node 18+. En otra terminal (con la API corriendo):

```bash
cd bridge
npm install
npm start
```

Aparece un QR en la terminal: escanealo desde tu teléfono en
**WhatsApp → Dispositivos vinculados → Vincular un dispositivo**.
A partir de ahí, cualquier mensaje que le escriban a ese número lo responde el bot.
La sesión queda guardada en `bridge/.wwebjs_auth/`, así que el QR se escanea una sola vez.

> ⚠️ `whatsapp-web.js` usa WhatsApp Web de forma no oficial: es ideal para
> prototipos, pero para producción conviene migrar a la API oficial de
> WhatsApp Business (Cloud API). Como toda la lógica está detrás de
> `POST /webhook`, solo habría que cambiar el puente.

## Conversación de ejemplo

```
Vos:  hola
Bot:  ¡Hola! 👋 Soy el bot de pedidos. [menú + ayuda]
Vos:  1 x2
Bot:  Agregué Empanada de carne x2 👍 ...
Vos:  4
Bot:  Agregué Gaseosa 500ml x1 👍 ... Total: $3,100
Vos:  confirmar
Bot:  ✅ ¡Pedido #1 confirmado! Total: $3,100
```

Comandos: `menu`, `<nro>` o `<nro> x <cantidad>`, `ver`, `confirmar`, `cancelar`.

## Próximos pasos sugeridos

- Persistencia real (SQLite/Postgres) reemplazando `app/store.py`.
- Panel para el comercio (ver/actualizar estado de pedidos).
- Migrar el puente a WhatsApp Business Cloud API para producción.
