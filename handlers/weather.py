import requests
from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from config import user_lang
from texts import texts
from keyboards import back_button, main_menu

router = Router()


class WeatherStates(StatesGroup):
    waiting_for_city = State()


def get_coordinates(city):
    url = f"https://geocode.maps.co/search?q={city}"
    response = requests.get(url)
    data = response.json()
    if data:
        lat = data[0]["lat"]
        lon = data[0]["lon"]
        return float(lat), float(lon)
    return None, None


def get_weather(lat, lon):
    url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
    response = requests.get(url)
    data = response.json()
    if "current_weather" in data:
        return data["current_weather"]
    return None


def format_weather(data, lang):
    temp = data["temperature"]
    wind = data["windspeed"]
    code = data["weathercode"]

    # Qo‘shimcha: osmon holati matni
    conditions = {
        0: "Ochiq osmon",
        1: "Qisman quyoshli",
        2: "Bulutli",
        3: "Qalin bulutlar",
        45: "Tuman",
        48: "Tuman",
        51: "Yengil yomg‘ir",
        61: "Yomg‘ir",
        71: "Qor",
        80: "Yomg‘ir",
        95: "Momaqaldiroq",
    }

    icons = {
        0: "☀️",
        1: "🌤️",
        2: "⛅",
        3: "☁️",
        45: "🌫️",
        48: "🌫️",
        51: "🌦️",
        61: "🌧️",
        71: "❄️",
        80: "🌧️",
        95: "⛈️",
    }

    emoji = icons.get(code, "🌡️")
    status = conditions.get(code, "Noma’lum")

    # Qo‘shimcha: UV, namlik, ko‘rinish (agar mavjud bo‘lsa)
    humidity = data.get("relative_humidity", "N/A")
    visibility = data.get("visibility", "N/A")
    uv = data.get("uv_index", "N/A")

    texts_map = {
        "uz": f"{emoji} Osmon holati: {status}\n🌡️ Harorat: {temp}°C\n💨 Shamol: {wind} km/soat\n💧 Namlik: {humidity}%\n🔆 UV: {uv}\n👁️ Ko‘rinish: {visibility} km",
        "ru": f"{emoji} Состояние неба: {status}\n🌡️ Температура: {temp}°C\n💨 Ветер: {wind} км/ч\n💧 Влажность: {humidity}%\n🔆 УФ: {uv}\n👁️ Видимость: {visibility} км",
        "en": f"{emoji} Sky: {status}\n🌡️ Temperature: {temp}°C\n💨 Wind: {wind} km/h\n💧 Humidity: {humidity}%\n🔆 UV: {uv}\n👁️ Visibility: {visibility} km",
    }

    return texts_map.get(lang, texts_map["uz"])


@router.message(
    F.text.in_([texts["uz"]["weather"], texts["ru"]["weather"], texts["en"]["weather"]])
)
async def weather_entry(msg: Message, state: FSMContext):
    lang = user_lang.get(msg.from_user.id, "uz")
    await msg.answer(texts[lang]["ask_weather"], reply_markup=back_button(lang))
    await state.set_state(WeatherStates.waiting_for_city)


@router.message(WeatherStates.waiting_for_city)
async def weather_search(msg: Message, state: FSMContext):
    lang = user_lang.get(msg.from_user.id, "uz")
    if msg.text == texts[lang]["back"]:
        await msg.answer(texts[lang]["menu"], reply_markup=main_menu(lang))
        await state.clear()
        return

    lat, lon = get_coordinates(msg.text)
    if lat is None or lon is None:
        await msg.answer("❌ Shahar topilmadi.")
        return

    weather_data = get_weather(lat, lon)
    if not weather_data:
        await msg.answer("❌ Ob-havo ma'lumotlari topilmadi.")
        return

    reply = format_weather(weather_data, lang)
    await msg.answer(reply)
