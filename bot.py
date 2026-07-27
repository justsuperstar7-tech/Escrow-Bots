import os
import logging
import json
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes, MessageHandler, filters

# ============================================
# CONFIG
# ============================================

BOT_TOKEN = "8791863136:AAEwlHu4x3QptltdGRmlAG7W0SJoLmhCivY"
ADMIN_IDS = [8603893462]
GROUP_USERNAME = "@CertifiedDeal"
POWERED_BY = "@cyber_amit"
BOT_NAME = "CYBER ESCROW BOT"

# ============================================
# DATABASE
# ============================================

DATA_FILE = "escrow_data.json"

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    return {
        "users": {},
        "global_stats": {
            "total_deals": 0,
            "total_volume": {"TON": 0, "USDT": 0, "INR": 0}
        },
        "pending_deals": [],
        "completed_deals": []
    }

def save_data(data):
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=4)

data = load_data()

# ============================================
# LOGGING
# ============================================

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# ============================================
# HELPERS
# ============================================

def get_user_stats(user_id):
    user_id = str(user_id)
    if user_id not in data["users"]:
        data["users"][user_id] = {
            "rank": len(data["users"]) + 1,
            "active_deals": 0,
            "total_escrows": 0,
            "volume": {"TON": 0, "USDT": 0, "TR4": 0}
        }
        save_data(data)
    return data["users"][user_id]

def is_admin(user_id):
    return user_id in ADMIN_IDS

def escape_html(text):
    """HTML special characters ko escape karo"""
    return str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

# ============================================
# START COMMAND
# ============================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user.first_name
    user_id = update.effective_user.id
    
    keyboard = [
        [InlineKeyboardButton("📊 My Stats", callback_data="mystats")],
        [InlineKeyboardButton("📋 My Deals Info", callback_data="mydeals")],
        [InlineKeyboardButton("⏳ My Pending Deals", callback_data="mypending")],
        [InlineKeyboardButton("🌍 Escrow Global Stats", callback_data="globalstats")]
    ]
    
    if is_admin(user_id):
        keyboard.append([InlineKeyboardButton("👑 Admin Panel", callback_data="admin_panel")])
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    welcome_text = (
        f"🚀 <b>Welcome {escape_html(user.upper())}!</b>\n\n"
        f"🔒 <b>Escrow Bot for {escape_html(GROUP_USERNAME)}</b>\n"
        f"⚡ Powered by {escape_html(POWERED_BY)}\n"
        f"🏦 <b>THE DIGITAL WORLD</b>\n"
        f"🎯 <b>FOCUS MUST WIN</b>\n\n"
        f"📌 <b>This is Your Personal Dashboard:</b>\n"
        f"Select the option below 👇"
    )
    
    await update.message.reply_text(
        welcome_text,
        reply_markup=reply_markup,
        parse_mode="HTML"
    )

# ============================================
# GROUP MESSAGE HANDLER
# ============================================

async def handle_group_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.chat.type in ["group", "supergroup"]:
        text = update.message.text
        user = update.effective_user.first_name
        
        if any(word in text.lower() for word in ["deal", "escrow", "buy", "sell", "trade"]):
            reply_text = (
                f"✅ <b>Deal Request Received!</b>\n\n"
                f"👤 <b>User:</b> {escape_html(user)}\n"
                f"📝 <b>Message:</b> {escape_html(text)}\n\n"
                f"🔒 <b>Escrow Bot for {escape_html(GROUP_USERNAME)}</b>\n"
                f"⚡ Powered by {escape_html(POWERED_BY)}\n\n"
                f"📌 Please wait for admin to process your request."
            )
            await update.message.reply_text(reply_text, parse_mode="HTML")
        
        elif text.startswith("/start"):
            await start(update, context)
        
        elif text.startswith("/help"):
            help_text = (
                f"🤖 <b>Escrow Bot Help</b>\n\n"
                f"📌 <b>Commands:</b>\n"
                f"• /start - Show dashboard\n"
                f"• /help - Show this message\n\n"
                f"🔒 <b>Escrow Bot for {escape_html(GROUP_USERNAME)}</b>\n"
                f"⚡ Powered by {escape_html(POWERED_BY)}"
            )
            await update.message.reply_text(help_text, parse_mode="HTML")

# ============================================
# BUTTON HANDLERS
# ============================================

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    user_name = query.from_user.first_name
    
    if query.data == "mystats":
        stats = get_user_stats(user_id)
        text = (
            f"👤 <b>{escape_html(user_name)} Deal stats !</b>\n\n"
            f"🏆 <b>Rank</b> ➤ #{stats['rank']}\n"
            f"📌 <b>Active deals</b> ➤ {stats['active_deals']}\n"
            f"📦 <b>Total Escrow's</b> ➤ {stats['total_escrows']}\n"
            f"💰 <b>Total Volume</b> :\n"
            f"  • <b>TON</b> ➤ {stats['volume']['TON']}\n"
            f"  • <b>USDT</b> ➤ {stats['volume']['USDT']}\n"
            f"  • <b>TR4</b> ➤ {stats['volume']['TR4']}\n\n"
            f"🔒 <b>Escrow Bot for {escape_html(GROUP_USERNAME)}</b>\n"
            f"⚡ Provided by {escape_html(POWERED_BY)} !"
        )
        await query.edit_message_text(text, parse_mode="HTML")
    
    elif query.data == "mydeals":
        keyboard = [[InlineKeyboardButton("🔙 Back", callback_data="back")]]
        await query.edit_message_text(
            f"❌ <b>No deals found for you!</b>\n\n"
            f"🔒 Escrow Bot for {escape_html(GROUP_USERNAME)}\n"
            f"⚡ Provided by {escape_html(POWERED_BY)}",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="HTML"
        )
    
    elif query.data == "mypending":
        keyboard = [[InlineKeyboardButton("🔙 Back", callback_data="back")]]
        await query.edit_message_text(
            f"⏳ <b>You have no Pending deals!</b>\n\n"
            f"🔙 Press Back to return.",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="HTML"
        )
    
    elif query.data == "globalstats":
        stats = data["global_stats"]
        keyboard = [
            [InlineKeyboardButton("🔄 Refresh", callback_data="globalstats")],
            [InlineKeyboardButton("🔙 Back", callback_data="back")]
        ]
        text = (
            f"🌍 <b>Escrow Global Statistics</b>\n\n"
            f"📊 <b>Total Deals:</b> {stats['total_deals']}\n\n"
            f"💰 <b>Total Volume:</b>\n"
            f"  • {stats['total_volume']['TON']:.2f} TON\n"
            f"  • {stats['total_volume']['USDT']:.2f} USDT\n"
            f"  • {stats['total_volume']['INR']:.2f} INR\n\n"
            f"🔒 <b>Escrow Bot for {escape_html(GROUP_USERNAME)}</b>\n"
            f"⚡ Provided by {escape_html(POWERED_BY)}"
        )
        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="HTML"
        )
    
    elif query.data == "admin_panel":
        if not is_admin(user_id):
            await query.edit_message_text("❌ <b>Unauthorized!</b> You are not an admin.", parse_mode="HTML")
            return
        
        keyboard = [
            [InlineKeyboardButton("👥 Total Users", callback_data="admin_users")],
            [InlineKeyboardButton("💰 Total Volume", callback_data="admin_volume")],
            [InlineKeyboardButton("📝 Add Deal", callback_data="admin_add_deal")],
            [InlineKeyboardButton("📊 Reset Stats", callback_data="admin_reset")],
            [InlineKeyboardButton("📢 Broadcast", callback_data="admin_broadcast")],
            [InlineKeyboardButton("🔙 Back", callback_data="back")]
        ]
        await query.edit_message_text(
            "👑 <b>Admin Panel</b>\n\nSelect an option:",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="HTML"
        )
    
    elif query.data == "admin_users":
        if not is_admin(user_id):
            return
        total_users = len(data["users"])
        keyboard = [[InlineKeyboardButton("🔙 Back", callback_data="admin_panel")]]
        await query.edit_message_text(
            f"👥 <b>Total Users:</b> {total_users}\n\n"
            f"🔒 {escape_html(GROUP_USERNAME)} Escrow Bot",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="HTML"
        )
    
    elif query.data == "admin_volume":
        if not is_admin(user_id):
            return
        stats = data["global_stats"]
        keyboard = [[InlineKeyboardButton("🔙 Back", callback_data="admin_panel")]]
        await query.edit_message_text(
            f"💰 <b>Total Escrow Volume:</b>\n\n"
            f"• {stats['total_volume']['TON']:.2f} TON\n"
            f"• {stats['total_volume']['USDT']:.2f} USDT\n"
            f"• {stats['total_volume']['INR']:.2f} INR\n\n"
            f"📊 <b>Total Deals:</b> {stats['total_deals']}",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="HTML"
        )
    
    elif query.data == "admin_add_deal":
        if not is_admin(user_id):
            return
        stats = data["global_stats"]
        stats["total_deals"] += 1
        stats["total_volume"]["TON"] += 10.5
        stats["total_volume"]["USDT"] += 250
        stats["total_volume"]["INR"] += 1500
        save_data(data)
        
        keyboard = [[InlineKeyboardButton("🔙 Back", callback_data="admin_panel")]]
        await query.edit_message_text(
            f"✅ <b>Deal Added Successfully!</b>\n\n"
            f"📊 New Total Deals: {stats['total_deals']}\n"
            f"💰 New Total Volume: {stats['total_volume']['TON']:.2f} TON",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="HTML"
        )
    
    elif query.data == "admin_reset":
        if not is_admin(user_id):
            return
        
        keyboard = [
            [InlineKeyboardButton("✅ Yes, Reset", callback_data="admin_reset_confirm")],
            [InlineKeyboardButton("❌ Cancel", callback_data="admin_panel")]
        ]
        await query.edit_message_text(
            "⚠️ <b>Are you sure you want to reset all stats?</b>\n\n"
            "This action cannot be undone!",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="HTML"
        )
    
    elif query.data == "admin_reset_confirm":
        if not is_admin(user_id):
            return
        
        data["global_stats"] = {
            "total_deals": 0,
            "total_volume": {"TON": 0, "USDT": 0, "INR": 0}
        }
        data["users"] = {}
        save_data(data)
        
        keyboard = [[InlineKeyboardButton("🔙 Back", callback_data="admin_panel")]]
        await query.edit_message_text(
            "✅ <b>All stats have been reset successfully!</b>",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="HTML"
        )
    
    elif query.data == "admin_broadcast":
        if not is_admin(user_id):
            return
        
        keyboard = [[InlineKeyboardButton("🔙 Back", callback_data="admin_panel")]]
        await query.edit_message_text(
            "📢 <b>Broadcast Message</b>\n\n"
            "Send a message to all users:\n"
            "Type: <code>/broadcast Your message here</code>\n\n"
            "Example: <code>/broadcast Welcome to our escrow bot!</code>",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="HTML"
        )
    
    elif query.data == "back":
        keyboard = [
            [InlineKeyboardButton("📊 My Stats", callback_data="mystats")],
            [InlineKeyboardButton("📋 My Deals Info", callback_data="mydeals")],
            [InlineKeyboardButton("⏳ My Pending Deals", callback_data="mypending")],
            [InlineKeyboardButton("🌍 Escrow Global Stats", callback_data="globalstats")]
        ]
        
        if is_admin(user_id):
            keyboard.append([InlineKeyboardButton("👑 Admin Panel", callback_data="admin_panel")])
        
        await query.edit_message_text(
            f"🚀 <b>Welcome Back!</b>\n\n"
            f"🔒 <b>Escrow Bot for {escape_html(GROUP_USERNAME)}</b>\n"
            f"⚡ Powered by {escape_html(POWERED_BY)}\n\n"
            f"📌 <b>Dashboard:</b>",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="HTML"
        )

# ============================================
# BROADCAST COMMAND
# ============================================

async def broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    
    if not is_admin(user_id):
        await update.message.reply_text("❌ Unauthorized!", parse_mode="HTML")
        return
    
    message = " ".join(context.args)
    if not message:
        await update.message.reply_text(
            "❌ Please provide a message!\nExample: <code>/broadcast Hello everyone!</code>",
            parse_mode="HTML"
        )
        return
    
    total_sent = 0
    for user_id in data["users"].keys():
        try:
            await context.bot.send_message(
                chat_id=int(user_id),
                text=f"📢 <b>Broadcast Message</b>\n\n{message}\n\n🔒 {escape_html(GROUP_USERNAME)}",
                parse_mode="HTML"
            )
            total_sent += 1
        except:
            pass
    
    await update.message.reply_text(f"✅ Broadcast sent to {total_sent} users!")

# ============================================
# MAIN
# ============================================

def main():
    print("🤖 Starting Escrow Bot...")
    print(f"🔒 Group: {GROUP_USERNAME}")
    print(f"⚡ Powered by: {POWERED_BY}")
    print(f"👑 Admin ID: {ADMIN_IDS}")
    
    app = Application.builder().token(BOT_TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("broadcast", broadcast))
    app.add_handler(CommandHandler("help", lambda u, c: u.message.reply_text(
        f"🤖 <b>Escrow Bot Help</b>\n\n"
        f"📌 <b>Commands:</b>\n"
        f"• /start - Show dashboard\n"
        f"• /help - Show this message\n"
        f"• /broadcast - Admin only\n\n"
        f"🔒 {escape_html(GROUP_USERNAME)}",
        parse_mode="HTML"
    )))
    
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_group_message))
    
    print("✅ Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
