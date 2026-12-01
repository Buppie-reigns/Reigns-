# Reign WhatsApp Bot

A personal WhatsApp automation bot built with Node.js and Baileys, designed to run on Railway.

## Features

- Connects to your existing WhatsApp account by scanning a QR code from Linked Devices.
- Replies to private text messages with a simple command menu.
- Commands: `menu`, `about`, `ping`, and `time`.
- Reconnects after temporary connection drops.
- Saves the WhatsApp login session in a configurable directory.

## Deploy on Railway

1. Sign in to Railway and create a new project from this GitHub repository.
2. Add a persistent Volume to the service and mount it at `/data`.
3. Add the environment variable `AUTH_DIR=/data/auth_info`.
4. Deploy using the default Node.js build. The start command is `npm start`.
5. Open the deployment logs. Find the QR code printed by the bot.
6. On your phone, open WhatsApp > Linked devices > Link a device, then scan the QR code.
7. Keep the Railway volume attached. It stores the linked-device session so the bot does not need a new QR scan after every restart.

Use only one running replica for this bot because the same WhatsApp session should not be opened by multiple instances simultaneously.

## Local development

Requires Node.js 20 or newer.

```bash
npm install
npm start
```

The QR code will appear in the terminal. Scan it using WhatsApp > Linked devices > Link a device.

## Important notes

- This project uses Baileys, an unofficial WhatsApp Web integration. It is not provided, supported, or endorsed by Meta/WhatsApp.
- Unofficial integrations may break when WhatsApp changes its systems and may carry account restriction or suspension risk. Use it responsibly and at your own risk.
- Do not use this bot for bulk unsolicited messages, spam, harassment, or other policy-violating activity.
- Keep the Railway volume private. It contains login credentials that can give access to your WhatsApp account.
- Never upload the `auth_info` directory or session files to GitHub or share them with anyone.
- This starter intentionally ignores group chats and status updates.
