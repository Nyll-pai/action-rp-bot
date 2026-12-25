import asyncio
import os
import aiohttp
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import (
    InlineQueryResultArticle, InputTextMessageContent,
    InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
)

TOKEN = os.getenv("BOT_TOKEN")
bot = Bot(token=TOKEN)
dp = Dispatcher()

# действие: (эмодзи, категория nekos.best или None, глагол для принятия, текст отказа)
ACTIONS = {
    "поцеловать": ("😘", "kiss", "поцеловал(а)", "уклонился(-ась) от поцелуя"),
    "обнять":     ("🤗", "hug", "обнял(а)", "отказался(-ась) от объятий"),
    "ударить":    ("👊", "slap", "ударил(а)", "увернулся(-ась) от удара"),
    "пнуть":      ("🦵", None, "пнул(а)", "отпрыгнул(а)"),
    "погладить":  ("✋", "pat", "погладил(а)", "не дал(а) себя погладить"),
    "укусить":    ("🦷", "bite", "укусил(а)", "не дал(а) себя укусить"),
    "помахать":   ("👋", "wave", "помахал(а)", "не помахал(а) в ответ"),
    "поклониться":("🙇", None, "поклонился(-ась)", "не поклонился(-ась)"),
    "пожать руку":("🤝", "handshake", "пожал(а) руку", "не подал(а) руку"),
    "подмигнуть": ("😉", "wink", "подмигнул(а)", "не подмигнул(а)"),
    "пощекотать": ("🤣", "tickle", "пощекотал(а)", "убежал(а)"),
    "похлопать":  ("👏", "clap", "похлопал(а)", "проигнорировал(а)"),
    "ударить по голове": ("💥", "slap", "ударил(а) по голове", "увернулся(-ась)"),
    "трахнуть":   ("🔥", None, "трахнул(а)", "отказался(-ась)"),
}

@dp.message(Command("start"))
async def start(m: types.Message):
    await m.answer("Введи в чате @action_rp_2027_bot поцеловать (или другое действие)")

@dp.inline_query()
async def inline(q: types.InlineQuery):
    query = q.query.strip().lower()
    results = []

    for name, (emoji, _, _, _) in ACTIONS.items():
        if query and not name.startswith(query):
            continue
        results.append(
            InlineQueryResultArticle(
                id=name.replace(" ", "_"),
                title=f"{emoji} {name.capitalize()}",
                description=f"Предложить собеседнику: {name}",
                input_message_content=InputTextMessageContent(
                    message_text=f"{emoji} {q.from_user.first_name} хочет вас {name}"
                ),
                reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
                    InlineKeyboardButton(
                        text="✅ Принять",
                        callback_data=f"yes|{name.replace('|', '')}|{q.from_user.id}"
                    ),
                    InlineKeyboardButton(
                        text="❌ Отклонить",
                        callback_data=f"no|{name.replace('|', '')}|{q.from_user.id}"
                    ),
                ]])
            )
        )

    await q.answer(results[:20], cache_time=0)

@dp.callback_query(lambda c: c.data and ("|" in c.data))
async def cb(c: CallbackQuery):
    try:
        action_type, name, initiator_id = c.data.split("|")
        initiator_id = int(initiator_id)
    except Exception:
        await c.answer("Ошибка данных", show_alert=True)
        return

    if c.from_user.id == initiator_id:
        await c.answer("Это не для тебя 🙂", show_alert=True)
        return

    if name not in ACTIONS:
        await c.answer("Действие не найдено", show_alert=True)
        return

    emoji, category, verb, refuse_text = ACTIONS[name]
    name_user = c.from_user.first_name

    if action_type == "yes":
        await c.answer("Принято 😊")
        if c.message:
            try:
                await c.message.edit_text(
                    f"{emoji} {name_user} {verb} вас",
                    reply_markup=None
                )
            except Exception:
                pass
        if category:
            gif_url = await get_gif(category)
            if gif_url and c.message:
                try:
                    await c.message.answer_animation(gif_url)
                except Exception:
                    pass
    else:
        await c.answer("Отклонено")
        if c.message:
            try:
                await c.message.edit_text(
                    f"🙅 {name_user} {refuse_text}",
                    reply_markup=None
                )
            except Exception:
                pass

async def get_gif(category: str):
    try:
        async with aiohttp.ClientSession() as s:
            async with s.get(
                f"https://nekos.best/api/v2/{category}",
                timeout=aiohttp.ClientTimeout(total=10)
            ) as r:
                data = await r.json()
                return data["results"][0]["url"]
    except Exception:
        return None

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
