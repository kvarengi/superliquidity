#!/usr/bin/env python3
"""
Overtone Trading Bot
-------------------
Telegram bot for managing credit limits for TON wallet holders.
Features:
- Per-contact credit limits (0-100%)
- Global credit limit management
- Interest-based group hierarchies
- Automatic group suggestions
"""
import os
from dataclasses import dataclass
from datetime import datetime
from typing import Dict, List, Optional
import logging

from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
)
from sqlalchemy import create_engine, Column, Integer, String, Float, ForeignKey, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker, Session

# Load environment variables
load_dotenv("overtone.env")
TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///overtone.db")
MAX_CREDIT = float(os.getenv("MAX_CREDIT_LIMIT", "100"))
DEFAULT_CREDIT = float(os.getenv("DEFAULT_CREDIT_LIMIT", "0"))

# Configure logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Database setup
Base = declarative_base()

class Contact(Base):
    __tablename__ = "contacts"
    
    id = Column(Integer, primary_key=True)
    telegram_id = Column(String, unique=True, nullable=False)
    ton_wallet = Column(String, unique=True)
    credit_limit = Column(Float, default=DEFAULT_CREDIT)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    group_memberships = relationship("GroupMembership", back_populates="contact")

class InterestGroup(Base):
    __tablename__ = "interest_groups"
    
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    parent_id = Column(Integer, ForeignKey("interest_groups.id"))
    credit_multiplier = Column(Float, default=1.0)  # Множитель к базовому лимиту
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Self-referential relationship for tree structure
    children = relationship("InterestGroup")
    members = relationship("GroupMembership", back_populates="group")

class GroupMembership(Base):
    __tablename__ = "group_memberships"
    
    id = Column(Integer, primary_key=True)
    contact_id = Column(Integer, ForeignKey("contacts.id"))
    group_id = Column(Integer, ForeignKey("interest_groups.id"))
    joined_at = Column(DateTime, default=datetime.utcnow)
    
    contact = relationship("Contact", back_populates="group_memberships")
    group = relationship("InterestGroup", back_populates="members")

# Initialize database
engine = create_engine(DATABASE_URL)
Base.metadata.create_all(engine)
SessionLocal = sessionmaker(bind=engine)

# Helper functions
def get_db() -> Session:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send welcome message when /start is issued."""
    user = update.effective_user
    welcome_text = (
        f"Привет, {user.first_name}! 👋\n\n"
        "Я помогаю управлять кредитными лимитами для контактов с TON-кошельками.\n\n"
        "Основные команды:\n"
        "/wallet - Привязать TON кошелек\n"
        "/setlimit - Установить лимит для контакта\n"
        "/groups - Управление группами интересов\n"
        "/help - Подробная справка"
    )
    await update.message.reply_text(welcome_text)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send detailed help message."""
    help_text = (
        "🔹 Основные функции:\n\n"
        "1️⃣ Управление лимитами\n"
        "  • /setlimit @username 50 - установить лимит 50%\n"
        "  • /getlimit @username - проверить текущий лимит\n"
        "  • /global 70 - установить глобальный лимит 70%\n\n"
        "2️⃣ Группы интересов\n"
        "  • /newgroup name - создать группу\n"
        "  • /addtogroup @username group - добавить в группу\n"
        "  • /listgroups - список групп\n\n"
        "3️⃣ TON-кошельки\n"
        "  • /wallet address - привязать кошелек\n"
        "  • /checkwallet @username - проверить кошелек\n\n"
        "🔸 Дополнительно:\n"
        "  • Лимиты: от 0% до 100%\n"
        "  • Группы образуют дерево\n"
        "  • Каждая группа может иметь свой множитель"
    )
    await update.message.reply_text(help_text)

async def set_wallet(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Link TON wallet to user."""
    if not context.args:
        await update.message.reply_text(
            "Пожалуйста, укажите адрес кошелька:\n"
            "/wallet EQC..."
        )
        return

    wallet = context.args[0]
    user_id = str(update.effective_user.id)
    
    db = next(get_db())
    contact = db.query(Contact).filter_by(telegram_id=user_id).first()
    
    if not contact:
        contact = Contact(telegram_id=user_id, ton_wallet=wallet)
        db.add(contact)
    else:
        contact.ton_wallet = wallet
        
    db.commit()
    
    await update.message.reply_text(
        f"✅ Кошелек успешно привязан:\n{wallet[:6]}...{wallet[-4:]}"
    )

async def set_limit(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Set credit limit for a contact."""
    if len(context.args) != 2:
        await update.message.reply_text(
            "Формат: /setlimit @username 50"
        )
        return
        
    username, limit_str = context.args
    try:
        limit = float(limit_str)
        if not 0 <= limit <= 100:
            raise ValueError("Limit must be 0-100")
    except ValueError:
        await update.message.reply_text("❌ Лимит должен быть числом от 0 до 100")
        return

    # Here would be logic to resolve username to telegram_id
    # and update the contact's credit limit in database
    
    await update.message.reply_text(
        f"✅ Установлен лимит {limit}% для {username}"
    )

async def manage_groups(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Show group management interface."""
    keyboard = [
        [
            InlineKeyboardButton("➕ Создать группу", callback_data="newgroup"),
            InlineKeyboardButton("📋 Список групп", callback_data="listgroups")
        ],
        [
            InlineKeyboardButton("👥 Добавить участника", callback_data="addmember"),
            InlineKeyboardButton("⚙️ Настройки групп", callback_data="groupsettings")
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "Управление группами интересов:",
        reply_markup=reply_markup
    )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle button presses from inline keyboards."""
    query = update.callback_query
    await query.answer()
    
    if query.data == "newgroup":
        await query.message.reply_text(
            "Чтобы создать группу, используйте команду:\n"
            "/newgroup название [родительская_группа]"
        )
    elif query.data == "listgroups":
        # Here would be logic to fetch and display groups tree
        await query.message.reply_text("🌳 Дерево групп интересов:")
    # ... other button handlers

def main() -> None:
    """Start the bot."""
    # Create application and add handlers
    application = Application.builder().token(TELEGRAM_TOKEN).build()
    
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("wallet", set_wallet))
    application.add_handler(CommandHandler("setlimit", set_limit))
    application.add_handler(CommandHandler("groups", manage_groups))
    application.add_handler(CallbackQueryHandler(button_handler))
    
    # Start the bot
    application.run_polling()

if __name__ == "__main__":
    main()