from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo, ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
import config
from database import AsyncSessionLocal
from models import User
from sqlalchemy.future import select

tg_bot = Bot(token=config.BOT_TOKEN)
dp = Dispatcher()

@dp.message(CommandStart())
async def start_handler(message: types.Message):
    # Register or update user in database
    user = message.from_user
    async with AsyncSessionLocal() as db:
        stmt = select(User).where(User.telegram_id == user.id)
        result = await db.execute(stmt)
        db_user = result.scalars().first()
        
        has_phone = False
        if not db_user:
            new_user = User(
                telegram_id=user.id,
                username=user.username,
                first_name=user.first_name
            )
            db.add(new_user)
            await db.commit()
        else:
            if db_user.username != user.username or db_user.first_name != user.first_name:
                db_user.username = user.username
                db_user.first_name = user.first_name
                await db.commit()
            if db_user.phone_number:
                has_phone = True

    if has_phone:
        # Create WebApp button
        webapp = WebAppInfo(url=config.WEBAPP_URL)
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🧠 O'yinni Boshlash", web_app=webapp)]
        ])
        
        await message.answer(
            "Assalomu alaykum! Aql charxlovchi o'yinlar platformasiga xush kelibsiz.\n\nPastdagi tugmani bosib WebApp orqali o'yinlarni boshlashingiz mumkin:",
            reply_markup=keyboard
        )
    else:
        keyboard = ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text="📞 Telefon raqamni yuborish", request_contact=True)]],
            resize_keyboard=True,
            one_time_keyboard=True
        )
        await message.answer(
            "Ro'yxatdan o'ting va keyin o'yinni boshlasangiz bo'ladi.\nIltimos, telefon raqamingizni yuboring:",
            reply_markup=keyboard
        )

@dp.message(F.contact)
async def contact_handler(message: types.Message):
    contact = message.contact
    user = message.from_user
    phone_number = contact.phone_number
    
    async with AsyncSessionLocal() as db:
        stmt = select(User).where(User.telegram_id == user.id)
        result = await db.execute(stmt)
        db_user = result.scalars().first()
        
        if not db_user:
            new_user = User(
                telegram_id=user.id,
                username=user.username,
                first_name=user.first_name,
                phone_number=phone_number
            )
            db.add(new_user)
        else:
            db_user.phone_number = phone_number
            db_user.username = user.username
            db_user.first_name = user.first_name
        await db.commit()

    webapp = WebAppInfo(url=config.WEBAPP_URL)
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🧠 O'yinni Boshlash", web_app=webapp)]
    ])
    
    await message.answer(
        "Ro'yxatdan o'tdingiz, endi o'yinni boshlashingiz mumkin!",
        reply_markup=keyboard
    )

@dp.message()
async def echo_handler(message: types.Message):
    await message.answer("Buyruqni tushunmadim. /start ni bosing.")

async def start_bot():
    await tg_bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(tg_bot)

async def stop_bot():
    await dp.stop_polling()
