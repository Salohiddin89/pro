from aiogram import Router, F
from aiogram.types import Message
from config import user_lang
from texts import texts
from keyboards import main_menu

router = Router()


@router.message(
    F.text.in_([texts["uz"]["profile"], texts["ru"]["profile"], texts["en"]["profile"]])
)
async def show_profile(msg: Message):
    lang = user_lang.get(msg.from_user.id, "uz")

    name = msg.from_user.full_name
    user_id = msg.from_user.id
    username = msg.from_user.username or "—"
    language = lang.upper()

    reply = {
        "uz": f"👤 <b>Foydalanuvchi ma’lumotlari</b>\n\n🪪 ID: <code>{user_id}</code>\n📛 Ism: {name}\n🔗 Username: @{username}\n🌐 Tanlangan til: {language}",
        "ru": f"👤 <b>Информация о пользователе</b>\n\n🪪 ID: <code>{user_id}</code>\n📛 Имя: {name}\n🔗 Username: @{username}\n🌐 Выбранный язык: {language}",
        "en": f"👤 <b>User Info</b>\n\n🪪 ID: <code>{user_id}</code>\n📛 Name: {name}\n🔗 Username: @{username}\n🌐 Selected language: {language}",
    }

    await msg.answer(reply[lang], parse_mode="HTML", reply_markup=main_menu(lang))
