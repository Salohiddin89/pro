from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from config import user_lang
from texts import texts
from keyboards import currency_buttons, back_button, main_menu
import requests

router = Router()


class CurrencyStates(StatesGroup):
    from_currency = State()
    to_currency = State()
    amount = State()


# Valyuta kodlari
def map_currency_code(code):
    mapping = {
        "usd": "USD",
        "eur": "EUR",
        "rub": "RUB",
        "uzs": "UZS",
        "kzt": "KZT",
        "gbp": "GBP",
        "cny": "CNY",
        "jpy": "JPY",
        "try": "TRY",
        "aed": "AED",
    }
    return mapping.get(code)


@router.message(
    F.text.in_(
        [texts["uz"]["currency"], texts["ru"]["currency"], texts["en"]["currency"]]
    )
)
async def currency_entry(msg: Message, state: FSMContext):
    lang = user_lang.get(msg.from_user.id, "uz")
    await msg.answer(
        texts[lang]["choose_from_currency"], reply_markup=currency_buttons()
    )
    await state.set_state(CurrencyStates.from_currency)


@router.message(CurrencyStates.from_currency)
async def choose_from_currency(msg: Message, state: FSMContext):
    code = msg.text.split()[0].lower()
    from_cur = map_currency_code(code)
    lang = user_lang.get(msg.from_user.id, "uz")

    if not from_cur:
        await msg.answer(texts[lang]["invalid_currency"])
        return

    await state.update_data(from_currency=from_cur)
    await msg.answer(
        texts[lang]["choose_to_currency"], reply_markup=currency_buttons(exclude=code)
    )
    await state.set_state(CurrencyStates.to_currency)


@router.message(CurrencyStates.to_currency)
async def choose_to_currency(msg: Message, state: FSMContext):
    code = msg.text.split()[0].lower()
    to_cur = map_currency_code(code)
    lang = user_lang.get(msg.from_user.id, "uz")

    if not to_cur:
        await msg.answer(texts[lang]["invalid_currency"])
        return

    await state.update_data(to_currency=to_cur)
    await msg.answer(texts[lang]["ask_amount"], reply_markup=back_button(lang))
    await state.set_state(CurrencyStates.amount)


@router.message(CurrencyStates.amount)
async def convert_currency(msg: Message, state: FSMContext):
    lang = user_lang.get(msg.from_user.id, "uz")
    if msg.text == texts[lang]["back"]:
        await msg.answer(texts[lang]["menu"], reply_markup=main_menu(lang))
        await state.clear()
        return

    try:
        amount = float(msg.text)
    except ValueError:
        await msg.answer(texts[lang]["invalid_amount"])
        return

    data = await state.get_data()
    from_cur = data.get("from_currency")
    to_cur = data.get("to_currency")

    if not from_cur or not to_cur:
        await msg.answer("❌ Valyuta kodlari aniqlanmadi.")
        await state.clear()
        return

    try:
        url = f"https://open.er-api.com/v6/latest/{from_cur}"
        res = requests.get(url).json()

        rate = res.get("rates", {}).get(to_cur)
        result = round(rate * amount, 2) if rate else None

        if result is None or rate is None:
            raise ValueError(f"API javobi bo‘sh: {res}")

        reply = texts[lang]["currency_result"].format(
            amount=amount,
            from_cur=from_cur,
            to_cur=to_cur,
            result=result,
            rate=round(rate, 4),
        )

        await msg.answer(reply)

    except Exception as e:
        await msg.answer(f"{texts[lang]['error']}\nXato: {str(e)}")

    await state.clear()
