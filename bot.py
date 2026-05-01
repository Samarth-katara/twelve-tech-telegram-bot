import os
import requests
import threading
import asyncio
from flask import Flask
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes

# Initialize dummy web server for Render
app = Flask(__name__)

@app.route('/')
def home():
    return "Bot is running!"

def run_server():
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)

# Load environment variables from .env file
load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
GROUP_ID = os.getenv("GROUP_ID")
APP_SCRIPT_URL = os.getenv("APP_SCRIPT_URL")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Only process messages from the target group
    if str(update.message.chat_id) != GROUP_ID:
        return

    text = update.message.text
    if not text:
        return

    # Check if the message starts with #update (case-insensitive)
    if not text.strip().lower().startswith("#update"):
        return

    print("Received an update message!")
    
    # Parse the data
    data = {}
    lines = text.split('\n')
    
    for line in lines:
        if ':' in line:
            key, value = line.split(':', 1)
            # Clean up whitespace
            data[key.strip()] = value.strip()

    # Ensure we parsed some data before sending
    if data:
        try:
            # Send the parsed data to Google Apps Script Webhook
            response = requests.post(APP_SCRIPT_URL, json=data)
            
            if response.status_code in [200, 302]: # Google Scripts often redirect (302)
                await update.message.reply_text("✅ Update successfully saved to Google Sheets!", quote=True)
            else:
                await update.message.reply_text(f"❌ Failed to save. Status code: {response.status_code}", quote=True)
        except Exception as e:
            await update.message.reply_text(f"❌ Error sending data to Sheets: {str(e)}", quote=True)
    else:
        await update.message.reply_text("⚠️ Found #update tag, but couldn't parse the data. Please ensure it follows the format Key: Value.", quote=True)

def main():
    if not BOT_TOKEN or not GROUP_ID or not APP_SCRIPT_URL:
        print("Error: Missing BOT_TOKEN, GROUP_ID, or APP_SCRIPT_URL in .env file.")
        return

    # Build the application
    application = Application.builder().token(BOT_TOKEN).build()

    # Add handler for text messages (ignoring commands)
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Start the web server in a background thread
    server_thread = threading.Thread(target=run_server)
    server_thread.daemon = True
    server_thread.start()

    print("Bot is running and listening for #update messages...")
    # Fix for Render (Python 3.10+ event loop requirement)
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    # Start the bot
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
