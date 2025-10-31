from aiogram import Router, F
from aiogram.types import Message, FSInputFile
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from config import user_lang
from texts import texts
from keyboards import back_button, main_menu, language_buttons
from gtts import gTTS
import os

router = Router()


class TTSStates(StatesGroup):
    choose_lang = State()
    waiting_for_text = State()


def map_tts_lang(code):
    mapping = {
        "uzb": "uz",
        "rus": "ru",
        "eng": "en",
        "tur": "tr",
        "arb": "ar",
        "fra": "fr",
        "xit": "zh-CN",
        "jpn": "ja",
        "deu": "de",
        "kaz": "kk",
    }
    return mapping.get(code)


@router.message(
    F.text.in_([texts["uz"]["tts"], texts["ru"]["tts"], texts["en"]["tts"]])
)
async def tts_entry(msg: Message, state: FSMContext):
    lang = user_lang.get(msg.from_user.id, "uz")
    await msg.answer(texts[lang]["choose_tts_lang"], reply_markup=language_buttons())
    await state.set_state(TTSStates.choose_lang)


@router.message(TTSStates.choose_lang)
async def choose_tts_lang(msg: Message, state: FSMContext):
    code = msg.text.split()[0].lower()
    tts_lang = map_tts_lang(code)

    lang = user_lang.get(msg.from_user.id, "uz")

    if not tts_lang:
        await msg.answer(
            "❌ Til noto‘g‘ri tanlandi. Iltimos, tugmalardan birini tanlang."
        )
        return

    await state.update_data(tts_lang=tts_lang)
    await msg.answer(texts[lang]["ask_tts"], reply_markup=back_button(lang))
    await state.set_state(TTSStates.waiting_for_text)


@router.message(TTSStates.waiting_for_text)
async def generate_voice(msg: Message, state: FSMContext):
    lang = user_lang.get(msg.from_user.id, "uz")
    if msg.text == texts[lang]["back"]:
        await msg.answer(texts[lang]["menu"], reply_markup=main_menu(lang))
        await state.clear()
        return

    data = await state.get_data()
    tts_lang = data.get("tts_lang")

    if not tts_lang:
        await msg.answer("❌ Til aniqlanmadi. Iltimos, menyudan qayta boshlang.")
        await state.clear()
        return

    try:
        tts = gTTS(text=msg.text, lang=tts_lang)
        filename = f"voice_{msg.from_user.id}.mp3"
        tts.save(filename)

        await msg.answer(texts[lang]["tts_success"])
        await msg.answer_voice(FSInputFile(filename))
        os.remove(filename)
    except Exception as e:
        await msg.answer("❌ Ovoz yaratishda xatolik yuz berdi.")

    await state.clear()
