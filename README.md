# Reign WhatsApp Bot

A Python webhook starter for the official Meta WhatsApp Cloud API.

## Current features

- Meta webhook verification (GET /webhook)
- Incoming WhatsApp message handling (POST /webhook)
- Basic text commands: hello, menu, help, about
- Outbound replies through the official WhatsApp Cloud API
- Optional webhook signature validation using the Meta App Secret
- Gunicorn start command for deployment

## Important: personal WhatsApp numbers

This project uses the official WhatsApp Business Platform Cloud API. A regular WhatsApp Messenger number cannot simply be connected while remaining registered as a normal personal Messenger account.

Before connecting your existing number:
1. Back up your WhatsApp chats.
2. Consider moving the number from WhatsApp Messenger to the WhatsApp Business app, keeping the same number.
3. Check the number's eligibility for WhatsApp Business Platform onboarding. Coexistence, where supported, can allow the Business app and Cloud API to work together.
4. Do not delete or deregister the account until you understand the migration consequences and have confirmed the onboarding path.

## Run locally

1. Install Python 3.11 or newer.
2. Create and activate a virtual environment.
3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Copy `.env.example` to `.env` and fill in the values from Meta for Developers.
5. Start the app:

   ```bash
   python app.py
   ```

The health endpoint is `/`. The Meta webhook endpoint is `/webhook`.

## Meta configuration

Create a Meta app with the WhatsApp product/use case, configure a WhatsApp Business Account and phone number, and obtain:
- A WhatsApp access token
- The phone number ID (not the visible phone number)
- Your Meta app secret
- A webhook verification token you choose yourself

Set the webhook callback URL to:

`https://YOUR_PUBLIC_HOST/webhook`

Use the same `VERIFY_TOKEN` value in your hosting environment and Meta's webhook configuration. Subscribe to the `messages` webhook field.

## Deployment

Deploy this repository to a Python web host that supports GitHub deployments and HTTPS. Configure all environment variables in the host dashboard; do not put secrets in source code or GitHub.

Set:
- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app --bind 0.0.0.0:$PORT`

After deployment, use the public HTTPS URL plus `/webhook` in Meta's webhook settings.

## Security notes

- Keep access tokens and app secrets out of GitHub.
- Use a long, private webhook verification token.
- Set `META_APP_SECRET` in production so webhook signatures are checked.
- Use only the official Meta API. Do not automate WhatsApp Web with unofficial libraries.
- Respect WhatsApp's messaging policies, templates, opt-in requirements, and customer service window.
