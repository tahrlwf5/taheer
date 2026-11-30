# This module is part of https://github.com/nabilanavab/ilovepdf
# Feel free to use and contribute to this project. Your contributions are welcome!
# copyright ©️ 2021 nabilanavab

file_name = "plugins/dm/__check__.py"

from plugins import *
from configs.db import *
from lang import langList
from pyrogram import enums
from configs.log import log
from plugins.utils import *
from configs.config import *
from .start import extract_data
from pyrogram.types import Message
from lang.__users__ import userLang
from configs.db import dataBASE, myID
from pyrogram.errors import UserNotParticipant
from pyrogram import Client as ILovePDF, filters

if dataBASE.MONGODB_URI:
    from database import db


async def safe_typing(message: Message):
    """Send the typing action without allowing a temporary Telegram error
    to interrupt the message handler.
    """
    try:
        await message.reply_chat_action(enums.ChatAction.TYPING)
    except Exception as error:
        logger.warning(
            "Could not send typing action for chat %s: %s",
            getattr(getattr(message, "chat", None), "id", "unknown"),
            error,
        )


async def stopBot(_, __, message: Message):
    if (message.chat.id in dm.ADMINS) and message.text == "/stop":
        return False
    return True if settings.STOP_BOT else False


_stop_bot = filters.create(stopBot)
@ILovePDF.on_message(_stop_bot & filters.incoming)
async def stop_bot(bot, message):
    try:
        lang_code = await util.getLang(message.chat.id)
        await safe_typing(message)
        if dataBASE.MONGODB_URI:  # CHECK IF USER IN DATABASE
            lang_code, referID, get_pdf, md5_str = await extract_data(
                f"{message.text}-"
            )
            await log.newUser(bot, message, lang_code, referID)
        trans_txt, trans_btn = await util.translate(
            text="_STOP", button="_STOP_CB", lang_code=lang_code
        )
        return await message.reply_photo(
            photo=images.WELCOME_PIC,
            reply_markup=trans_btn,
            caption=trans_txt.format(
                message.from_user.mention, myID[0].mention
            )
        )
    except Exception as Error:
        logger.exception("🐞 %s stop_bot: %s" % (file_name, Error))


# BANNED USER
async def bannedUsers(_, __, message: Message):
    if (
        (message.from_user.id in dm.BANNED_USERS)
        or ((dm.ADMIN_ONLY) and (message.from_user.id not in dm.ADMINS))
        or ((dataBASE.MONGODB_URI) and (message.from_user.id in BANNED_USR_DB))
    ):
        return True
    return False


banned_user = filters.create(bannedUsers)
@ILovePDF.on_message(filters.private & banned_user & filters.incoming)
async def bannedUsr(bot, message):
    try:
        lang_code = await util.getLang(message.chat.id)
        await safe_typing(message)
        # IF USER BANNED FROM DATABASE
        if message.from_user.id in BANNED_USR_DB:
            ban = await db.get_key(id=message.from_user.id, key="banned")
            trans_txt, trans_btn = await util.translate(
                text="BAN['UCantUseDB']", button="BAN['banCB']", lang_code=lang_code
            )
            return await message.reply_photo(
                photo=images.BANNED_PIC,
                reply_markup=trans_btn,
                quote=True,
