import telebot
import time
import threading
import random
from telebot import types

bot = telebot.TeleBot('8245599519:AAGC63XRHoSj97KuQzrRzxrWXajEfccK4p8')

class PetStats:
    pet_name = 'Пи-Пи'
    pet_food = 50
    pet_mood = 50
    is_alive = True

editing_name = {}  # Словарь для отслеживания пользователей, которые меняют имя



achievements = {
    'first_meal': {"name": "🍔 Первый обед", "desc": "Покормить питомца впервые", "done": False},
    'play_master': {"name": "🎮 Мастер игр", "desc": "Поиграть 5 раз", "count": 0, "target": 5},
    'survivor': {"name": "💪 Выживальщик", "desc": "Прожить 5 минут", "done": False},
    'name_changer': {"name": "✏️ Переименователь", "desc": "Сменить имя 3 раза", "count": 0, "target": 3},
    'gambler': {"name": "🎲 Азартный игрок", "desc": "Использовать сюрприз 10 раз", "count": 0, "target": 10},
    'foodie': {"name": "🍕 Обжора", "desc": "Достичь 100 сытости", "done": False},
    'happy_pet': {"name": "😊 Счастливчик", "desc": "Достичь 100 настроения", "done": False},
    'zombie': {"name": "🧟 Зомби", "desc": "Воскресить питомца 3 раза", "count": 0, "target": 3},
    'balanced': {"name": "⚖️ Балансировщик", "desc": "Иметь оба показателя выше 80", "done": False},
    'lucky': {"name": "🍀 Везунчик", "desc": "Получить 3 положительных сюрприза подряд", "count": 0, "target": 3},
    'explorer': {"name": "🔍 Исследователь", "desc": "Попробовать все виды сюрпризов", "found_effects": set()},
    'caretaker': {"name": "👑 Заботливый хозяин", "desc": "Выполнить 20 действий с питомцем", "count": 0, "target": 20}
}


# Счетчик действий и времени
action_count = 0
start_time = None
last_surprise_positive = 0



def auto_decrease_stats():
    while True:
        time.sleep(120)  
        if PetStats.is_alive:
            # Снижаем показатели
            PetStats.pet_food -= 5
            PetStats.pet_mood -= 5
            
            # Проверяем не умер ли питомец
            if PetStats.pet_food <= 0 or PetStats.pet_mood <= 0:
                PetStats.is_alive = False
                

# Запускаем фоновый поток
auto_thread = threading.Thread(target=auto_decrease_stats, daemon=True)
auto_thread.start()




@bot.message_handler(commands=['admin'])
def admin(message):
    print(editing_name)

@bot.message_handler(commands=['start'])
def start(message):
    global start_time
    # Сбрасываем статистику питомца
    PetStats.pet_name = 'Пи-Пи'
    PetStats.pet_food = 50
    PetStats.pet_mood = 50
    PetStats.is_alive = True

    achievements['zombie']['count'] += 1  # Считаем воскрешения
    if achievements['zombie']['count'] == 3:
        bot.send_message(message.chat.id, "🏆 Получено достижение: 🧟 Зомби!")

    # Inline кнопки (только изменение имени и статус)
    markup = types.InlineKeyboardMarkup()
    btn1 = types.InlineKeyboardButton('Изменить имя ✏️', callback_data="edit_name")
    btn2 = types.InlineKeyboardButton('Статус 📊', callback_data="status")
    markup.row(btn1, btn2)
    
    # Reply кнопки
    rep_markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    rep_btn1 = types.KeyboardButton(f'Показать {PetStats.pet_name}')
    rep_btn2 = types.KeyboardButton('Статус 📊')
    rep_btn3 = types.KeyboardButton('Покормить 🍔')
    rep_btn4 = types.KeyboardButton('Поиграть 🎮')
    rep_btn5 = types.KeyboardButton('Сюрприз 🎁')
    rep_btn6 = types.KeyboardButton('Достижения 🏆') 

    rep_markup.row(rep_btn1)
    rep_markup.row(rep_btn2, rep_btn3, rep_btn4)
    rep_markup.row(rep_btn5,rep_btn6)


    bot.send_message(
        message.chat.id, 
        f'🎉 Привет!\n\nЭто ваш питомчик "{PetStats.pet_name}"!\n\nКормите и играйте с ним, чтобы он не помер 😘', 
        reply_markup=markup
    )
    bot.send_message(
        message.chat.id, 
        'Используйте кнопочки для управления питомцем ☺️', 
        reply_markup=rep_markup
    )

# Обработчик для reply кнопки "Показать {имя}"
@bot.message_handler(func=lambda message: message.text == f'Показать {PetStats.pet_name}')
def show_pet(message):
    if not PetStats.is_alive:
        bot.send_message(message.chat.id, '💀 Ваш питомец умер! Используйте /start чтобы завести нового.')
        return
        
    markup = types.InlineKeyboardMarkup()
    btn1 = types.InlineKeyboardButton('Изменить имя ✏️', callback_data="edit_name")
    btn2 = types.InlineKeyboardButton('Статус 📊', callback_data="status")
    markup.row(btn1, btn2)
    
    bot.send_message(
        message.chat.id, 
        f'🐾 Ваш питомчик "{PetStats.pet_name}"!\n\nКормите и играйте с ним, чтобы он не помер 😘', 
        reply_markup=markup
    )

# ======== Обработчики inline кнопок ========
@bot.callback_query_handler(func=lambda call: True)
def handle_callbacks(call):
    if call.data == 'edit_name':
        handle_edit_name(call)
    elif call.data == 'status':
        show_status(call.message)

def handle_edit_name(call):
    if not PetStats.is_alive:
        bot.send_message(call.message.chat.id, '💀 Ваш питомец умер! Используйте /start чтобы завести нового.')
        return
        
    editing_name[call.from_user.id] = True
    bot.send_message(call.message.chat.id, 'Введите новое имя для вашего питомца...')

@bot.message_handler(func=lambda message: editing_name.get(message.from_user.id, False))
def handle_new_name(message):
    editing_name[message.from_user.id] = False
    
    if not PetStats.is_alive:
        bot.send_message(message.chat.id, '💀 Ваш питомец умер! Используйте /start чтобы завести нового.')
        return
        
    PetStats.pet_name = message.text

    # ✏️ Переименователь
    achievements['name_changer']['count'] += 1
    if achievements['name_changer']['count'] == 3:
        bot.send_message(message.chat.id, "🏆 Получено достижение: ✏️ Переименователь!")
    
    # Обновляем reply кнопку с новым именем
    rep_markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    rep_btn1 = types.KeyboardButton(f'Показать {PetStats.pet_name}')
    rep_btn2 = types.KeyboardButton('Статус 📊')
    rep_btn3 = types.KeyboardButton('Покормить 🍔')
    rep_btn4 = types.KeyboardButton('Поиграть 🎮')
    rep_btn5 = types.KeyboardButton('Сюрприз 🎁') 
    rep_btn6 = types.KeyboardButton('Достижения 🏆')
    rep_markup.row(rep_btn1)
    rep_markup.row(rep_btn2, rep_btn3, rep_btn4)
    rep_markup.row(rep_btn5,rep_btn6)
    bot.send_message(
        message.chat.id, 
        f'✅ Вашего питомца теперь зовут "{PetStats.pet_name}"!', 
        reply_markup=rep_markup
    )


# ======== Сюрприз с рандомными эффектами ========
@bot.message_handler(commands=['surprise'])
def surprise_command(message):
    surprise_effect(message)

@bot.message_handler(func=lambda message: message.text == 'Сюрприз 🎁')
def surprise_button(message):
    surprise_effect(message)

def surprise_effect(message):
    if not PetStats.is_alive:
        bot.send_message(message.chat.id, '💀 Ваш питомец умер! Используйте /start чтобы завести нового.')
        return
    
    effects = [
        {
            "text": "🎁 Питомец нашел вкусняшку под диваном! Еда +20", 
            "food": 20, "mood": 0 , "positive": True 
        },
        {
            "text": "💥 Соседи начали ремонт! Питомец испугался шума. Настроение -10", 
            "food": 0, "mood": -10 , "positive": True
        },
        {
            "text": "🌈 За окном появилась радуга! Настроение +25", 
            "food": 0, "mood": 25 , "positive": True
        },
        {
            "text": "🍀 Вам сегодня везет! Все показатели +10", 
            "food": 10, "mood": 10 , "positive": True
        },
        {
            "text": "😴 Питомец случайно уснул и пропустил обед. Еда -5", 
            "food": -5, "mood": 0 , "positive": True
        },
        {
            "text": "🎉 Фестиваль еды в городе! Еда +30, Настроение +15", 
            "food": 30, "mood": 15, "positive": True
        },
        {
            "text": "🌧️ Внезапный дождь испортил прогулку. Настроение -15", 
            "food": 0, "mood": -15, "positive": True
        },
        {
            "text": "⭐ Соседка похвалила вашего питомца! Настроение +20", 
            "food": 0, "mood": 20, "positive": True
        },
        {
            "text": "🚗 Поездка к ветеринару... Еда -10, Настроение -10", 
            "food": -10, "mood": -10, "positive": True
        },
        {
            "text": "🏆 Питомец выиграл конкурс красоты! Еда +15, Настроение +25", 
            "food": 15, "mood": 25, "positive": True
        }
    ]

    effect = random.choice(effects)
    PetStats.pet_food += effect["food"]
    PetStats.pet_mood += effect["mood"]

    check_achievements(message, 'surprise', effect)

    
    # Ограничиваем максимальные значения (чтобы не было больше 100)
    PetStats.pet_food = min(PetStats.pet_food, 100)
    PetStats.pet_mood = min(PetStats.pet_mood, 100)
    
    bot.send_message(message.chat.id, f"🎲 Сюрприз: {effect['text']}")
    check_pet_health(message)
# ======== Статусы и их изменения ========
def show_status(message):
    if not PetStats.is_alive:
        bot.send_message(message.chat.id, '💀 Ваш питомец умер! Используйте /start чтобы завести нового.')
        return
        
    # Определяем состояние питомца
    status_emoji = "😊"
    if PetStats.pet_food < 20 or PetStats.pet_mood < 20:
        status_emoji = "😟"
    if PetStats.pet_food < 10 or PetStats.pet_mood < 10:
        status_emoji = "😨"
        
    bot.send_message(
        message.chat.id, 
        f"{status_emoji} Питомец {PetStats.pet_name}\n"
        f"🍔 Еда: {PetStats.pet_food}\n"
        f"🎮 Настроение: {PetStats.pet_mood}"
    )

def feed_pet(message):
    if not PetStats.is_alive:
        bot.send_message(message.chat.id, '💀 Ваш питомец умер! Используйте /start чтобы завести нового.')
        return
        
    PetStats.pet_food += 15
    PetStats.pet_mood -= 5

    check_achievements(message, 'feed')

    
    bot.send_message(
        message.chat.id, 
        f"Ням-ням! 😋🍔\nЕда +15, Настроение -5"
    )
    
    check_pet_health(message)

def play_with_pet(message):
    if not PetStats.is_alive:
        bot.send_message(message.chat.id, '💀 Ваш питомец умер! Используйте /start чтобы завести нового.')
        return
        
    PetStats.pet_mood += 15
    PetStats.pet_food -= 5

    check_achievements(message, 'play')

    
    bot.send_message(
        message.chat.id, 
        f"Ураа играем! 😜🎮\nНастроение +15, Еда -5"
    )
    
    check_pet_health(message)

def check_pet_health(message):
    """Проверяем состояние питомца и объявляем смерть если нужно"""
    if PetStats.pet_food <= 0 or PetStats.pet_mood <= 0:
        PetStats.is_alive = False
        bot.send_message(message.chat.id, '💀 Ваш питомец умер!( Используйте /start чтобы завести нового.')
        return True
    return False

def check_achievements(message, action_type=None, effect=None):
    global action_count, last_surprise_positive
    
    action_count += 1
    
    # 🍔 Первый обед
    if action_type == 'feed' and not achievements['first_meal']['done']:
        achievements['first_meal']['done'] = True
        bot.send_message(message.chat.id, "🏆 Получено достижение: 🍔 Первый обед!")
    
    # 🎮 Мастер игр
    if action_type == 'play':
        achievements['play_master']['count'] += 1
        if achievements['play_master']['count'] == 5:
            bot.send_message(message.chat.id, "🏆 Получено достижение: 🎮 Мастер игр!")
    
    # 💪 Выживальщик
    if start_time and time.time() - start_time > 300 and not achievements['survivor']['done']:
        achievements['survivor']['done'] = True
        bot.send_message(message.chat.id, "🏆 Получено достижение: 💪 Выживальщик!")
    
    # 🎲 Азартный игрок
    if action_type == 'surprise':
        achievements['gambler']['count'] += 1
        if achievements['gambler']['count'] == 10:
            bot.send_message(message.chat.id, "🏆 Получено достижение: 🎲 Азартный игрок!")
        
        # 🍀 Везунчик
        if effect and effect['positive']:
            last_surprise_positive += 1
            if last_surprise_positive >= 3:
                achievements['lucky']['done'] = True
                bot.send_message(message.chat.id, "🏆 Получено достижение: 🍀 Везунчик!")
        else:
            last_surprise_positive = 0
    
    # 🍕 Обжора
    if PetStats.pet_food >= 100 and not achievements['foodie']['done']:
        achievements['foodie']['done'] = True
        bot.send_message(message.chat.id, "🏆 Получено достижение: 🍕 Обжора!")
    
    # 😊 Счастливчик
    if PetStats.pet_mood >= 100 and not achievements['happy_pet']['done']:
        achievements['happy_pet']['done'] = True
        bot.send_message(message.chat.id, "🏆 Получено достижение: 😊 Счастливчик!")
    
    # ⚖️ Балансировщик
    if PetStats.pet_food >= 80 and PetStats.pet_mood >= 80 and not achievements['balanced']['done']:
        achievements['balanced']['done'] = True
        bot.send_message(message.chat.id, "🏆 Получено достижение: ⚖️ Балансировщик!")
    
    # 👑 Заботливый хозяин
    if action_count >= 20 and not achievements['caretaker']['done']:
        achievements['caretaker']['done'] = True
        bot.send_message(message.chat.id, "🏆 Получено достижение: 👑 Заботливый хозяин!")



# ======== Обработчики команд ========
@bot.message_handler(commands=['status'])
def status_command(message):
    show_status(message)

@bot.message_handler(commands=["play"])
def play_command(message):
    play_with_pet(message)

@bot.message_handler(commands=["feed"])
def feed_command(message):
    feed_pet(message)

@bot.message_handler(commands=["surprise"])  # ← ДОБАВЬ ЭТУ СТРОКУ (310)
def surprise_command(message):
    surprise_effect(message)

# Обработчики для reply кнопок
@bot.message_handler(func=lambda message: message.text == 'Статус 📊')
def status_button(message):
    show_status(message)

@bot.message_handler(func=lambda message: message.text == 'Покормить 🍔')
def feed_button(message):
    feed_pet(message)

@bot.message_handler(func=lambda message: message.text == 'Поиграть 🎮')
def play_button(message):
    play_with_pet(message)


@bot.message_handler(commands=['achievements'])
def achievements_command(message):
    show_achievements(message)

@bot.message_handler(func=lambda message: message.text == 'Достижения 🏆')
def achievements_button(message):
    show_achievements(message)

def show_achievements(message):
    completed = 0
    total = len(achievements)
    
    text = "🏆 Ваши достижения:\n\n"
    for key, ach in achievements.items():
        if ach.get('done', False):
            completed += 1
            text += f"✅ {ach['name']} - {ach['desc']}\n"
        elif 'target' in ach:
            progress = f"{ach['count']}/{ach['target']}"
            text += f"🔄 {ach['name']} - {ach['desc']} ({progress})\n"
        else:
            text += f"❌ {ach['name']} - {ach['desc']}\n"
    
    text += f"\n📊 Прогресс: {completed}/{total}"
    bot.send_message(message.chat.id, text)




print('ботик работает...')
bot.infinity_polling()
















