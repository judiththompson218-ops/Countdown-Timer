# ⏱️ Countdown Timer Telegram Bot

A simple Telegram bot for setting countdown timers with notifications.

## Commands

- `/set <seconds> <event>` - Start a countdown
- `/cancel` - Cancel all timers
- `/list` - List active timers
- `/help` - Show help message

## Deployment on Railway

1. Fork this repository to GitHub
2. Go to [Railway.app](https://railway.app)
3. Click "New Project" → "Deploy from GitHub repo"
4. Select your repository
5. Add environment variable: `TELEGRAM_TOKEN` = Your bot token

## Get Your Bot Token

1. Open Telegram and search for [@BotFather](https://t.me/BotFather)
2. Send `/newbot`
3. Choose a name and username (must end with 'bot')
4. Copy the token provided
