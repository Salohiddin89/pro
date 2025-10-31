from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from config import RAPIDAPI_KEY, RAPIDAPI_HOST, user_lang
from texts import texts
from keyboards import back_button, main_menu
import requests

router = Router()


class ChatGptStates(StatesGroup):
    waiting_for_question = State()


@router.message(
    F.text.in_([texts["uz"]["chatgpt"], texts["ru"]["chatgpt"], texts["en"]["chatgpt"]])
)
async def chatgpt_entry(msg: Message, state: FSMContext):
    lang = user_lang.get(msg.from_user.id, "uz")
    await msg.answer(texts[lang]["ask_chatgpt"], reply_markup=back_button(lang))
    await state.set_state(ChatGptStates.waiting_for_question)


@router.message(ChatGptStates.waiting_for_question)
async def chatgpt_answer(msg: Message, state: FSMContext):
    lang = user_lang.get(msg.from_user.id, "uz")

    # Faqat "🏠 Asosiy menyu" bo‘lsa — ChatGPT rejimidan chiqamiz
    if msg.text == texts[lang]["menu"]:
        await msg.answer(texts[lang]["menu"], reply_markup=main_menu(lang))
        await state.clear()
        return

    try:
        url = "https://chatgpt-42.p.rapidapi.com/conversationgpt4"
        headers = {
            "content-type": "application/json",
            "X-RapidAPI-Key": RAPIDAPI_KEY,
            "X-RapidAPI-Host": RAPIDAPI_HOST,
        }
        payload = {"messages": [{"role": "user", "content": msg.text}]}

        res = requests.post(url, json=payload, headers=headers).json()
        reply = res.get("result")

        if not reply:
            raise ValueError("Javob topilmadi")

        await msg.answer(reply)

    except Exception as e:
        await msg.answer(f"{texts[lang]['error']}\nXato: {str(e)}")

    # ❌ Holatni tozalamaslik kerak — foydalanuvchi yana savol berishi mumkin
