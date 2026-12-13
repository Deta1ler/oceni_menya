from aiogram import Router, F
from aiogram.filters import Command, CommandStart, CommandObject
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.filters.state import StateFilter
from aiogram import Bot
from .request import PhotosTable



from aiogram.types import (ReplyKeyboardMarkup,
                           InlineKeyboardButton,
                           InlineKeyboardMarkup,
                           KeyboardButton)

from aiogram.types import InputMediaPhoto
from aiogram.types import BufferedInputFile



router = Router()

@router.message(CommandStart())
async def cmd_start(message: Message):
    kb = [
        [
            KeyboardButton(text="Согласен"),
            KeyboardButton(text="Не согласен"),
        ],
    ]
    keyboard = ReplyKeyboardMarkup(
        keyboard=kb,
        resize_keyboard=True,
        input_field_placeholder="Фото сюда",
    )
    await message.answer(
        text=(
            f"Привет, {message.from_user.first_name}! Это телеграм бот "
            "'Оцени меня, Полтава'. У вас есть уникальная возможность понять, "
            "насколько вы нравитесь жителям нашего города. Предоставьте нам свое фото, "
            "и люди сами все скажут"
        ),
        reply_markup=keyboard,
    )


@router.message(F.text == "Согласен")
async def get_table(message: Message, request: PhotosTable) -> None:
    print("1")
    await request.create_table("candidates", seed_count=100)
    await message.answer("Таблица создана и заполнена")



@router.message(Command("letsgo"))
async def cmd_letsgo(message: Message, request: PhotosTable) -> None:
    pair = await request.get_pair("candidates", offset=0)

    if len(pair) < 2:
        await message.answer("В базе не хватает записей для пары фото.")
        return

    media = [
        InputMediaPhoto(
            media=BufferedInputFile(row["photo"], filename=f"{row['user_id']}.png"),
            caption=f"ID: {row['user_id']}" if idx == 0 else None,
        )
        for idx, row in enumerate(pair)
    ]

    await message.answer_media_group(media=media)