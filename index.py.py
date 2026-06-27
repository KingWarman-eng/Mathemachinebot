import os
import json
import google.generativeai as genai
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
from datetime import datetime
import logging
from fastapi import FastAPI, Request
import asyncio

app = FastAPI()

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Get keys from environment variables
TELEGRAM_TOKEN = os.environ.get('TELEGRAM_TOKEN')
GEMINI_KEY = os.environ.get('GEMINI_KEY')
CHANNEL_ID = "@MatheMachineBot"  # Your channel
WEBHOOK_URL = os.environ.get('WEBHOOK_URL')  # Your Vercel URL

# Check if keys are set
if not TELEGRAM_TOKEN or not GEMINI_KEY:
    logger.error("❌ Missing API keys!")

# Setup Gemini AI
if GEMINI_KEY:
    genai.configure(api_key=GEMINI_KEY)
    model = genai.GenerativeModel('gemini-pro')

# ============ TELEGRAM BOT COMMANDS ============

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command"""
    user = update.effective_user
    welcome = f"""
🤖 **Welcome to MathMachine Bot!**

Hi {user.first_name}! I'm your math quiz bot.

**What I can do:**
📚 Send daily math quizzes to @MatheMachineBot
💡 Help you practice math
📊 Track your progress

**Commands:**
/quiz - Get a quiz NOW
/help - Show this message
/about - About MathMachine

📱 Visit: https://mathemachine.site
    """
    keyboard = [
        [InlineKeyboardButton("📝 Get Quiz Now", callback_data="quiz_now")],
        [InlineKeyboardButton("🔗 Visit Website", url="https://mathemachine.site")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        welcome,
        parse_mode='Markdown',
        reply_markup=reply_markup
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /help command"""
    help_text = """
📚 **MathMachine Bot Help**

**Commands:**
/start - Start the bot
/quiz - Get a math quiz
/help - Show this help
/about - About us

**Features:**
✅ Daily quizzes at 8:00 AM
✅ Various math topics
✅ Practice anywhere

**Need more?**
Visit: https://mathemachine.site
    """
    await update.message.reply_text(help_text, parse_mode='Markdown')

async def about_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /about command"""
    about_text = """
🧮 **About MathMachine**

MathMachine helps students practice math through daily quizzes.

**Topics:**
- Algebra
- Geometry
- Calculus
- Statistics

**Made with ❤️ for students**
    """
    await update.message.reply_text(about_text, parse_mode='Markdown')

async def quiz_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /quiz command - generates a quiz on demand"""
    await update.message.reply_text("🧮 Generating your quiz... Please wait!")
    
    try:
        # Generate quiz
        prompt = """
        Create 5 math quiz questions for high school students.
        Topics: algebra, geometry, and calculus.
        Include answers and explanations.
        Format:
        Q1: [question]
        A) [option]
        B) [option]
        C) [option]
        D) [option]
        Answer: [correct letter]
        Explanation: [explanation]
        """
        
        response = model.generate_content(prompt)
        quiz_text = response.text
        
        today = datetime.now().strftime("%B %d, %Y")
        message = f"📚 **Your Math Quiz - {today}**\n\n"
        message += quiz_text
        message += "\n\n🔗 More at [mathemachine.site](https://mathemachine.site)"
        
        keyboard = [
            [InlineKeyboardButton("🔄 Another Quiz", callback_data="quiz_now")],
            [InlineKeyboardButton("🔗 Visit Website", url="https://mathemachine.site")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            message,
            parse_mode='Markdown',
            reply_markup=reply_markup
        )
        
    except Exception as e:
        await update.message.reply_text(f"❌ Error generating quiz: {e}")

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle button clicks"""
    query = update.callback_query
    await query.answer()
    
    if query.data == "quiz_now":
        # Generate quiz
        await query.edit_message_text("🧮 Generating your quiz... Please wait!")
        
        try:
            prompt = """
            Create 5 math quiz questions for high school students.
            Topics: algebra, geometry, and calculus.
            Include answers and explanations.
            Format:
            Q1: [question]
            A) [option]
            B) [option]
            C) [option]
            D) [option]
            Answer: [correct letter]
            Explanation: [explanation]
            """
            
            response = model.generate_content(prompt)
            quiz_text = response.text
            
            today = datetime.now().strftime("%B %d, %Y")
            message = f"📚 **Your Math Quiz - {today}**\n\n"
            message += quiz_text
            message += "\n\n🔗 More at [mathemachine.site](https://mathemachine.site)"
            
            keyboard = [
                [InlineKeyboardButton("🔄 Another Quiz", callback_data="quiz_now")],
                [InlineKeyboardButton("🔗 Visit Website", url="https://mathemachine.site")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await query.edit_message_text(
                message,
                parse_mode='Markdown',
                reply_markup=reply_markup
            )
            
        except Exception as e:
            await query.edit_message_text(f"❌ Error: {e}")

async def post_daily_quiz():
    """Post daily quiz to the channel"""
    try:
        logger.info("Generating daily quiz...")
        
        prompt = """
        Create 5 math quiz questions for high school students.
        Topics: algebra, geometry, and calculus.
        Include answers and explanations.
        Format:
        Q1: [question]
        A) [option]
        B) [option]
        C) [option]
        D) [option]
        Answer: [correct letter]
        Explanation: [explanation]
        """
        
        response = model.generate_content(prompt)
        quiz_text = response.text
        
        today = datetime.now().strftime("%B %d, %Y")
        message = f"📚 **Daily Math Quiz - {today}**\n\n"
        message += quiz_text
        message += "\n\n🔗 More at [mathemachine.site](https://mathemachine.site)"
        
        # Create application for sending
        application = Application.builder().token(TELEGRAM_TOKEN).build()
        await application.bot.send_message(
            chat_id=CHANNEL_ID,
            text=message,
            parse_mode='Markdown'
        )
        
        logger.info("✅ Daily quiz posted!")
        return {"status": "success", "message": "Quiz posted!"}
        
    except Exception as e:
        logger.error(f"❌ Error posting quiz: {e}")
        return {"status": "error", "message": str(e)}

# ============ FASTAPI ENDPOINTS ============

@app.post("/webhook")
async def webhook(request: Request):
    """Handle incoming Telegram messages"""
    try:
        # Get the update from Telegram
        data = await request.json()
        update = Update.de_json(data, None)
        
        # Process the update
        application = Application.builder().token(TELEGRAM_TOKEN).build()
        
        # Add handlers
        application.add_handler(CommandHandler("start", start))
        application.add_handler(CommandHandler("help", help_command))
        application.add_handler(CommandHandler("about", about_command))
        application.add_handler(CommandHandler("quiz", quiz_command))
        application.add_handler(CallbackQueryHandler(button_callback))
        
        # Process the update
        await application.process_update(update)
        
        return {"status": "ok"}
        
    except Exception as e:
        logger.error(f"Webhook error: {e}")
        return {"status": "error", "message": str(e)}

@app.get("/")
async def root():
    """Health check"""
    return {
        "message": "MathMachine Telegram Bot is running!",
        "status": "ok",
        "bot": "@MatheMachineBot"
    }

@app.get("/api/quiz")
async def quiz_endpoint():
    """Trigger daily quiz (for cron job)"""
    result = await post_daily_quiz()
    return result

@app.get("/api/setwebhook")
async def set_webhook():
    """Set the webhook URL for Telegram"""
    webhook_url = WEBHOOK_URL
    if not webhook_url:
        return {"error": "WEBHOOK_URL environment variable not set"}
    
    try:
        application = Application.builder().token(TELEGRAM_TOKEN).build()
        await application.bot.set_webhook(f"{webhook_url}/webhook")
        return {"status": "success", "webhook": f"{webhook_url}/webhook"}
    except Exception as e:
        return {"error": str(e)}

# For local testing
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)