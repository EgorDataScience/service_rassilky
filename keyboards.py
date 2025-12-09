from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
kb_create = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="📁Создать файл для auto рассылки", callback_data="file")], 
         [InlineKeyboardButton(text="Отменить",callback_data="cencel")]
    ]
)
kb_create2 = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="📁Создать файл для auto рассылки", callback_data="file"), 
         InlineKeyboardButton(text="🔗Создать ссылку", callback_data="link")],
         [InlineKeyboardButton(text="Отменить",callback_data="cencel")]
    ]
)
kb_cencel = InlineKeyboardMarkup(
    inline_keyboard=[
         [InlineKeyboardButton(text="Отменить",callback_data="cencel")]
    ]
)

kb_send = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="📁Отправить файл", callback_data="file_send")], 
         [InlineKeyboardButton(text="🔗Отправить ссылку или просто ✏️текст", callback_data="link_send")],
         [InlineKeyboardButton(text="Отменить",callback_data="cencel")]
    ]
)