from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from keyboards import language_keyboard, main_menu
from config import user_lang
from texts import texts

router = Router()


@router.message(F.text == "/start")
async def start_handler(msg: Message):
    name = msg.from_user.first_name
    await msg.answer(
        f"👋 Hello, {name}! Choose your language:\n"
        f"👋 Привет, {name}! Выберите язык:\n"
        f"👋 Salom, {name}! Tilni tanlang:",
        reply_markup=language_keyboard(),
    )


@router.callback_query(F.data.startswith("lang_"))
async def set_language(callback: CallbackQuery):
    lang = callback.data.split("_")[1]
    user_lang[callback.from_user.id] = lang
    await callback.message.answer(texts[lang]["menu"], reply_markup=main_menu(lang))
