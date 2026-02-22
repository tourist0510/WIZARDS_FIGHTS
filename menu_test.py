import random
from idlelib.config import ConfigChanges

import pygame_menu
import  pygame as pg

pg.init()

class Menu:
    def __init__(self):
        self.surface = pg.display.set_mode((900, 550))
        self.menu = pygame_menu.Menu(
            height=550,
            width=900,
            theme=pygame_menu.themes.THEME_SOLARIZED,
            title="Пример меню"
        )

        self.menu.add.selector("Противник: ", [("Маг молний", 1), ("Монах земли", 2), ("Случайный", 3)],
                                onchanges=self.set_enemy)
        self.menu.add.button("Играть", self.start_game)
        self.menu.add.button("Выход", pygame_menu.events.EXIT)

        self.enemies = ["lightning wizard", "earth monk"]
        self.set_enemy = None

        self.run()

    def set_enemy(self, selected, value):
        if value in (1, 2):
            self.enemy = self.enemies[value - 1]
        else:
            self.enemy = random.choice(self.enemies)

    def start_game(self):



    def start_game(self, value):
        print("Ваше имя", value)


    def quit_game(self):


    def run(self):
        self.menu.mainloop(self.surface)

if __import__ == '__main':
    menu_app = Menu()