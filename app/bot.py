import asyncio
import logging
from weakref import WeakValueDictionary

from telegram.ext import BaseUpdateProcessor, Application, CommandHandler, CallbackQueryHandler, TypeHandler
from telegram import Update

from app.config import TELEGRAM_BOT_TOKEN
from app.handlers import start, help as help_handler, email, otp, admin, batch

logger = logging.getLogger("tempmail.bot")


class PerChatProcessor(BaseUpdateProcessor):
    """Let independent chats progress while preserving order within each chat."""

    def __init__(self):
        super().__init__(max_concurrent_updates=8)
        self.locks = WeakValueDictionary()

    async def initialize(self):
        pass

    async def shutdown(self):
        pass

    async def do_process_update(self, update, coroutine):
        chat = update.effective_chat
        lock = self.locks.setdefault(chat.id if chat else None, asyncio.Lock())
        async with lock:
            await coroutine


def build_application() -> Application:
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).concurrent_updates(PerChatProcessor()).build()

    application.add_handler(TypeHandler(Update, batch.access_guard), group=-1)
    application.add_handler(CommandHandler("gen", batch.gen_command))
    application.add_handler(CallbackQueryHandler(batch.check_batch_callback, pattern=r"^batch:check:[0-9a-f]{16}$"))

    # Commands
    application.add_handler(CommandHandler("start", start.start_command))
    application.add_handler(CommandHandler("help", help_handler.help_command))
    application.add_handler(CommandHandler("stats", admin.stats_command))
    application.add_handler(CommandHandler("admin", admin.admin_command))
    application.add_handler(CommandHandler("users", admin.users_command))
    application.add_handler(CommandHandler("broadcast", admin.broadcast_command))
    application.add_handler(CommandHandler("health", admin.health_command))

    # Callback queries — routed by callback_data prefix.
    application.add_handler(CallbackQueryHandler(start.main_menu_callback, pattern=r"^menu:main$"))
    application.add_handler(CallbackQueryHandler(help_handler.help_callback, pattern=r"^menu:help$"))

    application.add_handler(CallbackQueryHandler(email.create_email_callback, pattern=r"^email:create$"))
    application.add_handler(CallbackQueryHandler(email.list_emails_callback, pattern=r"^email:list$"))
    application.add_handler(
        CallbackQueryHandler(email.delete_confirm_callback, pattern=r"^email:delete_confirm:")
    )
    application.add_handler(CallbackQueryHandler(email.delete_callback, pattern=r"^email:delete:"))
    application.add_handler(
        CallbackQueryHandler(email.delete_all_confirm_callback, pattern=r"^email:delete_all_confirm$")
    )
    application.add_handler(CallbackQueryHandler(email.delete_all_callback, pattern=r"^email:delete_all$"))

    application.add_handler(CallbackQueryHandler(otp.get_otp_callback, pattern=r"^email:otp:"))

    return application

