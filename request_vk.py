import vk_api
from vk_api.bot_longpoll import VkBotLongPoll, VkBotEventType
from vk_api.keyboard import VkKeyboard, VkKeyboardColor
from vk_api.utils import get_random_id
import json
import os

from PERSONAL_DATA import API_KEY, GROUP_ID
from dict import players, SCENES

vk_session = vk_api.VkApi(token=API_KEY)
vk = vk_session.get_api()
longpoll = VkBotLongPoll(vk_session, GROUP_ID)


def send_message(peer_id, text, keyboard=None):
    params = {'peer_id': peer_id, 'message': text, 'random_id': get_random_id()}
    if keyboard is not None:
        params['keyboard'] = keyboard if isinstance(keyboard, str) else keyboard.get_keyboard()
    vk.messages.send(**params)


def get_main_menu_keyboard():
    keyboard = VkKeyboard(one_time=False)
    keyboard.add_button('Начать', color=VkKeyboardColor.POSITIVE)
    keyboard.add_line()
    keyboard.add_button('Статус', color=VkKeyboardColor.PRIMARY)
    keyboard.add_button('Помощь', color=VkKeyboardColor.SECONDARY)
    keyboard.add_button('Сброс', color=VkKeyboardColor.PRIMARY)
    keyboard.add_line()
    keyboard.add_button('Выход', color=VkKeyboardColor.NEGATIVE)
    return keyboard

def show_scene(peer_id, player):
    scene = SCENES[player['current_scene']]
    keyboard = None
    if scene['options']:
        keyboard = VkKeyboard(inline=True)
        for option in scene['options'].values():
            keyboard.add_button(option['label'], color=VkKeyboardColor.PRIMARY, payload=option['payload'])
    send_message(peer_id, scene['text'], keyboard=keyboard)

def process_message(peer_id, user_id, text, payload=None):
    clean = ' '.join(text.lower().split())
    player = get_player(user_id)
    get_main_menu_keyboard()
    if clean == 'меню':
        send_message(peer_id, 'Привет. Напиши "Начать", чтобы начать игру!', keyboard=get_main_menu_keyboard())
    elif clean == 'начать':
        if player is None or player['state'] == 'registration':
            players[user_id] = {
                'user_name': None,
                'state': 'registration',
                'current_scene': 'start',
                'inventory': [],
                'points': 0
            }
            save_players()
            send_message(peer_id, 'Введи свое имя', keyboard=VkKeyboard.get_empty_keyboard())
        else:
            send_message(peer_id, f'Привет, {players[user_id]['user_name']}!')
            show_scene(peer_id, player)
    elif clean == 'помощь':
        send_message(peer_id, 'Доступные команды: начать, статус, помощь, сброс, меню, выход')
    elif clean == 'статус':
        if player:
            send_message(peer_id, format_status(player))
        else:
            send_message(peer_id, "Сначала нажмите «Начать», чтобы зарегистрироваться.")
    elif clean == 'сброс':
        if player and player['state'] == 'playing':
            player['state'] = 'confirm_reset'
            send_message(peer_id, 'Вы действительно хотите сбросить прогресс? да/нет')
        else:
            send_message(peer_id, 'У вас нет прогресса.')
    elif clean == 'выход':
        if player and player['state'] == 'registration':
            del players[user_id]
        elif player and player['state'] == 'confirm_reset':
            player['state'] = 'playing'
        save_players()
        send_message(peer_id, 'До свидания! Введите "меню", чтобы вернуться', keyboard=VkKeyboard.get_empty_keyboard())
    elif player and player['state'] == 'registration':
        player['user_name'] = text.strip()
        send_message(peer_id, f'Привет, {players[user_id]['user_name']}!')
        player['state'] = 'playing'
        save_players()
        show_scene(peer_id, player)
    elif player and player['state'] == 'confirm_reset':
        if clean == 'да':
            del players[user_id]
            save_players()
            send_message(peer_id, 'Прогресс сброшен')
        elif clean == 'нет':
            player['state'] = 'playing'
            save_players()
            send_message(peer_id, 'Сброс отменен')
        else:
            send_message(peer_id, "Напишите «да» или «нет».")
    elif player and player['state'] == 'playing':
        action = json.loads(payload).get('action') if payload else None
        option = SCENES[player['current_scene']]['options'].get(action)
        if option is None:
            send_message(peer_id, 'Неверная команда. Выберите действие кнопкой или напишите «помощь».')
            show_scene(peer_id, player)
        elif option['required_item'] and option['required_item'] not in player['inventory']:
            send_message(peer_id, 'Нужен предмет: ' + option['required_item'])
            show_scene(peer_id, player)
        elif player['current_scene'] == 'finale' or player['current_scene'] == 'death':
            get_main_menu_keyboard()
        else:
            if option['add_item']:
                player['inventory'].append(option['add_item'])
            player['points'] += option['points']
            player['current_scene'] = option['next_scene']
            save_players()
            show_scene(peer_id, player)
    else:
        send_message(peer_id, 'Неверная команда')


def load_players():
    if not os.path.exists('players.json'):
        return
    with open('players.json', 'r', encoding='utf-8') as file:
        data = json.load(file)
    loaded = {}
    for i, val in data.items():
        if i.isdigit():
            pars_i = int(i)
        else:
            pars_i = i
        loaded[pars_i] = val
    players.clear()
    players.update(loaded)


def save_players():
    with open('players.json', 'w', encoding='utf-8') as file:
        json.dump(players, file, ensure_ascii=False, indent=4)


def get_player(session_key):
    return players.get(session_key)


def format_status(player):
    return (
        f"Игрок: {player['user_name']}\n"
        f"Текущая сцена: {player['current_scene']}\n"
        f"Очки: {player['points']}\n"
        f"Инвентарь: {player['inventory']}"
    )


def main():
    print('Бот запущен')
    load_players()
    for event in longpoll.listen():
        if event.type == VkBotEventType.MESSAGE_NEW:
            message = event.object.message
            peer_id = message['peer_id']
            user_id = message['from_id']
            text = message.get('text', '')
            payload = message.get('payload')
            process_message(peer_id, user_id, text, payload)


if __name__ == '__main__':
    main()
