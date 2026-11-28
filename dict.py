players = {}

SCENES = {
    "start": {
        "text": (
            "Вы проснулись в сыром тёмном подвале, где пахнет плесенью. "
            "На стене перед вами видны два заржавевших рычага. Какой дёрнуть?"
        ),
        "is_final": False,
        "options": {
            "pull_left": {
                "label": "Дёрнуть левый",
                "payload": {"action": "pull_left"},
                "next_scene": "secret_room",
                "add_item": "ключ",
                "required_item": None,
                "points": 10,
            },
            "pull_right": {
                "label": "Дёрнуть правый",
                "payload": {"action": "pull_right"},
                "next_scene": "corridor",
                "add_item": None,
                "required_item": None,
                "points": 0,
            },
        },
    },
    "secret_room": {
        "text": (
            "Со скрипом открылась потайная ниша, где вы нашли старый ключ. "
            "На стене нацарапано «Иди вправо», а над надписью видны две черты. "
            "Куда вы пойдёте?"
        ),
        "is_final": False,
        "options": {
            "goto_left": {
                "label": "Влево",
                "payload": {"action": "goto_left"},
                "next_scene": "death",
                "add_item": None,
                "required_item": None,
                "points": 0,
            },
            "goto_right": {
                "label": "Вправо",
                "payload": {"action": "goto_right"},
                "next_scene": "corridor",
                "add_item": None,
                "required_item": None,
                "points": 20,
            },
        },
    },
    "corridor": {
        "text": (
            "Вы зашли в длинный каменный коридор, освещённый тусклым факелом. "
            "Перед вами массивная дверь с замочной скважиной и полуоткрытая деревянная дверь. "
            "Куда вы пойдёте?"
        ),
        "is_final": False,
        "options": {
            "open_keyhole_door": {
                "label": "Дверь со скважиной",
                "payload": {"action": "open_keyhole_door"},
                "next_scene": "final",
                "add_item": None,
                "required_item": "ключ",
                "points": 30,
            },
            "open_half_door": {
                "label": "Полуоткрытая дверь",
                "payload": {"action": "open_half_door"},
                "next_scene": "death",
                "add_item": None,
                "required_item": None,
                "points": 0,
            },
        },
    },
    "final": {
        "text": (
            "Ключ с лёгким щелчком повернулся в замке, и тяжёлая дверь распахнулась. "
            "Вы выбрались из подземелья на свежий воздух — победа! "
            "Чтобы сыграть ещё раз, введите команду «сброс»."
        ),
        "is_final": True,
        "options": {},
    },
    "death": {
        "text": (
            "Едва вы сделали шаг за порог, как пол под ногами провалился в глубокую ловушку. "
            "Ваше приключение на этом закончилось. "
            "Чтобы начать заново, введите команду «сброс»."
        ),
        "is_final": True,
        "options": {},
    },
}
