import makeWASocket, {
  DisconnectReason,
  useMultiFileAuthState
} from "@whiskeysockets/baileys";
import pino from "pino";
import qrcode from "qrcode-terminal";
import fs from "node:fs";
import path from "node:path";

const AUTH_DIR = process.env.AUTH_DIR || "./auth_info";
const logger = pino({ level: process.env.LOG_LEVEL || "info" });

fs.mkdirSync(path.dirname(AUTH_DIR), { recursive: true });

function getText(message) {
  const m = message?.message;
  if (!m) return "";

  return (
    m.conversation ||
    m.extendedTextMessage?.text ||
    m.imageMessage?.caption ||
    m.videoMessage?.caption ||
    m.documentMessage?.caption ||
    ""
  ).trim();
}

function buildReply(text, pushName = "there") {
  const command = text.toLowerCase();

  if (/^(hi|hello|hey|habari|niaje|good morning|good evening)$/i.test(command)) {
    return `👋 Hey ${pushName}! Welcome to *Reign WhatsApp Bot*.\n\nSend *menu* to see what I can do.`;
  }

  if (["menu", "help", "start"].includes(command)) {
    return [
      "🤖 *REIGN WHATSAPP BOT*",
      "",
      "1️⃣ *menu* — show this menu",
      "2️⃣ *about* — learn about the bot",
      "3️⃣ *time* — show the server time",
      "4️⃣ *ping* — check if I'm online",
      "",
      "_More features coming soon._"
    ].join("\n");
  }

  if (command === "about") {
    return "🚀 *Reign WhatsApp Bot*\nBuilt by Reign Technologies. Your personal WhatsApp automation assistant.";
  }

  if (command === "ping") {
    return "🏓 Pong! Reign WhatsApp Bot is online.";
  }

  if (command === "time") {
    return `🕒 Server time: ${new Date().toLocaleString("en-KE", { timeZone: "Africa/Nairobi" })}`;
  }

  return "Thanks for your message! 😊\nSend *menu* to see the commands I understand.";
}

async function startBot() {
  const { state, saveCreds } = await useMultiFileAuthState(AUTH_DIR);

  const sock = makeWASocket({
    auth: state,
    logger,
    browser: ["Reign WhatsApp Bot", "Chrome", "1.0.0"],
    markOnlineOnConnect: false,
    syncFullHistory: false
  });

  sock.ev.on("creds.update", saveCreds);

  sock.ev.on("connection.update", (update) => {
    const { connection, lastDisconnect, qr } = update;

    if (qr) {
      console.log("\nScan this QR code using WhatsApp > Linked devices > Link a device:\n");
      qrcode.generate(qr, { small: true });
    }

    if (connection === "open") {
      console.log("✅ Reign WhatsApp Bot connected successfully.");
    }

    if (connection === "close") {
      const statusCode = lastDisconnect?.error?.output?.statusCode;
      const shouldReconnect = statusCode !== DisconnectReason.loggedOut;

      console.log("WhatsApp connection closed. Reconnect:", shouldReconnect);

      if (shouldReconnect) {
        setTimeout(() => startBot().catch((error) => logger.error(error)), 3000);
      } else {
        console.error("This WhatsApp session was logged out. Remove the saved auth session and pair again.");
      }
    }
  });

  sock.ev.on("messages.upsert", async ({ messages, type }) => {
    if (type !== "notify") return;

    for (const message of messages) {
      if (!message.message || message.key.fromMe) continue;

      const chatId = message.key.remoteJid;
      if (!chatId || chatId === "status@broadcast" || chatId.endsWith("@g.us")) continue;

      const incomingText = getText(message);
      if (!incomingText) continue;

      const senderName = message.pushName || "there";
      const reply = buildReply(incomingText, senderName);

      try {
        await sock.sendMessage(chatId, { text: reply }, { quoted: message });
        console.log(`Replied to message from ${senderName}`);
      } catch (error) {
        logger.error({ error }, "Could not send reply");
      }
    }
  });
}

startBot().catch((error) => {
  logger.error(error, "Bot failed to start");
  process.exit(1);
});
