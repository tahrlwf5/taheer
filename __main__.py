# This module is part of https://github.com/nabilanavab/ilovepdf
# Feel free to use and contribute to this project. Your contributions are welcome!
# copyright ©️ 2021 nabilanavab

file_name = "__main__.py"


iLovePDF = '''
  _   _                  ___  ___  ____ ™
 | | | |   _____ _____  | _ \|   \|  __| 
 | | | |__/ _ \ V / -_) |  _/| |) |  _|  
 |_| |___,\___/\_/\___| |_|  |___/|_|    
                         ❤ [Nabil A Navab] 
                         ❤ Email: nabilanavab@gmail.com
                         ❤ Telegram: @nabilanavab
'''


import asyncio, os
import shutil, sys
from pdf import works
from configs.db import *
from logger import logger
from pyromod import listen
from lang import __users__
from plugins.utils import *
from configs.log import log
from configs.beta import BETA
from configs.config import bot, settings, images
from pyrogram import Client as ILovePDF, errors
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup, BotCommand


if dataBASE.MONGODB_URI:
    from database import db

if not bot.API_TOKEN or not bot.API_HASH or not bot.API_ID:
    logger.debug(f"bot.API_TOKEN, bot.API_HASH, bot.API_ID : MANDATORY")
    sys.exit()

# PYROGRAM
class Bot(ILovePDF):
    def __init__(self):
        super().__init__(
            name="ILovePDF",
            api_id=bot.API_ID,
            api_hash=bot.API_HASH,
            bot_token=bot.API_TOKEN,
            plugins={"root": "plugins"},
        )
        self._watchdog_task = None
        self._reconnect_lock = asyncio.Lock()

    async def start(self):
        if dataBASE.MONGODB_URI:
            # --- Loads Banned UsersId to List -----
            b_users, b_chats = await db.get_banned()
            BANNED_USR_DB.extend(b_users)
            BANNED_GRP_DB.extend(b_chats)

            beta_users = await db.get_beta()
            BETA.extend(beta_users)
            # ------- Loads UsersId with custom THUMBNAIL ---------
            users = await db.get_all_users()  # Get all users' Data
            async for user in users:
                if settings.MULTI_LANG_SUP:
                    lang = user.get("lang", False)
                    if (lang != False) and (lang != settings.DEFAULT_LANG):
                        __users__.userLang[user.get("id")] = f"{lang}"
                if user.get("thumb", False):
                    CUSTOM_THUMBNAIL_U.append(user["id"])

            groups = await db.get_all_chats()
            async for group in groups:
                GROUPS.append(group["id"])
                if settings.MULTI_LANG_SUP:
                    lang = group.get("lang", False)
                    if (lang != False) and (lang != settings.DEFAULT_LANG):
                        __users__.userLang[group.get("id")] = f"{lang}"
                if group.get("thumb", False):
                    CUSTOM_THUMBNAIL_C.append(group["id"])

            # -- Loads Other Necessary Data --
            users = await db.get_all_users()
            async for user in users:
                if (
                    user.get("api", False)
                    or user.get("fname", False)
                    or user.get("capt", False)
                ):
                    DATA[user.get("id")] = [0, 0, 0]
                    if user.get("api", False):
                        DATA[user.get("id")][0] = 1
                    if user.get("fname", False):
                        DATA[user.get("id")][1] = 1
                    if user.get("capt", False):
                        DATA[user.get("id")][2] = 1

        # -----> Telebot/Pyrogram Client Starting <-----
        try:
            await super().start()
        except errors.FloodWait as e:
            logger.debug(f"wait {e.value} seconds.. automtically restarts..")
            for time in range(e.value, 0, -10):
                await asyncio.sleep(10)
                if time % 10 == 0:
                    logger.debug(f"Remaining seconds: {time}")
            await super().start()

        myID.append(await app.get_me())
        command, _ = await util.translate(
            text="BOT_COMMAND", lang_code=settings.DEFAULT_LANG
        )
        await app.set_bot_commands(
            [BotCommand(i, command[i]) for i in command], language_code="en"
        )

        # -----> SETTING FORCE SUBSCRIPTION <-----
        if settings.UPDATE_CHANNEL:
            try:
                inviteLink = await app.get_chat(int(settings.UPDATE_CHANNEL))
                chanlCount = inviteLink.members_count
                if not inviteLink and inviteLink.username:
                    inviteLink = await app.create_chat_invite_link(
                        int(settings.UPDATE_CHANNEL)
                    )
                    invite_link.append(inviteLink.invite_link)
                else:
