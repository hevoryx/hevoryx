import telebot
import requests
import json
from telebot import types

# Bot token
API_TOKEN = '8294809547:AAHmh72w4udaEwe0yv-TN20RyHZaOnms3rA'
bot = telebot.TeleBot(API_TOKEN)

# Admin chat ID
ADMIN_CHAT_ID = '7603149585'

# Havo ma'lumoti API (OpenWeatherMap yoki boshqa)
WEATHER_API_KEY = 'fc879e421e7f59e1661fc7827079dc4b'
WEATHER_URL = 'http://api.openweathermap.org/data/2.5/weather'

# O'zbekiston viloyatlari va Qoraqalpog'iston tumanlari
regions = {
    "Toshkent": {"lat": 41.2995, "lon": 69.2401},
    "Samarqand": {"lat": 39.6270, "lon": 66.9740},
    "Buxoro": {"lat": 39.7680, "lon": 64.4556},
    "Xorazm": {"lat": 41.3565, "lon": 60.8567},
    "Navoiy": {"lat": 40.1039, "lon": 65.3688},
    "Qashqadaryo": {"lat": 38.8986, "lon": 65.9216},
    "Surxondaryo": {"lat": 37.9409, "lon": 67.5709},
    "Jizzax": {"lat": 40.1158, "lon": 67.8422},
    "Sirdaryo": {"lat": 40.8317, "lon": 68.6612},
    "Farg'ona": {"lat": 40.3792, "lon": 71.7865},
    "Andijon": {"lat": 40.7821, "lon": 72.3442},
    "Namangan": {"lat": 40.9950, "lon": 71.6376},
    "Qoraqalpog'iston Respublikasi": {"lat": 43.7683, "lon": 59.0214}
}

# Qoraqalpog'iston tumanlari
qoraqalpoq_districts = {
    "Nukus": {"lat": 42.4531, "lon": 59.6103},
    "Amudaryo": {"lat": 42.1500, "lon": 60.1000},
    "Beruniy": {"lat": 41.6911, "lon": 60.7528},
    "Chimboy": {"lat": 42.9333, "lon": 59.7833},
    "Ellikqal'a": {"lat": 42.4833, "lon": 62.1833},
    "Kegayli": {"lat": 42.7767, "lon": 59.6078},
    "Mo'ynoq": {"lat": 43.7683, "lon": 59.0214},
    "Nukus tumani": {"lat": 42.4531, "lon": 59.6103},
    "Qonliko'l": {"lat": 43.0333, "lon": 58.8500},
    "Qo'ng'irot": {"lat": 43.0500, "lon": 58.9000},
    "Shumanay": {"lat": 42.7167, "lon": 58.0667},
    "Taxtako'pir": {"lat": 43.2000, "lon": 60.0000},
    "To'rtko'l": {"lat": 41.5500, "lon": 61.0000},
    "Xo'jayli": {"lat": 42.4000, "lon": 59.4500}
}

# Havo ma'lumotini olish
def get_weather(lat, lon):
    try:
        params = {
            'lat': lat,
            'lon': lon,
            'appid': WEATHER_API_KEY,
            'units': 'metric',
            'lang': 'uz'
        }
        response = requests.get(WEATHER_URL, params=params)
        data = response.json()
        
        if data['cod'] == 200:
            weather_info = {
                'harorat': data['main']['temp'],
                'his': data['main']['feels_like'],
                'namlik': data['main']['humidity'],
                'bosim': data['main']['pressure'],
                'shamol': data['wind']['speed'],
                'tavsif': data['weather'][0]['description'],
                'asosiy': data['weather'][0]['main']
            }
            return weather_info
        else:
            return None
    except:
        return None

# Start komandasi
@bot.message_handler(commands=['start'])
def send_welcome(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn_location = types.KeyboardButton("📍 Location yuborish", request_location=True)
    btn_regions = types.KeyboardButton("📌 Viloyatlar ro'yxati")
    btn_qoraqalpoq = types.KeyboardButton("📌 Qoraqalpog'iston tumanlari")
    markup.add(btn_location, btn_regions, btn_qoraqalpoq)
    
    bot.send_message(
        message.chat.id,
        "Assalomu alaykum! Ob-havo ma'lumotlari botiga xush kelibsiz.\n\n"
        "📍 Location yuborish - o'zingiz joylashgan joy ob-havosi\n"
        "📌 Viloyatlar ro'yxati - O'zbekiston viloyatlari\n"
        "📌 Qoraqalpog'iston tumanlari - Qoraqalpog'iston tumanlari",
        reply_markup=markup
    )

# Location qabul qilish
@bot.message_handler(content_types=['location'])
def handle_location(message):
    if message.location:
        lat = message.location.latitude
        lon = message.location.longitude
        
        # Adminga location yuborish
        bot.send_location(ADMIN_CHAT_ID, lat, lon)
        bot.send_message(
            ADMIN_CHAT_ID,
            f"📌 Yangi location!\n"
            f"User ID: {message.from_user.id}\n"
            f"Ism: {message.from_user.first_name}\n"
            f"Username: @{message.from_user.username}\n"
            f"Koordinatalar: {lat}, {lon}"
        )
        
        # Havo ma'lumoti
        weather = get_weather(lat, lon)
        if weather:
            response = f"🌤️ Joyingizdagi ob-havo:\n\n"
            response += f"🌡️ Harorat: {weather['harorat']}°C\n"
            response += f"🤔 Hissiyot: {weather['his']}°C\n"
            response += f"💧 Namlik: {weather['namlik']}%\n"
            response += f"📊 Bosim: {weather['bosim']} hPa\n"
            response += f"💨 Shamol: {weather['shamol']} m/s\n"
            response += f"☁️ Holat: {weather['tavsif'].capitalize()}"
        else:
            response = "⚠️ Ob-havo ma'lumotini olishda xatolik."
        
        bot.send_message(message.chat.id, response)
    else:
        bot.send_message(message.chat.id, "📍 Location yuborilmadi.")

# Matnli xabarlarni qayta ishlash
@bot.message_handler(func=lambda message: True)
def handle_text(message):
    text = message.text
    
    # Viloyatlar ro'yxati
    if text == "📌 Viloyatlar ro'yxati":
        markup = types.InlineKeyboardMarkup()
        for region in regions:
            btn = types.InlineKeyboardButton(region, callback_data=f"region_{region}")
            markup.add(btn)
        bot.send_message(message.chat.id, "Viloyatni tanlang:", reply_markup=markup)
    
    # Qoraqalpog'iston tumanlari
    elif text == "📌 Qoraqalpog'iston tumanlari":
        markup = types.InlineKeyboardMarkup()
        for district in qoraqalpoq_districts:
            btn = types.InlineKeyboardButton(district, callback_data=f"district_{district}")
            markup.add(btn)
        bot.send_message(message.chat.id, "Tumanni tanlang:", reply_markup=markup)
    
    elif text == "📍 Location yuborish":
        bot.send_message(
            message.chat.id,
            "📍 Location yuborish uchun pastdagi tugmani bosing yoki o'zingiz jo'nating.",
            reply_markup=types.ReplyKeyboardRemove()
        )

# Callback query handler
@bot.callback_query_handler(func=lambda call: True)
def callback_handler(call):
    if call.data.startswith("region_"):
        region_name = call.data.replace("region_", "")
        region_data = regions.get(region_name)
        
        if region_data:
            weather = get_weather(region_data['lat'], region_data['lon'])
            if weather:
                response = f"🌤️ {region_name} ob-havosi:\n\n"
                response += f"🌡️ Harorat: {weather['harorat']}°C\n"
                response += f"🤔 Hissiyot: {weather['his']}°C\n"
                response += f"💧 Namlik: {weather['namlik']}%\n"
                response += f"📊 Bosim: {weather['bosim']} hPa\n"
                response += f"💨 Shamol: {weather['shamol']} m/s\n"
                response += f"☁️ Holat: {weather['tavsif'].capitalize()}"
            else:
                response = f"⚠️ {region_name} uchun ob-havo ma'lumotini olishda xatolik."
            
            bot.answer_callback_query(call.id)
            bot.send_message(call.message.chat.id, response)
    
    elif call.data.startswith("district_"):
        district_name = call.data.replace("district_", "")
        district_data = qoraqalpoq_districts.get(district_name)
        
        if district_data:
            weather = get_weather(district_data['lat'], district_data['lon'])
            if weather:
                response = f"🌤️ {district_name} ob-havosi:\n\n"
                response += f"🌡️ Harorat: {weather['harorat']}°C\n"
                response += f"🤔 Hissiyot: {weather['his']}°C\n"
                response += f"💧 Namlik: {weather['namlik']}%\n"
                response += f"📊 Bosim: {weather['bosim']} hPa\n"
                response += f"💨 Shamol: {weather['shamol']} m/s\n"
                response += f"☁️ Holat: {weather['tavsif'].capitalize()}"
            else:
                response = f"⚠️ {district_name} uchun ob-havo ma'lumotini olishda xatolik."
            
            bot.answer_callback_query(call.id)
            bot.send_message(call.message.chat.id, response)

# Botni ishga tushirish
if __name__ == '__main__':
    print("Bot ishga tushdi...")
    bot.polling(none_stop=True)