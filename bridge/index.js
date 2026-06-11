// Puente entre WhatsApp Web y la API de FastAPI.
// Escaneá el QR con tu teléfono (WhatsApp > Dispositivos vinculados)
// y los mensajes entrantes se reenvían al webhook del bot.

const { Client, LocalAuth } = require('whatsapp-web.js');
const qrcode = require('qrcode-terminal');

const BOT_API_URL = process.env.BOT_API_URL || 'http://localhost:8000/webhook';

const client = new Client({
  authStrategy: new LocalAuth(),
  puppeteer: { args: ['--no-sandbox', '--disable-setuid-sandbox'] },
});

client.on('qr', (qr) => {
  console.log('Escaneá este QR con WhatsApp (Dispositivos vinculados):\n');
  qrcode.generate(qr, { small: true });
});

client.on('ready', () => {
  console.log(`✅ Conectado a WhatsApp. Reenviando mensajes a ${BOT_API_URL}`);
});

client.on('message', async (msg) => {
  // Ignorar grupos y estados; el MVP solo atiende chats directos.
  if (!msg.from.endsWith('@c.us')) return;

  try {
    const res = await fetch(BOT_API_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ phone: msg.from, message: msg.body }),
    });
    if (!res.ok) {
      console.error(`El bot respondió ${res.status}: ${await res.text()}`);
      return;
    }
    const { reply } = await res.json();
    if (reply) await msg.reply(reply);
  } catch (err) {
    console.error('Error reenviando el mensaje al bot:', err.message);
  }
});

client.initialize();
