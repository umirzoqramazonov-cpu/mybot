import asyncio
import logging
import sys
from aiogram import Bot, Dispatcher, Router, F
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.client.default import DefaultBotProperties

# ==========================================
# SOZLAMALAR (O'zingizning ma'lumotlaringizni kiriting)
# ==========================================
BOT_TOKEN = "8596934078:AAGUip8kRUPFC-SgWDDhokzb5EXC19uQciM" # @BotFather dan olingan token
CHANNEL_ID = 4351969020  # Arizalar boradigan kanal ID si (Masalan: -100123456789)
GROUP_ID =  6542040260   # Arizalar boradigan guruh ID si (Agar faqat bitta joyga borsa, ikkalasiga bir xil ID qo'ying)

# Router va Dispatcher yaratish
router = Router()
dp = Dispatcher()
dp.include_router(router)

# ==========================================
# FSM HOLATLARI (Ma'lumot yig'ish uchun)
# ==========================================
class Form(StatesGroup):
    vacancy = State()       # Vakansiya turi
    full_name = State()     # Ism familya
    education = State()     # Ma'lumoti
    age = State()           # Yoshi
    address = State()       # Manzili
    experience = State()    # Ish tajribasi
    about_self = State()    # O'zi haqida ma'lumot
    phone_number = State()  # Telefon raqamni so'rash
    confirm = State()       # Yuborishdan oldin tasdiqlash
# KEYBOARDLAR (Tugmalar)
# ==========================================
main_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📋 Vakansiyalar")],
        [KeyboardButton(text="📰 Yangiliklar / Bo'sh ish o'rinlari"), KeyboardButton(text="📞 Aloqa")]
    ],
    resize_keyboard=True,
    input_field_placeholder="Quyidagilardan birini tanlang"
)

vacancy_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🧑🏻‍⚕️👩🏻‍⚕️ Farmatsevt"), KeyboardButton(text="🧑🏻‍💻 Skladga ishchi")],
        [KeyboardButton(text="🧑🏻‍💻 Zavxoz"), KeyboardButton(text="🧑🏻‍💻 Buxgalter")],
        [KeyboardButton(text="🔙 Bosh menyu")]
    ],
    resize_keyboard=True,
    input_field_placeholder="Vakansiyani tanlang"
)

cancel_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="❌ Bekor qilish")]
    ],
    resize_keyboard=True
)

contact_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📱 Telefon raqamni yuborish", request_contact=True)],
        [KeyboardButton(text="❌ Bekor qilish")]
    ],
    resize_keyboard=True,
    input_field_placeholder="Tugmani bosing 👇"
)

confirm_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="✅ Tasdiqlash va Yuborish")],
        [KeyboardButton(text="❌ Bekor qilish")]
    ],
    resize_keyboard=True,
    input_field_placeholder="Ma'lumotlar to'g'rimi?"
)

# ==========================================
# MATNLAR (Yangiliklar va Aloqa)
# ==========================================
NEWS_TEXT = """
<b>🏥 Grand Pharm Navoiy dorixonasi bo'sh ish o'rinlarini e'lon qiladi!</b>

📍 Hudud: Navoiy, Buxoro, Samarqand, Qashqadaryo
🧑🏻‍⚕️👩🏻‍⚕️ Erkak va Ayollar uchun
💵 Oylik: <b>4 000 000 dan 12 000 000 gacha</b>

<b>Ish haqida ma'lumotlar:</b>

<b>1️⃣ Farmatsevt (Sotuvchi)</b>
✅ Talablar: Kamida dorixonada 1 yil ishlagan bo'lishi shart! Mas'uliyatli, intizomli va jamoada ishlay oladigan bo'lish.
⏰ Ish vaqti: 07:00-16:00, 08:00-17:00, 09:00-18:00, 10:00-19:00, 11:00-20:00, 13:00-01:00, 14:00-22:00, 17:00-01:00, 18:00-01:00, 20:00-08:00.

<b>2️⃣ Skladga (ishchi xodim)</b>
✅ Talablar: Dori-darmonni tushunadigan va oldin shu sohada ishlagan ishchi xodim kerak.
⏰ Ish vaqti: 08:00 - 20:00

<b>3️⃣ Zavxoz</b>
✅ Talablar: Kompyuter funksiyalarini yaxshi tushunadigan va ustachilikni ham biladigan, ish tajribasi bor bo'lishi kerak. (Studentlar va praktikantlar olinmaydi)
⏰ Ish vaqti: 08:00 - 20:00

<b>4️⃣ Buxgalter</b>
✅ Talablar: Ish tajribasi bor, kompyuter funksiyalarini yaxshi tushunadigan va o'z ishiga mas'uliyatli bo'lish.
⏰ Ish vaqti: 08:00 - 20:00

Vakansiya to'ldirish uchun <b>"📋 Vakansiyalar"</b> tugmasini bosing!
"""

CONTACTS_TEXT = """
<b>☎️ Aloqa uchun telefon raqamlar:</b>
+998 91 803 03 03
+998 93 462 34 14
+998 90 085 27 72

<b>📌 Manzillarimiz:</b>

🔹 <b>Navoiy:</b> 
- Navoiy shahri, Guliston 3 massivi 49A-uy (Guliston 3 poliklinikasi yonida)
- Navoiy viloyati, Xatirchi tumani, Xo’jaqo’rg’on qishlog’i, 12-uy

🔹 <b>Samarqand:</b>
- Paxtachi tuman, Buston mahalla, Ilhom-baxsh ko’chasi 76-uy (Ziyodin markaziy shifoxonasi ro’parasida)
- Narpay tumani, Zirbuloq ko’chasi, 130-uy (Chakalak shifoxonasi yonida)

🔹 <b>Buxoro:</b>
- Gijduvon tumani, Sharq ko’chasi 182-uy (G’ishti raddom)

🔹 <b>Qashqadaryo:</b>
- Muborak tumani Istiqlol MFY Tibbiyot ko’chasi 11-uy (Muborak tibbiyot birlashmasi yonida)
"""

# ==========================================
# HANDLERLAR (Buyruqlar va xabarlarga javoblar)
# ==========================================

@router.message(CommandStart())
async def command_start_handler(message: Message, state: FSMContext) -> None:
    """Start buyrug'iga javob qaytaradi va holatni tozalaydi"""
    await state.clear()
    await message.answer(
        "Assalomu aleykum Grand Pharm Navoiy rasmiy botiga xush kelibsiz!\n\n"
        "Quyidagi menyudan o'zingizga kerakli bo'limni tanlang 👇",
        reply_markup=main_menu
    )

@router.message(F.text == "📰 Yangiliklar / Bo'sh ish o'rinlari")
async def news_handler(message: Message) -> None:
    """Yangiliklar tugmasi bosilganda"""
    await message.answer(NEWS_TEXT, reply_markup=main_menu)

@router.message(F.text == "📞 Aloqa")
async def contacts_handler(message: Message) -> None:
    """Aloqa tugmasi bosilganda"""
    await message.answer(CONTACTS_TEXT, reply_markup=main_menu)

@router.message(F.text == "🔙 Bosh menyu")
@router.message(F.text == "❌ Bekor qilish")
async def cancel_handler(message: Message, state: FSMContext) -> None:
    """Jarayonni bekor qilish yoki orqaga qaytish"""
    await state.clear()
    await message.answer("Bosh menyuga qaytdingiz.", reply_markup=main_menu)

@router.message(F.text == "📋 Vakansiyalar")
async def vacancies_handler(message: Message) -> None:
    """Vakansiyalar tugmasi bosilganda"""
    await message.answer(
        "Qaysi yo'nalish bo'yicha ishga topshirmoqchisiz?\nIltimos, tanlang:",
        reply_markup=vacancy_menu
    )

@router.message(F.text.in_({"🧑🏻‍⚕️👩🏻‍⚕️ Farmatsevt", "🧑🏻‍💻 Skladga ishchi", "🧑🏻‍💻 Zavxoz", "🧑🏻‍💻 Buxgalter"}))
async def process_vacancy_selection(message: Message, state: FSMContext) -> None:
    """Vakansiya tanlanganda ariza to'ldirishni boshlash"""
    # Tanlangan vakansiyani saqlab qo'yamiz
    await state.update_data(vacancy=message.text)
    # Keyingi holatga o'tamiz (Ism so'rash)
    await state.set_state(Form.full_name)
    await message.answer(
        "📝 Ajoyib! Ariza to'ldirishni boshlaymiz.\n\n"
        "To'liq Ism va Familiyangizni kiriting:",
        reply_markup=cancel_menu
    )

@router.message(Form.full_name)
async def process_full_name(message: Message, state: FSMContext) -> None:
    await state.update_data(full_name=message.text)
    await state.set_state(Form.education)
    await message.answer("🎓 Ma'lumotingiz qanday? (Oliy / O'rta maxsus / Tugallanmagan):")

@router.message(Form.education)
async def process_education(message: Message, state: FSMContext) -> None:
    await state.update_data(education=message.text)
    await state.set_state(Form.age)
    await message.answer("📅 Yoshingizni kiriting (Faqat raqam bilan, masalan: 25):")

@router.message(Form.age)
async def process_age(message: Message, state: FSMContext) -> None:
    # Kiritilgan yosh raqam ekanligini tekshiramiz (Validatsiya)
    if not message.text.isdigit():
        await message.answer("⚠️ Iltimos, yoshingizni faqat raqamlar bilan kiriting (Masalan: 25):")
        return
        
    await state.update_data(age=message.text)
    await state.set_state(Form.address)
    await message.answer("📍 Manzilingizni kiriting (Viloyat, tuman, manzil):")

@router.message(Form.address)
async def process_address(message: Message, state: FSMContext) -> None:
    await state.update_data(address=message.text)
    await state.set_state(Form.experience)
    await message.answer("💼 Qancha ish tajribasiga egasiz? Qayerlarda ishlagansiz?")

@router.message(Form.experience)
async def process_experience(message: Message, state: FSMContext) -> None:
    await state.update_data(experience=message.text)
    await state.set_state(Form.about_self)
    await message.answer("✍️ O'zingiz haqingizda qo'shimcha ma'lumot kiriting:")

@router.message(Form.about_self)
async def process_about_self(message: Message, state: FSMContext) -> None:
    await state.update_data(about_self=message.text)
    await state.set_state(Form.phone_number)
    await message.answer(
        "📱 Siz bilan bog'lanishimiz uchun pastdagi tugmani bosib telefon raqamingizni yuboring:",
        reply_markup=contact_menu
    )

@router.message(Form.phone_number)
async def process_phone_number(message: Message, state: FSMContext) -> None:
    # Raqamni maxsus tugma orqali (contact) yoki matn orqali olish
    phone = message.contact.phone_number if message.contact else message.text
    await state.update_data(phone_number=phone)
    
    # Barcha ma'lumotlarni yig'ish va tasdiqlashga o'tish
    data = await state.get_data()
    await state.set_state(Form.confirm)
    
    summary_text = (
        f"📋 <b>Arizangizni tekshiring:</b>\n\n"
        f"📌 <b>Vakansiya:</b> {data['vacancy']}\n"
        f"👤 <b>F.I.Sh:</b> {data['full_name']}\n"
        f"🎓 <b>Ma'lumoti:</b> {data['education']}\n"
        f"📅 <b>Yoshi:</b> {data['age']}\n"
        f"📍 <b>Manzili:</b> {data['address']}\n"
        f"💼 <b>Ish tajribasi:</b> {data['experience']}\n"
        f"✍️ <b>Qo'shimcha:</b> {data['about_self']}\n"
        f"📱 <b>Telefon:</b> {data['phone_number']}\n\n"
        f"<i>Barcha ma'lumotlar to'g'rimi? Yuborishni tasdiqlaysizmi?</i>"
    )
    await message.answer(summary_text, reply_markup=confirm_menu)

@router.message(Form.confirm, F.text == "✅ Tasdiqlash va Yuborish")
async def send_application(message: Message, state: FSMContext, bot: Bot) -> None:
    data = await state.get_data()
    
    # Adminlar/Kanal/Guruh uchun xabar matni
    application_text = (
        f"📩 <b>YANGI ARIZA KELIB TUSHDI!</b>\n\n"
        f"📌 <b>Vakansiya:</b> {data['vacancy']}\n"
        f"👤 <b>F.I.Sh:</b> {data['full_name']}\n"
        f"🎓 <b>Ma'lumoti:</b> {data['education']}\n"
        f"📅 <b>Yoshi:</b> {data['age']}\n"
        f"📍 <b>Manzili:</b> {data['address']}\n"
        f"💼 <b>Ish tajribasi:</b> {data['experience']}\n"
        f"✍️ <b>Qo'shimcha:</b> {data['about_self']}\n"
        f"📱 <b>Telefon raqam:</b> {data['phone_number']}\n\n"
        f"🔗 <b>Telegram profil:</b> @{message.from_user.username if message.from_user.username else 'Yashirin'} "
        f"(ID: {message.from_user.id})"
    )

    try:
        # Kanalga yuborish
        await bot.send_message(chat_id=CHANNEL_ID, text=application_text)
        
        # Guruhga yuborish (Agar kanal bilan bir xil bo'lmasa yuboradi)
        if str(CHANNEL_ID) != str(GROUP_ID):
            await bot.send_message(chat_id=GROUP_ID, text=application_text)
            
        await message.answer(
            "✅ <b>Arizangiz muvaffaqiyatli yuborildi!</b> 🎉\n\n"
            "HR bo'limimiz ma'lumotlaringizni o'rganib chiqib, tez orada siz bilan bog'lanishadi.",
            reply_markup=main_menu
        )
    except Exception as e:
        logging.error(f"Xatolik yuz berdi: {e}")
        await message.answer(
            "⚠️ <b>Tizimda xatolik!</b>\n"
            "Bot kanalga yoki guruhga to'g'ri ulanmagan ko'rinadi. Iltimos botni kanalga/guruhga qo'shib, unga 'Admin' huquqini bering.",
            reply_markup=main_menu
        )

    # Holatni tozalash
    await state.clear()

# ==========================================
# ASOSIY ISHGA TUSHIRISH FUNKSIYASI
# ==========================================
async def main() -> None:
    # Bot obyektini yaratish
    bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    
    # Botni ishga tushirish xabari (log)
    logging.info("Bot ishga tushdi...")
    
    # Eski update'larni o'tkazib yuborish va botni eshitish rejimiga o'tkazish
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    # Loglarni ekranga chiqarishni sozlash
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    
    # Asyncio orqali main funksiyani ishga tushirish
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logging.info("Bot to'xtatildi!")
