import os
import asyncio
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

TOKEN = os.environ.get("TELEGRAM_TOKEN")
if not TOKEN:
    raise ValueError("TELEGRAM_TOKEN environment variable not set")

active_timers = {}

def format_time(seconds):
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    seconds = seconds % 60
    if hours > 0:
        return f"{hours}h {minutes}m {seconds}s"
    elif minutes > 0:
        return f"{minutes}m {seconds}s"
    else:
        return f"{seconds}s"

async def send_countdown_update(chat_id, message_id, remaining, event_name, bot):
    time_str = format_time(remaining)
    text = f"⏳ **Countdown: {event_name}**\n\n"
    text += f"⏱️ **Time Remaining:** `{time_str}`\n"
    text += f"📅 **Updated:** {datetime.now().strftime('%H:%M:%S')}"
    try:
        await bot.edit_message_text(
            chat_id=chat_id,
            message_id=message_id,
            text=text,
            parse_mode='Markdown'
        )
    except Exception:
        pass

async def countdown_task(chat_id, duration, event_name, bot):
    total_seconds = duration
    message = await bot.send_message(
        chat_id=chat_id,
        text=f"⏳ Starting countdown for: **{event_name}**\n⏱️ Duration: {format_time(duration)}",
        parse_mode='Markdown'
    )
    timer_key = f"{chat_id}_{event_name}"
    active_timers[timer_key] = {
        'message_id': message.message_id,
        'remaining': total_seconds,
        'running': True
    }
    for remaining in range(total_seconds, 0, -1):
        if not active_timers.get(timer_key, {}).get('running', True):
            await bot.edit_message_text(
                chat_id=chat_id,
                message_id=message.message_id,
                text=f"❌ Countdown cancelled for: **{event_name}**",
                parse_mode='Markdown'
            )
            return
        if remaining % 60 == 0 or remaining <= 10:
            await send_countdown_update(chat_id, message.message_id, remaining, event_name, bot)
        await asyncio.sleep(1)
    if active_timers.get(timer_key, {}).get('running', False):
        await bot.edit_message_text(
            chat_id=chat_id,
            message_id=message.message_id,
            text=f"🔔 **TIME'S UP!**\n\n⏰ {event_name} has finished!\n\n🎉 Congratulations!",
            parse_mode='Markdown'
        )
        await bot.send_message(
            chat_id=chat_id,
            text=f"🔔 **ALARM!** {event_name} is complete!",
            parse_mode='Markdown'
        )
        active_timers.pop(timer_key, None)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    welcome_text = """
🎯 **Welcome to Countdown Timer Bot!**

**Commands:**
/set `<seconds>` `<event name>` - Start a countdown
/cancel - Cancel current countdown
/list - List active timers
/help - Show this message

**Examples:**
/set 60 Quick break
/set 300 Meeting with team
/set 3600 Lunch break
    """
    keyboard = [
        [InlineKeyboardButton("⏱️ Set Timer", switch_inline_query_current_chat="/set ")],
        [InlineKeyboardButton("📋 Help", callback_data="help")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(welcome_text, parse_mode='Markdown', reply_markup=reply_markup)

async def set_countdown(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        if not context.args or len(context.args) < 2:
            await update.message.reply_text(
                "❌ Please use: `/set <seconds> <event name>`\n\nExample: `/set 300 Team meeting`",
                parse_mode='Markdown'
            )
            return
        seconds = int(context.args[0])
        event_name = " ".join(context.args[1:])
        if seconds < 1:
            await update.message.reply_text("❌ Please enter a positive number of seconds")
            return
        if seconds > 86400:
            await update.message.reply_text("❌ Maximum countdown is 24 hours (86400 seconds)")
            return
        chat_id = update.effective_chat.id
        bot = context.bot
        await update.message.reply_text(
            f"✅ Countdown started!\n\n⏱️ **Event:** {event_name}\n⏰ **Duration:** {format_time(seconds)}\n📅 **Started:** {datetime.now().strftime('%H:%M:%S')}",
            parse_mode='Markdown'
        )
        asyncio.create_task(countdown_task(chat_id, seconds, event_name, bot))
    except ValueError:
        await update.message.reply_text(
            "❌ Please enter a valid number for seconds.\nExample: `/set 300 Team meeting`",
            parse_mode='Markdown'
        )
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {str(e)}")

async def cancel_countdown(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    cancelled = False
    for key in list(active_timers.keys()):
        if key.startswith(str(chat_id)):
            active_timers[key]['running'] = False
            cancelled = True
    if cancelled:
        await update.message.reply_text("✅ All timers cancelled successfully!")
    else:
        await update.message.reply_text("ℹ️ No active timers to cancel")

async def list_timers(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    timers = []
    for key, timer in active_timers.items():
        if key.startswith(str(chat_id)):
            event_name = key.split('_', 1)[1] if '_' in key else 'Unknown'
            remaining = timer.get('remaining', 0)
            timers.append(f"• {event_name}: {format_time(remaining)}")
    if timers:
        text = "⏱️ **Active Timers:**\n\n" + "\n".join(timers)
    else:
        text = "ℹ️ No active timers running"
    await update.message.reply_text(text, parse_mode='Markdown')

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = """
📖 **Countdown Timer Bot Help**

**Commands:**
• /set <seconds> <event> - Start a countdown
• /cancel - Cancel all timers
• /list - List active timers
• /help - Show this help

**Examples:**
/set 600 Coffee break - 10 minutes
/set 1800 Meeting - 30 minutes
/set 7200 Work session - 2 hours
    """
    await update.message.reply_text(help_text, parse_mode='Markdown')

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data == "help":
        help_text = """
📖 **Help Menu**

• Use /set to start a countdown
• Use /cancel to stop timers
• Use /list to see active timers

**Example:** /set 300 Meeting
        """
        await query.edit_message_text(help_text, parse_mode='Markdown')

def main():
    print("🚀 Starting Countdown Timer Bot...")
    application = Application.builder().token(TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("set", set_countdown))
    application.add_handler(CommandHandler("cancel", cancel_countdown))
    application.add_handler(CommandHandler("list", list_timers))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CallbackQueryHandler(button_callback))
    print("✅ Bot is running...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
