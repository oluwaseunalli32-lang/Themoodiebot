import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

# Enable logging to see how the bot is performing in the Render logs
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO
)
logger = logging.getLogger(__name__)

# Mock database of movies mapped to moods
MOVIE_SUGGESTIONS = {
    "laugh": [
        "🎬 *Superbad* - High schoolers try to buy alcohol for a party. Pure chaos and laughs.",
        "🎬 *The Grand Budapest Hotel* - Whimsical, fast-paced, and brilliantly funny.",
        "🎬 *Knives Out* - A witty, humorous whodunit murder mystery."
    ],
    "cry": [
        "🎬 *Interstellar* - A space epic deeply rooted in the bond between a father and daughter.",
        "🎬 *About Time* - A beautiful romantic drama about time travel, family, and appreciating life.",
        "🎬 *La La Land* - A stunning musical exploring love, dreams, and sacrifices."
    ],
    "spook": [
        "🎬 *Get Out* - A masterful psychological thriller that will keep you on the edge of your seat.",
        "🎬 *Hereditary* - A deeply unsettling and terrifying modern horror masterpiece.",
        "🎬 *A Quiet Place* - A tense world where making a single sound means danger."
    ],
    "think": [
        "🎬 *Inception* - A mind-bending thriller about stealing secrets from deep within dreams.",
        "🎬 *Arrival* - A profound sci-fi film centered around language, time, and alien contact.",
        "🎬 *Parasite* - A brilliant, tense social satire wrapped in a thriller."
    ]
}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Sends a message with 4 inline buttons when the command /start is issued."""
    keyboard = [
        [
            InlineKeyboardButton("😂 Need a Laugh", callback_data='laugh'),
            InlineKeyboardButton("😢 Need a Cry", callback_data='cry'),
        ],
        [
            InlineKeyboardButton("😱 Spook Me", callback_data='spook'),
            InlineKeyboardButton("🧠 Make Me Think", callback_data='think'),
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    welcome_text = (
        "Hey there! 👋 Welcome to **MoodieBot**.\n\n"
        "Don't waste time scrolling endlessly. Tell me how you're feeling right now, "
        "and I'll handpick the perfect movie for your current vibe!"
    )
    
    # Check if the trigger is a command or a text update
    if update.message:
        await update.message.reply_text(welcome_text, reply_markup=reply_markup, parse_mode="Markdown")
    elif update.callback_query:
        await update.callback_query.message.reply_text(welcome_text, reply_markup=reply_markup, parse_mode="Markdown")

async def button_click(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Parses the callback data and gives the corresponding movie suggestion."""
    query = update.callback_query
    await query.answer() # Acknowledge the button click
    
    mood = query.data
    import random
    suggestion = random.choice(MOVIE_SUGGESTIONS.get(mood, ["No suggestions found!"]))
    
    # Create an inline button to go back and select another mood
    keyboard = [[InlineKeyboardButton("🔄 Pick Another Mood", callback_data='restart')]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(
        text=f"🍿 *Here is your perfect match:* \n\n{suggestion}",
        reply_markup=reply_markup,
        parse_mode="Markdown"
    )

async def handle_restart(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Edits the existing message back to the main menu when 'Pick Another Mood' is pressed."""
    query = update.callback_query
    await query.answer()
    
    keyboard = [
        [InlineKeyboardButton("😂 Need a Laugh", callback_data='laugh'), InlineKeyboardButton("😢 Need a Cry", callback_data='cry')],
        [InlineKeyboardButton("😱 Spook Me", callback_data='spook'), InlineKeyboardButton("🧠 Make Me Think", callback_data='think')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(
        "How are we feeling right now? Pick a vibe: 👇",
        reply_markup=reply_markup
    )

def main() -> None:
    """Start the bot using polling."""
    # Retrieve the token securely from the environment variables
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not token:
        logger.error("No TELEGRAM_BOT_TOKEN found in environment variables!")
        return

    application = Application.builder().token(token).build()

    # Register handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(handle_restart, pattern='^restart$'))
    application.add_handler(CallbackQueryHandler(button_click))

    # Start the Bot using long-polling
    logger.info("MoodieBot is launching via polling...")
    application.run_polling()

if __name__ == '__main__':
    main()
  
