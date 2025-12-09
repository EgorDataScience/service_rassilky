from aiogram import Bot, Dispatcher,types,F
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from aiogram.filters import Command
from aiogram.types import FSInputFile
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
from datetime import datetime,timedelta
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
import asyncio
import config
import states
import keyboards
from func import *
import secrets
bot = Bot(token=config.token)
dp = Dispatcher()
apscheduler = AsyncIOScheduler(timezone="Europe/Moscow")


#СТАТИСТИКА
@dp.message(Command("stat"))
async def stat(message:types.Message,state:FSMContext):
    id = message.from_user.id
    if not admin(config.admins, id):
        await message.answer(
        "❌Нет прав на эту команду!"
    )
        return
    users_ok = await asyncio.to_thread(get_users,"okey")
    if users_ok:
        num_ok = 0
        for user_ok in users_ok:
            num_ok +=1
    users_skip = await asyncio.to_thread(get_users,"skip")
    num_skip = 0
    if users_skip:
        for user_skip in users_skip:
            num_skip +=1
    num_all = num_skip+num_ok
    files = await asyncio.to_thread(get_id_files)
    num_files = 0
    if files:
        for file in files:
            num_files +=1
    text = f"""
<b>📊СТАТИСТИКА:</b>
<i>Всего пользователей:</i> {num_all}
<i>Активных:</i> {num_ok}
<i>В ЧС:</i> {num_skip}

<i>📁Всего файлов для рассылки:</i> {num_files}
"""
    await message.answer(text,
                         parse_mode='HTML')

    


#УДАЛЕНИЕ ФАЙЛА ИЗ РАССЫЛКИ
@dp.message(Command("delete"))
async def delete(message:types.Message, state:FSMContext):
    id = message.from_user.id
    if not admin(config.admins, id):
        await message.answer(
        "❌Нет прав на эту команду!"
    )
        return
    files = await asyncio.to_thread(get_id_files)
    await message.answer("<b>Файлы для auto рассылки:</b>",
                         parse_mode='HTML')
    text = f""
    for file in files:
        idf,file_id,file_name,file_info = file
        text += f"""
<i>⚙️Уникальный id:</i>  {idf}
<i>Имя фала:</i> {file_name}
"""
    await message.answer(text,
                         parse_mode='HTML')
    await message.answer("<i>Напиши id одного файла для удаления</i>",
                         parse_mode='HTML',
                         reply_markup=keyboards.kb_cencel)
    await state.set_state(states.stateW.waiting_id_delete)
@dp.message(states.stateW.waiting_id_delete)
async def id_delete(message:types.Message,state:FSMContext):
    idf = message.text.strip()
    isDelete = await asyncio.to_thread(delete_file,idf)
    isDeleteUser = await asyncio.to_thread(delete_file_user,idf)
    if not isDelete:
        await message.answer("Произошла ошибка\nВведи id заново",
                             reply_markup=keyboards.kb_cencel)
        return
    await message.answer(f"💣<i>Файл с id:{idf} удален</i>",
                         parse_mode='HTML')
    await state.clear()


#ПРОСМОТР ВСЕХ ФАЙЛОВ ДЛЯ РАССЫЛКИ
@dp.message(Command("check"))
async def check(message:types.Message):
    id = message.from_user.id
    if not admin(config.admins, id):
        await message.answer(
        "❌Нет прав на эту команду!"
    )
        return
    files = await asyncio.to_thread(get_id_files)
    await message.answer("<b>Файлы для auto рассылки:</b>",
                         parse_mode='HTML')
    text = f""
    num = 0
    for file in files:
        idf,file_id,file_name,file_info = file
        text += f"""
<i>⚙️Уникальный id:</i>  {idf}
<i>🔑Уникальный Tg_id:</i>  {file_id}
<i>Имя файла:</i> {file_name}
<i>Информация о файле</i>  {file_info}
"""
        num +=1
    await message.answer(text,
                         parse_mode='HTML')
    await message.answer(f"<i>Всего файлов {num}</i>",
                         parse_mode='HTML')


#РАБОТА С ПАРАМЕТРАМИ РАССЫЛКИ
@dp.message(Command("change_time"))
async def change_time(message:types.Message,state:FSMContext):
    id = message.from_user.id
    if not admin(config.admins, id):
        await message.answer(
        "❌Нет прав на эту команду!"
    )
        return
    await message.answer("<i>✏️Введи новое время рассылки в таком формате</i>",
                         parse_mode='HTML',
                         reply_markup=keyboards.kb_cencel)
    await message.answer("20:00")
    await message.answer("05:25")
    await message.answer("09:30")
    await state.set_state(states.stateW.waiting_new_time)
@dp.message(states.stateW.waiting_new_time)
async def new_time(message:types.Message,state:FSMContext):
    time = message.text
    new = time.split(":")
    if len(new) != 2:
        message.answer("❌НЕКОРЕКТНОЕ ВРЕМЯ, ВВЕДИ ЗАНОВО")
        return
    houre = new[0]
    minute = new[1]
    apscheduler.remove_job("dailyId")
    apscheduler.add_job(daily_massage,
                        CronTrigger(hour=houre,minute=minute),
                        id="dailyId")
    await message.answer(f"⌛️Время auto рассылки изменено на <b>{houre}:{minute}</b>\nПри перезапуске бота оно будет уставновлено <i>на 19:00 по умолчания</i>",
                         parse_mode='HTML')
    await state.clear()
@dp.message(Command("pause"))
async def pause(message:types.Message):
    id = message.from_user.id
    if not admin(config.admins, id):
        await message.answer(
        "❌Нет прав на эту команду!"
    )
        return
    apscheduler.pause_job("dailyId")
    await message.answer("⌛️Рассылка поставлена на паузу")
@dp.message(Command("resume"))
async def pause(message:types.Message):
    id = message.from_user.id
    if not admin(config.admins, id):
        await message.answer(
        "❌Нет прав на эту команду!"
    )
        return
    apscheduler.resume_job("dailyId")
    await message.answer("⌛️Рассылка началась")


@dp.message(Command("commands"))
async def commands(message:types.Message):
    id = message.from_user.id
    if not admin(config.admins, id):
        await message.answer(
        "❌Нет прав на эту команду!"
    )
        return
    await message.answer(config.commands,
                         parse_mode='HTML')

#РУЧНАЯ РАССЫЛКА
@dp.message(Command("hand_send"))
async def hand_send(message:types.Message,state:FSMContext):
    await message.answer("<i>Выбери</i>",
                         parse_mode='HTML',
                         reply_markup=keyboards.kb_send)
    


#РУЧНАЯ РАССЫЛКА text/link
@dp.callback_query(F.data == "link_send")
async def hand_text(callback:CallbackQuery,state:FSMContext):
    await callback.message.answer("<i>✏️Введи ссылку/сообщение для рассылки\nОтправь в этот чат\nОно автоматически разошлется пользоватлям</i>",
                            parse_mode='HTML',
                            reply_markup=keyboards.kb_cencel)
    await state.set_state(states.stateW.waiting_text_hand)
@dp.message(states.stateW.waiting_text_hand)
async def text_wait_hand(message:types.Message,state:FSMContext):
    users = await asyncio.to_thread(get_users,"okey")
    num = 0
    if users is None:
        await bot.send_message(chat_id=config.admin,text="<i>❌Нет пользователей для рассылки</i>",
                               parse_mode='HTML')
        await state.clear()
        return
    for user in users:
        user = user[0]
        await bot.send_message(chat_id=user,
                               text=f"{message.text}",
                               parse_mode='HTML')
        num +=1
        await message.answer(f"📬Сообщение отправлено для {user}")
        await asyncio.sleep(5)
    await message.answer(f"<i>💌Рассылка сообщения:\n[{message.text}]\n\nДля {num} пользователей закончена</i>",
                         parse_mode='HTML')
    await state.clear()


#РУЧНАЯ РАССЫЛКА file
@dp.callback_query(F.data == "file_send")
async def hand_file(callback:CallbackQuery,state:FSMContext):
    await callback.message.answer("<i>📩Отправь файл</i>",
                            parse_mode='HTML',
                            reply_markup=keyboards.kb_cencel)
    await state.set_state(states.stateW.waiting_file_hand)
    await callback.answer()
@dp.message(states.stateW.waiting_file_hand)
async def new_fileH(message: types.Message, state: FSMContext):
    file_id = message.document.file_id
    await state.update_data(file_id = file_id)
    await state.set_state(states.stateW.waiting_name_file_hand)
    await message.answer(
        "📩Введи <b>имя</b> для файла",
        parse_mode='HTML',
        reply_markup=keyboards.kb_cencel
    )
@dp.message(states.stateW.waiting_name_file_hand)
async def nameFileH(message: types.Message, state: FSMContext):
    name_file = message.text
    await state.update_data(name_file=name_file)
    await state.set_state(states.stateW.waiting_info_file_hand)
    await message.answer(
        "📩Введи <b>описание</b> для файла, которое будет читать пользователь",
        parse_mode='HTML',
        reply_markup=keyboards.kb_cencel
    )
@dp.message(states.stateW.waiting_info_file_hand)
async def infoFileH(message: types.Message, state: FSMContext):
    info_file = message.text
    await state.update_data(info_file=info_file)
    data = await state.get_data()
    users = await asyncio.to_thread(get_users,"okey")
    if users is None:
        await bot.send_message(chat_id=config.admin,text="<i>❌Нет пользователей для рассылки</i>",
                               parse_mode='HTML')
        await state.clear()
        return
    num = 0
    for user in users:
        user = user[0]
        num +=1
        await bot.send_document(chat_id=user,document=data['file_id'],caption=f"""
<b>{data['name_file']}</b>\n\n<i>{data['info_file']}</i>
""",
parse_mode='HTML')
        await message.answer(f"📬Файл отправлен для {user}")
        await asyncio.sleep(5)
    await message.answer(f"💌Рассылка файла {data['name_file']} завершена для {num} пользователей \n/commands")
    await state.clear()


#f РАССЫЛКИ
async def daily_massage():
    users = await asyncio.to_thread(get_users,"okey")
    if users is None:
        await bot.send_message(chat_id=config.admin,text="<i>❌Нет пользователей для рассылки</i>",
                               parse_mode='HTML')
        return
    files = await asyncio.to_thread(get_id_files)
    if files is None:
        await bot.send_message(chat_id=config.admin,text="<i>❌Нет файлов для рассылки</i>",
                               parse_mode='HTML')
        return
    lenf = len(files)
    print(lenf)
    user_i = 0
    isGet = {}
    for user in users:
        user = user[0]
        for file in files:
            id,file_id,file_name,file_info = file
            isGot = await asyncio.to_thread(is_got_file,user,id)
            if isGot:
                isGet[user_i] = True
                continue # переходим к следующему файлу
            try:
                await bot.send_document(
                    chat_id=user,
                    document=file_id,
                    caption=f"<b>{file_name}</b>\n\n<i>{file_info}</i>",
                    parse_mode='HTML'
                )
                isGet[user_i] = False
            # Отмечаем, что пользователь получил файл
                await asyncio.to_thread(got_file, user, id)
                await asyncio.sleep(5)
                break
            except Exception as e:
                await asyncio.to_thread(add_skip,user)
                print(f"❌Не удалось отправить файл {file_name} пользователю {user}: {e}\nДобавил бота в черный список")
                await bot.send_message(chat_id=config.admin,text=f"❌Не удалось отправить файл {file_name} пользователю {user}: {e}",
                                       parse_mode='HTML')
                break
        if isGet[user_i]:
            await bot.send_message(chat_id=config.admin,text=f"❗️Пользователь {user} получил уже все файлы \nВ этот раз ему ничего не отправили!")
        else:
            await bot.send_message(chat_id=config.admin,text=f"📬Пользователь {user} получил файл")
        user_i += 1
        if user_i == len(users):
            await bot.send_message(chat_id=config.admin,text="<i>💌Рассылка завершена</i>",
                                       parse_mode='HTML')
            return



#РАЗАДАЧА ФАЙЛА ПО ССЫЛКЕ
@dp.message(Command("start"))
async def get_file(message:types.Message):
    user_id = message.from_user.id
    await asyncio.to_thread(new_user,user_id,"okey")
    mes = message.text.split()
    if not len(mes) > 1:
        await message.answer("<i>👋Добро пожаловать!</i>",
                             parse_mode='HTML')
        return
    code = mes[1]
    if code.startswith("get_file_"):
        code = code.replace("get_file_","")
    data = await asyncio.to_thread(get_file_link,code)
    if not data["ok"]:
        await message.answer("❌ Файл не найден, обратитесь к отправителю ссылки")
        return
    file_id = data["data"][0]
    file_name = data["data"][1]
    file_info = data["data"][2]
    id_f = data["data"][3]
    if file_id:
        await asyncio.to_thread(got_file,user_id,id_f)
        await message.answer_document(document=file_id,
                                      caption=
f"""
<b>{file_name}</b>                               
<i>{file_info}</i>
""",
                                      parse_mode='HTML')
    

#/create - ВЫЗОВ КНОПОК ДЛЯ СОЗДАНИЯ
@dp.message(Command("create"))
async def create(message: types.Message,state:FSMContext):
    id = message.from_user.id
    await state.update_data(user_id = id)
    print(id)
    if not admin(config.admins, id):
        await message.answer(
        "❌Нет прав на эту команду!"
    )
        return
    await message.answer("👀<i>Выбери что создать</i>",
                         parse_mode='HTML',
                         reply_markup=keyboards.kb_create)
    


#/cencel - ОТМЕНА ВСЕХ ДЕЙСТВИЙ
@dp.callback_query(F.data == "cencel")
async def cencel(callback:CallbackQuery,state:FSMContext):
    await state.clear()
    await callback.message.answer("❗️Все действия <b>отменены</b> \n/commands<i> - команды</i>",
                                  parse_mode='HTML')
    await callback.answer()


#ОБРАБОТКА НОВЫХ ФАЙЛОВ
@dp.callback_query(F.data == "file")
async def craete_file(callback:CallbackQuery,state: FSMContext):
    await callback.message.edit_text("📁<b>СОЗДАЕМ ФАЙЛ</b>",
                                     parse_mode='HTML',
                                     reply_markup=None)
    await state.set_state(states.stateW.waiting_file)
    sent = await callback.message.answer(
        "📁Отправь файл <i>(не удаляй его в тг, иначе он пропадет из системе)</i>",
        parse_mode='HTML',
        reply_markup=keyboards.kb_cencel
    )
    await state.update_data(message_id=sent.message_id)
    await callback.answer()
@dp.message(states.stateW.waiting_file)
async def new_file(message: types.Message, state: FSMContext):
    file_id = message.document.file_id
    isCodeCheck = True
    while isCodeCheck:
        code = secrets.token_hex(4)
        isCodeCheck = await asyncio.to_thread(isCode,code)
    link = f"https://t.me/{config.bot_name}?start=get_file_{code}"
    await state.update_data(file_id = file_id,
                            code=code,
                            link=link)
    await state.set_state(states.stateW.waiting_name_file)
    await message.answer(
        "📩Введи <b>имя</b> для файла",
        parse_mode='HTML',
        reply_markup=keyboards.kb_cencel
    )
@dp.message(states.stateW.waiting_name_file)
async def nameFile(message: types.Message, state: FSMContext):
    name_file = message.text
    await state.update_data(name_file=name_file)
    await state.set_state(states.stateW.waiting_info_file)
    await message.answer(
        "📩Введи <b>описание</b> для файла, которое будет читать пользователь",
        parse_mode='HTML',
        reply_markup=keyboards.kb_cencel
    )
@dp.message(states.stateW.waiting_info_file)
async def infoFile(message: types.Message, state: FSMContext):
    info_file = message.text
    await state.update_data(info_file=info_file)
    data = await state.get_data()
    check = await asyncio.to_thread(input_file,
                                    data['file_id'],
                                    data['name_file'],
                                    data['info_file'],
                                    data['user_id'],
                                    data['code'])
    if not check:
        await message.answer("📛<b>Ошибка в сохранении</b>, файл НЕ добавлен в базу даных",
                             parse_mode='HTML')
        await state.clear()
        return
    await message.answer(f"""
♻️Файл <b>успешно сохранен</b> в базу данных <i>[files]</i>
<b>Ссылка:</b> {data['link']}
<b>Tg_id</b>  файла: {data['file_id']}
<b>Имя</b>  файла: {data['name_file']}
<b>Иформация</b>  о файле: {data['info_file']}
<b>Tg_id</b>  создателя: {data['user_id']}
<b>Дата</b> создания: {datetime.now()}
<i>Можно продолжить создавать</i>""",
                         parse_mode='HTML',
                         reply_markup=keyboards.kb_create)
    await state.clear()
    

#КНОПКА ССЫЛКИ
@dp.callback_query(F.data == "link")
async def new_link(callback:CallbackQuery,state:FSMContext):
    await callback.message.edit_text("🔗<b>СОЗДАЕМ ССЫЛКУ</b>",
                                     parse_mode='HTML',
                                     reply_markup=None)                         
    await state.set_state(states.stateW.waiting_link)
    await callback.message.answer("🔗<i>Отправь ссылку</i>",
                                  parse_mode='HTML',
                                  reply_markup=keyboards.kb_cencel)
    await callback.answer()
@dp.message(states.stateW.waiting_link)
async def link(message: types.Message, state: FSMContext):
    link = message.text
    link_ww = await trueLink(link)
    ok = link_ww["ok"]
    error = link_ww["error"]
    if not ok:
        await message.answer(error)
        state.clear()
        return
    await state.set_state(states.stateW.waiting_label_link)
    await state.update_data(link=link)
    await message.answer("✏️Введи <b>подпись для кнопки</b> у ссылки",
                         parse_mode='HTML',
                         reply_markup=keyboards.kb_cencel)
@dp.message(states.stateW.waiting_label_link)
async def label_link(message: types.Message, state: FSMContext):
    await state.update_data(label=message.text)
    await state.set_state(states.stateW.waiting_name_link)
    await message.answer("✏️Введи <b>имя</b> для ссылки",
                         parse_mode='HTML',
                         reply_markup=keyboards.kb_cencel)
@dp.message(states.stateW.waiting_name_link)
async def name_link(message: types.Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(states.stateW.waiting_info_link)
    await message.answer("✏️Введи информацию, которую будет видеть пользователь",
                         parse_mode='HTML',
                         reply_markup=keyboards.kb_cencel)
@dp.message(states.stateW.waiting_info_link)
async def info_link(message: types.Message, state: FSMContext):
    await state.update_data(info=message.text)
    data = await state.get_data()
    link = data['link']
    link_label = data['label']
    link_name = data['name']
    link_info = data['info']
    user_id = data['user_id']
    isLink = await asyncio.to_thread(input_link,
                                     link,
                                     link_label,
                                     link_name,
                                     link_info,
                                     user_id)
    if not isLink:
        await message.answer("📛<b>Ошибка в сохранении</b>, ссылка НЕ добавлена в базу даных",
                             parse_mode='HTML')
        await state.clear()
        return
    await message.answer(f"""
🔗Ссылка <b>успешно сохранена</b> в базу данных <i>[links]</i>
<b>Адрес</b>  ссылки: {data['link']}
<b>Подпись кнопки</b>  ссылки: {data['label']}
<b>Имя</b>  ссылки: {data['name']}
<b>Иформация</b> о ссылке: {data['info']}
<b>Tg_id</b>  создателя: {data['user_id']}
<b>Дата</b> создания: {datetime.now()}
<i>Можно продолжить создавать</i>""",
parse_mode='HTML',
reply_markup=keyboards.kb_create)
    await state.clear()


@dp.message(Command("info"))
async def info(message:types.Message):
    await message.answer(f"""
<i>Владелец: @egor47777</i>      

... ИНФОРМАЦИЯ О БОТЕ И ПРОЧЕЕ ...                         

<i>bot created by <a href="https://t.me/code_misty">misty</a></i>
""",
parse_mode='HTML',
disable_web_page_preview=True)#чтобы ссылка не сплывала



async def main():
    apscheduler.add_job(
        daily_massage,
        CronTrigger(hour=19,minute=00),
        id="dailyId"
    )
    apscheduler.start()
    await dp.start_polling(bot)
asyncio.run(main())