from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    ReplyKeyboardMarkup,
    KeyboardButton,
)
from texts import texts


def language_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🇺🇿 Uzbek", callback_data="lang_uz")],
            [InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang_ru")],
            [InlineKeyboardButton(text="🇬🇧 English", callback_data="lang_en")],
        ]
    )


def main_menu(lang):
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text=texts[lang]["wiki"]),
                KeyboardButton(text=texts[lang]["weather"]),
            ],
            [
                KeyboardButton(text=texts[lang]["tts"]),
                KeyboardButton(text=texts[lang]["translate"]),
            ],
            [
                KeyboardButton(text=texts[lang]["currency"]),
                KeyboardButton(text=texts[lang]["profile"]),
            ],
            [
                KeyboardButton(
                    text=texts[lang]["chatgpt"]
                ),  # ✅ ChatGPT tugmasi qo‘shildi
            ],
        ],
        resize_keyboard=True,
    )


def back_button(lang):
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=texts[lang]["back"])]], resize_keyboard=True
    )


def language_buttons(exclude=None):
    langs = {
        "uzb": "uzb 🇺🇿 Uzbek tili",
        "rus": "rus 🇷🇺 Rus tili",
        "eng": "eng 🇬🇧 Ingliz tili",
        "tur": "tur 🇹🇷 Turk tili",
        "arb": "arb 🇸🇦 Arab tili",
        "fra": "fra 🇫🇷 Fransuz tili",
        "xit": "xit 🇨🇳 Xitoy tili",
        "jpn": "jpn 🇯🇵 Yapon tili",
        "deu": "deu 🇩🇪 Nemis tili",
        "kaz": "kaz 🇰🇿 Qozoq tili",
    }
    buttons = []
    for code, label in langs.items():
        if code != exclude:
            buttons.append([KeyboardButton(text=label)])
    return ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True)


def currency_buttons(exclude=None):
    currencies = {
        "usd": "usd 🇺🇸 USD",
        "eur": "eur 🇪🇺 EUR",
        "rub": "rub 🇷🇺 RUB",
        "uzs": "uzs 🇺🇿 UZS",
        "kzt": "kzt 🇰🇿 KZT",
        "gbp": "gbp 🇬🇧 GBP",
        "cny": "cny 🇨🇳 CNY",
        "jpy": "jpy 🇯🇵 JPY",
        "try": "try 🇹🇷 TRY",
        "aed": "aed 🇦🇪 AED",
    }
    buttons = []
    for code, label in currencies.items():
        if code != exclude:
            buttons.append([KeyboardButton(text=label)])
    return ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True)
