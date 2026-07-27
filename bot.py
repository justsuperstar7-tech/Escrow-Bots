import os
import logging
import json
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes, MessageHandler, filters

# ============================================
# 🔥 CONFIG - YOUR DETAILS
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

# ============================================
# START COMMAND
# ============================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user.first_name
    user_id = update.effective_user.id
    
    # Admin ke liye extra button
    keyboard = [
        [InlineKeyboardButton("📊 My Stats", callback_data="mystats")],
        [InlineKeyboardButton("📋 My Deals Info", callback_data="mydeals")],
        [InlineKeyboardButton("⏳ My Pending Deals", callback_data="mypending")],
        [InlineKeyboardButton("🌍 Escrow Global Stats", callback_data="globalstats")]
    ]
    
    # Sirf admin ko admin panel dikhega
    if is_admin(user_id):
        keyboard.append([InlineKeyboardButton("👑 Admin Panel", callback_data="admin_panel")])
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    welcome_text = (
        f"🚀 **Welcome {user.upper()}!**\n\n"
        f"🔒 **Escrow Bot for {GROUP_USERNAME}**\n"
        f"⚡ Powered by {POWERED_BY}\n"
        f"🏦 **THE DIGITAL WORLD**\n"
        f"🎯 **FOCUS MUST WIN**\n\n"
        f"📌 **This is Your Personal Dashboard:**\n"
        f"Select the option below 👇"
    )
    
    await update.message.reply_text(
        welcome_text,
        reply_markup=reply_markup,
        parse_mode="Markdown"
    )

# ============================================
# GROUP MESSAGE HANDLER (Valid Input Reply)
# ============================================

async def handle_group_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Group mein valid input ka reply"""
    if update.message.chat.type in ["group", "supergroup"]:
        text = update.message.text
        user = update.effective_user.first_name
        
        # Agar deal related message hai toh
        if any(word in text.lower() for word in ["deal", "escrow", "buy", "sell", "trade"]):
            reply_text = (
                f"✅ **Deal Request Received!**\n\n"
                f"👤 **User:** {user}\n"
                f"📝 **Message:** {text}\n\n"
                f"🔒 **Escrow Bot for {GROUP_USERNAME}**\n"
                f"⚡ Powered by {POWERED_BY}\n\n"
                f"📌 Please wait for admin to process your request."
            )
            await update.message.reply_text(reply_text, parse_mode="Markdown")
        
        # /start command handle
        elif text.startswith("/start"):
            await start(update, context)
        
        # Help command
        elif text.startswith("/help"):
            help_text = (
                f"🤖 **Escrow Bot Help**\n\n"
                f"📌 **Commands:**\n"
                f"• /start - Show dashboard\n"
                f"• /help - Show this message\n\n"
                f"🔒 **Escrow Bot for {GROUP_USERNAME}**\n"
                f"⚡ Powered by {POWERED_BY}"
            )
            await update.message.reply_text(help_text, parse_mode="Markdown")

# ============================================
# BUTTON HANDLERS
# ============================================

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    user_name = query.from_user.first_name
    
    # ========== MY STATS ==========
    if query.data == "mystats":
        stats = get_user_stats(user_id)
        text = (
            f"👤 **{user_name} Deal stats !**\n\n"
            f"🏆 **Rank** ➤ #{stats['rank']}\n"
            f"📌 **Active deals** ➤ {stats['active_deals']}\n"
            f"📦 **Total Escrow's** ➤ {stats['total_escrows']}\n"
            f"💰 **Total Volume** :\n"
            f"  • **TON** ➤ {stats['volume']['TON']}\n"
            f"  • **USDT** ➤ {stats['volume']['USDT']}\n"
            f"  • **TR4** ➤ {stats['volume']['TR4']}\n\n"
            f"🔒 **Escrow Bot for {GROUP_USERNAME}**\n"
            f"⚡ Provided by {POWERED_BY} !"
        )
        await query.edit_message_text(text, parse_mode="Markdown")
    
    # ========== MY DEALS ==========
    elif query.data == "mydeals":
        keyboard = [[InlineKeyboardButton("🔙 Back", callback_data="back")]]
        await query.edit_message_text(
            f"❌ **No deals found for you!**\n\n"
            f"🔒 Escrow Bot for {GROUP_USERNAME}\n"
            f"⚡ Provided by {POWERED_BY}",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="Markdown"
        )
    
    # ========== MY PENDING DEALS ==========
    elif query.data == "mypending":
        keyboard = [[InlineKeyboardButton("🔙 Back", callback_data="back")]]
        await query.edit_message_text(
            f"⏳ **You have no Pending deals!**\n\n"
            f"🔙 Press Back to return.",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="Markdown"
        )
    
    # ========== GLOBAL STATS ==========
    elif query.data == "globalstats":
        stats = data["global_stats"]
        keyboard = [
            [InlineKeyboardButton("🔄 Refresh", callback_data="globalstats")],
            [InlineKeyboardButton("🔙 Back", callback_data="back")]
        ]
        text = (
            f"🌍 **Escrow Global Statistics**\n\n"
            f"📊 **Total Deals:** {stats['total_deals']}\n\n"
            f"💰 **Total Volume:**\n"
            f"  • {stats['total_volume']['TON']:.2f} TON\n"
            f"  • {stats['total_volume']['USDT']:.2f} USDT\n"
            f"  • {stats['total_volume']['INR']:.2f} INR\n\n"
            f"🔒 **Escrow Bot for {GROUP_USERNAME}**\n"
            f"⚡ Provided by {POWERED_BY}"
        )
        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="Markdown"
        )
    
    # ========== ADMIN PANEL (Only Admin) ==========
    elif query.data == "admin_panel":
        if not is_admin(user_id):
            await query.edit_message_text("❌ **Unauthorized!** You are not an admin.")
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
            "👑 **Admin Panel**\n\nSelect an option:",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="Markdown"
        )
    
    # ========== ADMIN: Total Users ==========
    elif query.data == "admin_users":
        if not is_admin(user_id):
            return
        total_users = len(data["users"])
        keyboard = [[InlineKeyboardButton("🔙 Back", callback_data="admin_panel")]]
        await query.edit_message_text(
            f"👥 **Total Users:** {total_users}\n\n"
            f"🔒 {GROUP_USERNAME} Escrow Bot",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="Markdown"
        )
    
    # ========== ADMIN: Total Volume ==========
    elif query.data == "admin_volume":
        if not is_admin(user_id):
            return
        stats = data["global_stats"]
        keyboard = [[InlineKeyboardButton("🔙 Back", callback_data="admin_panel")]]
        await query.edit_message_text(
            f"💰 **Total Escrow Volume:**\n\n"
            f"• {stats['total_volume']['TON']:.2f} TON\n"
            f"• {stats['total_volume']['USDT']:.2f} USDT\n"
            f"• {stats['total_volume']['INR']:.2f} INR\n\n"
            f"📊 **Total Deals:** {stats['total_deals']}",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="Markdown"
        )
    
    # ========== ADMIN: Add Deal ==========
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
            "✅ **Deal Added Successfully!**\n\n"
            f"📊 New Total Deals: {stats['total_deals']}\n"
            f"💰 New Total Volume: {stats['total_volume']['TON']:.2f} TON",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="Markdown"
        )
    
    # ========== ADMIN: Reset Stats ==========
    elif query.data == "admin_reset":
        if not is_admin(user_id):
            return
        
        keyboard = [
            [InlineKeyboardButton("✅ Yes, Reset", callback_data="admin_reset_confirm")],
            [InlineKeyboardButton("❌ Cancel", callback_data="admin_panel")]
        ]
        await query.edit_message_text(
            "⚠️ **Are you sure you want to reset all stats?**\n\n"
            "This action cannot be undone!",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="Markdown"
        )
    
    # ========== ADMIN: Reset Confirm ==========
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
            "✅ **All stats have been reset successfully!**",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="Markdown"
        )
    
    # ========== ADMIN: Broadcast ==========
    elif query.data == "admin_broadcast":
        if not is_admin(user_id):
            return
        
        keyboard = [[InlineKeyboardButton("🔙 Back", callback_data="admin_panel")]]
        await query.edit_message_text(
            "📢 **Broadcast Message**\n\n"
            "Send a message to all users:\n"
            "Type: `/broadcast Your message here`\n\n"
            "Example: `/broadcast Welcome to our escrow bot!`",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="Markdown"
        )
    
    # ========== BACK BUTTON ==========
    elif query.data == "back":
        keyboard = [
            [InlineKeyboardButton("📊 My Stats", callback_data="mystats")],
            [InlineKeyboardButton("📋 My Deals Info", callback_data="mydeals")],
            [InlineKeyboardButton("⏳ My Pending Deals", callback_data="mypending")],
            [InlineKeyboardButton("🌍 Escrow Global Stats", callback_data="globalstats")]
        ]
        
        # Sirf admin ko admin panel dikhega
        if is_admin(user_id):
            keyboard.append([InlineKeyboardButton("👑 Admin Panel", callback_data="admin_panel")])
        
        await query.edit_message_text(
            f"🚀 **Welcome Back!**\n\n"
            f"🔒 **Escrow Bot for {GROUP_USERNAME}**\n"
            f"⚡ Powered by {POWERED_BY}\n\n"
            f"📌 **Dashboard:**",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="Markdown"
        )

# ============================================
# BROADCAST COMMAND (Admin Only)
# ============================================

async def broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    
    if not is_admin(user_id):
        await update.message.reply_text("❌ Unauthorized!")
        return
    
    message = " ".join(context.args)
    if not message:
        await update.message.reply_text("❌ Please provide a message!\nExample: `/broadcast Hello everyone!`")
        return
    
    total_sent = 0
    for user_id in data["users"].keys():
        try:
            await context.bot.send_message(
                chat_id=int(user_id),
                text=f"📢 **Broadcast Message**\n\n{message}\n\n🔒 {GROUP_USERNAME}",
                parse_mode="Markdown"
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
    
    # Commands
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("broadcast", broadcast))
    app.add_handler(CommandHandler("help", lambda u, c: u.message.reply_text(
        f"🤖 **Escrow Bot Help**\n\n"
        f"📌 **Commands:**\n"
        f"• /start - Show dashboard\n"
        f"• /help - Show this message\n"
        f"• /broadcast - Admin only\n\n"
        f"🔒 {GROUP_USERNAME}",
        parse_mode="Markdown"
    )))
    
    # Button Handler
    app.add_handler(CallbackQueryHandler(button_handler))
    
    # Group Message Handler (valid input reply)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_group_message))
    
    print("✅ Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()