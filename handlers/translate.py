from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from config import user_lang
from texts import texts
from keyboards import back_button, main_menu, language_buttons
from deep_translator import GoogleTranslator

router = Router()


class TranslateStates(StatesGroup):
    from_lang = State()
    to_lang = State()
    waiting_for_text = State()


# Til kodlarini Google Translate formatiga moslashtirish
def map_lang_code(code):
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
    return mapping.get(code, "en")


@router.message(
    F.text.in_(
        [texts["uz"]["translate"], texts["ru"]["translate"], texts["en"]["translate"]]
    )
)
async def translate_entry(msg: Message, state: FSMContext):
    lang = user_lang.get(msg.from_user.id, "uz")
    await msg.answer(texts[lang]["choose_from_lang"], reply_markup=language_buttons())
    await state.set_state(TranslateStates.from_lang)


@router.message(TranslateStates.from_lang)
async def choose_from_lang(msg: Message, state: FSMContext):
    code = msg.text.split()[0].lower()
    await state.update_data(from_lang=map_lang_code(code))
    lang = user_lang.get(msg.from_user.id, "uz")
    await msg.answer(
        texts[lang]["choose_to_lang"], reply_markup=language_buttons(exclude=code)
    )
    await state.set_state(TranslateStates.to_lang)


@router.message(TranslateStates.to_lang)
async def choose_to_lang(msg: Message, state: FSMContext):
    code = msg.text.split()[0].lower()
    await state.update_data(to_lang=map_lang_code(code))
    lang = user_lang.get(msg.from_user.id, "uz")
    await msg.answer(texts[lang]["ask_translate"], reply_markup=back_button(lang))
    await state.set_state(TranslateStates.waiting_for_text)


@router.message(TranslateStates.waiting_for_text)
async def translate_text(msg: Message, state: FSMContext):
    lang = user_lang.get(msg.from_user.id, "uz")
    if msg.text == texts[lang]["back"]:
        await msg.answer(texts[lang]["menu"], reply_markup=main_menu(lang))
        await state.clear()
        return

    data = await state.get_data()
    from_lang = data["from_lang"]
    to_lang = data["to_lang"]

    result = GoogleTranslator(source=from_lang, target=to_lang).translate(msg.text)

    reply = texts[lang]["translate_result"].format(
        from_lang=from_lang, to_lang=to_lang, text=msg.text, translated=result
    )

    await msg.answer(reply, parse_mode="HTML")
    await state.clear()
