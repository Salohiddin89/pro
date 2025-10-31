from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from keyboards import back_button, main_menu
from config import user_lang
from texts import texts
import wikipedia

router = Router()


class WikiStates(StatesGroup):
    waiting_for_query = State()


@router.message(
    F.text.in_([texts["uz"]["wiki"], texts["ru"]["wiki"], texts["en"]["wiki"]])
)
async def wiki_entry(msg: Message, state: FSMContext):
    lang = user_lang.get(msg.from_user.id, "uz")
    wikipedia.set_lang(lang)
    await msg.answer(texts[lang]["ask"], reply_markup=back_button(lang))
    await state.set_state(WikiStates.waiting_for_query)


@router.message(WikiStates.waiting_for_query)
async def wiki_search(msg: Message, state: FSMContext):
    lang = user_lang.get(msg.from_user.id, "uz")
    if msg.text == texts[lang]["back"]:
        await msg.answer(texts[lang]["menu"], reply_markup=main_menu(lang))
        await state.clear()
        return

    wikipedia.set_lang(lang if lang in ["uz", "ru", "en"] else "uz")

    try:
        results = wikipedia.search(msg.text)
        if not results:
            await msg.answer("❌ Ma'lumot topilmadi.")
            return

        title = results[0]
        summary = wikipedia.summary(title, sentences=5)

        reply = f"📌 <b>{title}</b>\n\n{summary}"
        await msg.answer(reply, parse_mode="HTML")

    except wikipedia.exceptions.DisambiguationError as e:
        options = "\n".join(f"• {opt}" for opt in e.options[:5])
        await msg.answer(f"🔎 Bu so‘z bir nechta ma’noga ega:\n{options}")
    except wikipedia.exceptions.PageError:
        await msg.answer("❌ Sahifa topilmadi.")
    except Exception as e:
        await msg.answer(f"❌ Xatolik yuz berdi.\n{str(e)}")


@router.message(
    F.text.in_([texts["uz"]["back"], texts["ru"]["back"], texts["en"]["back"]])
)
async def back_to_menu(msg: Message, state: FSMContext):
    lang = user_lang.get(msg.from_user.id, "uz")
    await msg.answer(texts[lang]["menu"], reply_markup=main_menu(lang))
    await state.clear()
