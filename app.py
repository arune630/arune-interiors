from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
import sqlite3
from pdf_generator import create_pdf

# 🔑 Replace with your NEW bot token (regenerate it!)
TOKEN = "8560842113:AAFxDpGDQdM0cJGyJpHqSM23qi6GNIS6ek0"

# 🔔 Replace with your Telegram chat ID
ADMIN_CHAT_ID = "aruneinteriors_bot"

# 🗄️ Database setup
conn = sqlite3.connect("leads.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS leads (
    chat_id TEXT,
    name TEXT,
    location TEXT,
    property TEXT,
    budget INTEGER,
    timeline TEXT,
    status TEXT
)
""")
conn.commit()

# 🧠 Store user conversation
user_data_store = {}

# 💰 Pricing logic
def calculate_estimate(property_type, budget):
    base_prices = {
        "2BHK": 400000,
        "3BHK": 600000,
        "Villa": 900000
    }

    base = base_prices.get(property_type, 300000)

    if budget > 800000:
        final = base * 1.2
    elif budget < 300000:
        final = base * 0.8
    else:
        final = base

    return int(final)

# ▶️ Start command
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = str(update.message.chat_id)
    user_data_store[chat_id] = {}
    await update.message.reply_text(
        "Hi 👋 Welcome to Arune Super Power Interiors\n\nWhat’s your name?"
    )

# 💬 Handle messages
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = str(update.message.chat_id)
    text = update.message.text

    user = user_data_store.get(chat_id, {})

    if "name" not in user:
        user["name"] = text
        user_data_store[chat_id] = user
        await update.message.reply_text("Which city is your project in?")
        return

    elif "location" not in user:
        user["location"] = text
        keyboard = [["2BHK", "3BHK"], ["Villa"]]
        await update.message.reply_text(
            "Select your property type:",
            reply_markup=ReplyKeyboardMarkup(keyboard, one_time_keyboard=True)
        )
        return

    elif "property" not in user:
        user["property"] = text
        await update.message.reply_text("What’s your budget? (example: 500000)")
        return

    elif "budget" not in user:
        try:
            user["budget"] = int(text)
        except:
            await update.message.reply_text("Please enter budget as number (example: 500000)")
            return

        keyboard = [["Immediately"], ["1-3 months"], ["Later"]]
        await update.message.reply_text(
            "When do you want to start?",
            reply_markup=ReplyKeyboardMarkup(keyboard, one_time_keyboard=True)
        )
        return

    elif "timeline" not in user:
        user["timeline"] = text

        # 🔥 Lead scoring
        if user["budget"] >= 500000 and user["timeline"] == "Immediately":
            status = "HOT"
        elif user["budget"] >= 300000:
            status = "WARM"
        else:
            status = "COLD"

        user["status"] = status

        # 💰 Estimate
        estimate = calculate_estimate(user["property"], user["budget"])

        # 💾 Save to DB
        cursor.execute("""
        INSERT INTO leads VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            chat_id,
            user["name"],
            user["location"],
            user["property"],
            user["budget"],
            user["timeline"],
            status
        ))
        conn.commit()

        # 🔔 Notify YOU (HOT leads)
        if status == "HOT":
            await context.bot.send_message(
                chat_id=ADMIN_CHAT_ID,
                text=(
                    f"🔥 HOT LEAD ALERT\n\n"
                    f"Name: {user['name']}\n"
                    f"City: {user['location']}\n"
                    f"Budget: ₹{user['budget']}"
                )
            )

        # 📄 Generate PDF
        pdf_file = create_pdf(
            user["name"],
            user["property"],
            user["budget"],
            estimate
        )

        # 💬 Send message
        await update.message.reply_text(
            f"Thanks {user['name']}!\n\n"
            f"💰 Estimated Cost: ₹{estimate}\n"
            f"📄 Sending your quotation..."
        )

        # 📎 Send PDF
        with open(pdf_file, "rb") as file:
            await update.message.reply_document(file)

        # 🔄 Reset user
        user_data_store.pop(chat_id)

# 🚀 Run bot
app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT, handle_message))

print("🚀 Bot is running...")
app.run_polling()