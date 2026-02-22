import random
import pygame as pg
import pygame_menu


GESTURE_MODE = True
if GESTURE_MODE:
    from gesture import Gesture

pg.init()

SCREEN_WIDTH = 900
SCREEN_HEIGHT = 550

CHARACTER_WIDTH = 300
CHARACTER_HEIGHT = 375

FPS = 60

font = pg.font.Font(None, 40)


def load_image(file, width, height):
    image = pg.image.load(file).convert_alpha()
    image = pg.transform.scale(image, (width, height))
    return image


def text_render(text):
    return font.render(str(text), True, "black")


class Magicball(pg.sprite.Sprite):
    def __init__(self, coord, side, power, folder):
        super().__init__()

        self.side = side
        self.power = power

        self.image = load_image(f"images/{folder}/magicball.png", 200, 150)
        if self.side == "right":
            self.image = pg.transform.flip(self.image, True, False)

        self.rect = self.image.get_rect()

        self.rect.center = (coord[0], coord[1] + 120)

    def update(self):
        if self.side == "right":
            self.rect.x += 4
        else:
            self.rect.x -= 4
        if self.rect.x <= 0 or self.rect.x > 900:
            self.kill()


class Player(pg.sprite.Sprite):
    def __init__(self, folder="fire wizard", first_player=True):
        super().__init__()

        self.folder = folder
        self.load_animations()

        if first_player:
            self.coord = (100, SCREEN_HEIGHT // 2)
            self.current_animation = self.idle_animation_right
            self.side = "right"
            self.key_right = pg.K_d
            self.key_left = pg.K_a
            self.key_down = pg.K_s
            self.key_charge = pg.K_SPACE
        else:
            self.coord = (SCREEN_WIDTH - 100, SCREEN_HEIGHT // 2)
            self.current_animation = self.idle_animation_left
            self.side = "left"


            self.current_animation = self.idle_animation_right
            # self.side = "right"
            self.key_right = pg.K_RIGHT
            self.key_left = pg.K_LEFT
            self.key_down = pg.K_DOWN
            self.key_charge = pg.K_m

        self.hp = 200

        self.image = self.idle_animation_right[0]
        self.current_image = 0
        self.current_animation = self.idle_animation_right

        self.rect = self.image.get_rect()
        self.rect.center = self.coord

        self.timer = pg.time.get_ticks()
        self.interval = 300
        self.animation_mode = True

        self.charge_power = 0
        self.charge_indicator = pg.Surface((self.charge_power, 10))  # Индикатор заряда
        self.charge_indicator.fill("red")  # Заполнитель (красный цвет)

        self.charge_mode = False

        self.attack_mode = False
        self.attack_interval = 500

        self.magic_balls = pg.sprite.Group()

    def load_animations(self):

        self.idle_animation_right = [load_image(f"images/{self.folder}/idle{i}.png", CHARACTER_WIDTH, CHARACTER_HEIGHT)
                                     for i in range(1, 4)]

        self.idle_animation_left = [pg.transform.flip(image, True, False) for image in self.idle_animation_right]

        self.move_animation_right = [load_image(f"images/{self.folder}/move{i}.png", CHARACTER_WIDTH, CHARACTER_HEIGHT)
                                     for i in range(1, 5)]

        self.move_animation_left = [pg.transform.flip(image, True, False) for image in self.move_animation_right]

        self.charge = [load_image(f"images/{self.folder}/charge.png", CHARACTER_WIDTH, CHARACTER_HEIGHT)]
        self.charge.append(pg.transform.flip(self.charge[0], True, False))

        self.attack = [load_image(f"images/{self.folder}/attack.png", CHARACTER_WIDTH, CHARACTER_HEIGHT)]
        self.attack.append(pg.transform.flip(self.attack[0], True, False))

        self.down = [load_image(f"images/{self.folder}/down.png", CHARACTER_WIDTH, CHARACTER_HEIGHT)]
        self.down.append(pg.transform.flip(self.down[0], True, False))

    def update(self, gesture):
        keys = pg.key.get_pressed()  # Получение всех нажатых клавиш на данный момент {pg.K_w: False, pg.K_e: False, ... pg.K_a: False, pg.K_d: True, pg.K_y: False, pg.K_z: False] - пример того, что в ней содержится
        direction = 0

        if keys[self.key_left]:
            direction = -1  # Проверем, что нажата именно кнопка "A" на клавиатуре
            self.side = "left"
        elif keys[self.key_right]:
            direction = 1
            self.side = "right"

        self.handle_attack_mode()  # Вызываем режим атаки
        self.handle_movement(direction, keys, gesture)  # Вызываем режим для ходьбы
        self.handle_animation()

    def handle_attack_mode(self):
        if self.attack_mode:
            if pg.time.get_ticks() - self.timer > self.attack_interval:
                self.attack_mode = False
                self.timer = pg.time.get_ticks()

    def handle_animation(self):
        if self.animation_mode:  # Если включен режим анимации
            if pg.time.get_ticks() - self.timer > self.interval:  # Если прошел интервал для смены картинки
                self.current_image += 1  # Меняем переменную с index-картинки (увеличиваем на 1, чтобы взять следуюущую)
                if self.current_image >= len(
                        self.current_animation):  # Проверяем, если мы вышли за пределы списка (индекс оказался больше, чем кол-во картинок в списке)
                    self.current_image = 0  # Меняем индекс текущей картинки на 0 (первая картинка)
                self.image = self.current_animation[self.current_image]  # Меняем картинку (берем по индексу из списка)
                self.timer = pg.time.get_ticks()  # Обновляем таймер, чтобы картинка могла поменяться

        if self.charge_mode:
            self.charge_power += 1
            self.charge_indicator = pg.Surface((self.charge_power, 10))
            self.charge_indicator.fill("red")
            if self.charge_power == 100:
                self.attack_mode = True

        if self.attack_mode and self.charge_power > 0:
            fireball_position = self.rect.topright if self.side == "right" else self.rect.topleft
            self.magic_balls.add(Magicball(fireball_position, self.side, self.charge_power, "fire wizard"))
            self.charge_power = 0
            self.charge_mode = False
            self.image = self.attack[self.side != "right"]
            self.timer = pg.time.get_ticks()

        if self.attack_mode and self.charge_power > 0:
            fireball_position = self.rect.topright if self.side == "right" else self.rect.topleft
            self.magic_balls.add(Magicball(fireball_position, self.side, self.charge_power, "fire wizard"))
            self.charge_power = 0
            self.charge_mode = False
            self.image = self.attack[self.side != "right"]
            self.timer = pg.time.get_ticks()

    def handle_movement(self, direction, keys, gesture):
        if self.attack_mode:
            return

        if direction != 0:
            self.animation_mode = True  # Включаем режим анимации
            self.charge_mode = False
            self.rect.x += direction
            self.current_animation = self.move_animation_left if direction == -1 else self.move_animation_right
        elif keys[self.key_down]:
            self.animation_mode = False
            self.charge_mode = False
            self.image = self.down[self.side != "right"]
        elif (GESTURE_MODE and gesture == "live long") or (not GESTURE_MODE and keys[self.key_charge]):  # Запуск атаки
            self.charge_mode = True  # Включаем режим накопления заряда
            self.animation_mode = False  # Выключаем режим анимации
            self.image = self.charge[self.side != "right"]  # Меняем картинку на поднятую руку (заряд выстрела)

        else:
            self.animation_mode = True
            self.current_animation = self.idle_animation_left if self.side == "left" else self.idle_animation_right
        if self.rect.right >= SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH
        elif self.rect.left <= 0:
            self.rect.left = 0


class Enemy(pg.sprite.Sprite):

    def __init__(self, folder):
        super().__init__()

        self.folder = folder
        self.load_animations()

        self.hp = 200

        self.image = self.idle_animation_right[0]
        self.current_image = 0
        self.current_animation = self.idle_animation_left

        self.rect = self.image.get_rect()
        self.rect.center = (SCREEN_WIDTH - 100, SCREEN_HEIGHT // 2)

        self.timer = pg.time.get_ticks()
        self.interval = 300
        self.side = "left"
        self.animation_mode = True

        self.magic_balls = pg.sprite.Group()

        self.attack_mode = False
        self.attack_interval = 500

        self.move_interval = 800
        self.move_duration = 0
        self.direction = 0
        self.move_timer = pg.time.get_ticks()


        self.charge_power = 100

    def load_animations(self):
        self.idle_animation_right = [load_image(f"images/{self.folder}/idle{i}.png", CHARACTER_WIDTH, CHARACTER_HEIGHT)
                                     for i in range(1, 4)]


        self.idle_animation_left = [pg.transform.flip(image, True, False) for image in self.idle_animation_right]

        self.move_animation_right = [load_image(f"images/{self.folder}/move{i}.png", CHARACTER_WIDTH, CHARACTER_HEIGHT)
                                     for i in range(1, 5)]

        self.move_animation_left = [pg.transform.flip(image, True, False) for image in self.move_animation_right]

        self.attack = [load_image(f"images/{self.folder}/attack.png", CHARACTER_WIDTH, CHARACTER_HEIGHT)]
        self.attack.append(pg.transform.flip(self.attack[0], True, False))
        self.down = [load_image(f"images/{self.folder}/down.png", CHARACTER_WIDTH, CHARACTER_HEIGHT)]
        self.down.append(pg.transform.flip(self.down[0], True, False))

    def update(self, player):
        self.handle_attack_mode(player)
        self.handle_movement()
        self.handle_animation()

    def handle_attack_mode(self, player):
        if self.animation_mode:
            attack_prbablity = 1

            if player.charge_mode:
                attack_prbablity += 2

            if random.randint(1, 1000) <= attack_prbablity:
                self.attack_mode = True
                self.attack_power = random.randint(1, 100)

                if player.rect.centerx < self.rect.centerx:
                    self.side = "left"
                else:
                    self.side = "right"
                    
                self.animation_mode = False
                self.image = self.attack[self.side != "right"]

        if self.attack_mode:
            if pg.time.get_ticks() - self.timer > self.attack_interval:
                self.attack_mode = False
                self.timer = pg.time.get_ticks()

        if self.attack_mode and self.attack_power > 0:
            fireball_position = self.rect.topright if self.side == "right" else self.rect.topleft
            self.magic_balls.add(Magicball(fireball_position, self.side, self.charge_power, "fire wizard"))
            self.attack_power = 0
            self.charge_mode = False
            self.image = self.attack[self.side != "right"]
            self.timer = pg.time.get_ticks()

            
    def handle_movement(self):
        if self.attack_mode:
            return

        now = pg.time.get_ticks()

        if now - self.move_timer < self.move_duration:
            self.animation_mode = True
            self.rect.x += self.direction
            self.current_animation = self.move_animation_left if self.direction == -1 else self.move_animation_right
        else:
            if random.randint(1, 100) == 1 and now - self.move_timer > self.move_interval:
                self.move_timer = pg.time.get_ticks()
                self.move_duration = random.randint(400, 1500)
                self.direction = random.choice([-1, 1])
            else:
                self.animation_mode = True
                self.current_animation = self.idle_animation_left if self.side == "left" else self.idle_animation_right

        if self.rect.right >= SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH
        elif self.rect.left <= 0:
            self.rect.left = 0

    def handle_animation(self):
        if self.animation_mode:  # Если включен режим анимации
            if pg.time.get_ticks() - self.timer > self.interval:  # Если прошел интервал для смены картинки
                self.current_image += 1  # Меняем переменную с index-картинки (увеличиваем на 1, чтобы взять следуюущую)
                if self.current_image >= len(
                        self.current_animation):  # Проверяем, если мы вышли за пределы списка (индекс оказался больше, чем кол-во картинок в списке)
                    self.current_image = 0  # Меняем индекс текущей картинки на 0 (первая картинка)
                self.image = self.current_animation[self.current_image]  # Меняем картинку (берем по индексу из списка)
                self.timer = pg.time.get_ticks()  # Обновляем таймер, чтобы картинка могла поменяться


class Menu:
    def __init__(self):
        self.surface = pg.display.set_mode((900, 550))
        self.menu = pygame_menu.Menu(
            height=550,
            width=900,
            theme=pygame_menu.themes.THEME_SOLARIZED,
            title="Меню"
        )

        # Надпись
        self.menu.add.label("Режим на одного")

        # Селектор (можно выбрать/переключать)
        self.menu.add.selector("Противник: ", [("Маг молний", 1), ("Монах земли", 2), ("Случайный", 3)],
                               onchanges=self.set_enemy)  # привязываем метод set_enemy, который будет срабатывать при смене выбора

        # Кнопка для запуска игры
        self.menu.add.button("Играть", self.start_one_player_game)  # Привязываем метод для запуска игры (start_game)

        # Надпись
        self.menu.add.label("Режим на двоих")

        # Селектор для выбора персонажа у левого игрока
        self.menu.add.selector("Левый игрок: ", [("Маг молний", 1), ("Монах земли", 2), ("Случайный", 3)],
                               onchanges=self.set_left_player)  # Привязываем метод для смены персонажа (левый игрок)

        # Селектор для выбора персонажа у правого игрока
        self.menu.add.selector("Правый игрок: ", [("Маг молний", 1), ("Монах земли", 2), ("Случайный", 3)],
                               onchanges=self.set_right_player)  # Привязываем метод для смены персонажа (правый игрок)

        # Кнопка для запуска игры
        self.menu.add.button("Играть", self.start_two_player_game)  # Привязываем метод для запуска игры (start_game)

        # Кнопка "выход"
        self.menu.add.button("Выход", self.quit_game)

        # Список с доступными врагами
        self.enemies = ["lightning wizard", "earth monk"]

        # Выбираем врага по умолчанию (lightning wizard) из списка
        self.enemy = self.enemies[0]

        # Эти три строки - новые. Они нужны для хранения информации, кто за кого играет
        self.players = ["lightning wizard", "earth monk", "fire wizard"]

        # Выбор левого игрока
        self.left_player = self.players[0]

        # Выбор правого игрока
        self.right_player = self.players[0]

        # Вызываем метод run, чтобы зациклить меню и показывать его
        self.run()

    # Метод для выбора врага
    def set_enemy(self, selected, value):
        if value in (1, 2):
            self.enemy = self.enemies[value - 1]
        else:
            self.enemy = random.choice(self.enemies)

    # Метод для выбора персонажа у левого игрока
    def set_left_player(self, selected, value):
        self.left_player = self.players[value - 1]

    # Метод для выбора персонажа у правого игрока
    def set_right_player(self, selected, value):
        self.right_player = self.players[value - 1]

    # Метод для запуска одиночного режима
    def start_one_player_game(self):
        Game("one player", (self.enemy,))

    # Метод для запуска режима на двух игроков
    def start_two_player_game(self):
        Game("two players", (self.left_player, self.right_player))

    # Метод для выхода из игры
    def quit_game(self):
        exit()

    # Метод для запуска меню
    def run(self):
        self.menu.mainloop(self.surface)


class Game:
    def __init__(self, mode, wizards):

        self.mode = mode

        self.win = None

        # Создание окна
        self.screen = pg.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pg.display.set_caption("Битва магов")

        self.background = load_image("images/background.png", SCREEN_WIDTH, SCREEN_HEIGHT)
        self.foreground = load_image("images/foreground.png", SCREEN_WIDTH, SCREEN_HEIGHT)


        if self.mode == "one player":
            self.player = Player()

            self.enemy = Enemy(wizards[0])
        elif self.mode == "two players":
            self.player = Player(wizards[0])
            self.enemy = Player(wizards[1], first_player=False)

        self.clock = pg.time.Clock()

        self.gesture = None

        global GESTURE_MODE
        if self.mode == "one player":
            if GESTURE_MODE:
                print("Загрузка модуля жестов...")
                self.g = Gesture()
                print("Загрузка завершена")

                self.GET_GESTURE = pg.USEREVENT + 1
                pg.time.set_timer(self.GET_GESTURE, 1000)
        else:
            GESTURE_MODE = False

        self.is_running = True
        self.run()

    def run(self):
        while self.is_running:
            self.event()
            self.update()
            self.draw()
            self.clock.tick(FPS)

    def event(self):
        for event in pg.event.get():
            if event.type == pg.QUIT:
                self.is_running = False

            if GESTURE_MODE:
                if event.type == self.GET_GESTURE:
                    self.gesture = self.g.get_gesture()

            if event.type == pg.KEYDOWN and self.win is not None:
                self.is_running = False



    def update(self):
        if self.win is None:


            self.player.update(self.gesture)
            self.enemy.update(self.player)

            self.enemy.magic_balls.update()
            print(self.enemy.magic_balls)
            self.player.magic_balls.update()
            if self.enemy.image not in self.enemy.down:
                hits = pg.sprite.spritecollide(self.enemy, self.player.magic_balls, True, pg.sprite.collide_rect_ratio(0.3))
                for hit in hits:
                    self.enemy.hp -= hit.power




            if self.player.image not in self.player.down:
                hits = pg.sprite.spritecollide(self.player, self.enemy.magic_balls, True,
                                               pg.sprite.collide_rect_ratio(0.3))

                for hit in hits:
                    self.player.hp -= hit.power

            if self.player.hp <= 0:
                self.win = self.enemy
            elif self.enemy.hp <= 0:
                self.win = self.player




    def draw(self):
        # Отрисовка интерфейса
        self.screen.blit(self.background, (0, 0))

        self.screen.blit(self.player.image, self.player.rect)

        self.screen.blit(self.enemy.image, self.enemy)
        if self.player.charge_mode:
            self.screen.blit(self.player.charge_indicator, (self.player.rect.x + 120, self.player.rect.top))

        if self.mode == "two player":
            if self.enemy.charge_power:
                if self.enemy.charge_mode:
                    self.screen.blit(self.enemy.charge_indicator, (self.enemy.rect.left + 120, self.enemy.rect.top))

        self.player.magic_balls.draw(self.screen)
        self.enemy.magic_balls.draw(self.screen)

        pg.draw.rect(self.screen, pg.Color("green"), (SCREEN_WIDTH - 210, 20, self.enemy.hp, 50))
        pg.draw.rect(self.screen, pg.Color("black"), (SCREEN_WIDTH - 210, 20, 200, 50), 5)

        pg.draw.rect(self.screen, pg.Color("green"), (10, 20, self.player.hp, 50))
        pg.draw.rect(self.screen, pg.Color("black"), (10, 20, 200, 50), 5)


        if self.win == self.player:
            text = text_render("ПОБЕДА")
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            self.screen.blit(text, text_rect)
            text2 = text_render("Маг в левом углу")
            text_rect2 = text2.get_rect(center=(SCREEN_WIDTH // 2, 320))
            self.screen.blit(text2, text_rect2)

        elif self.win == self.enemy:
            text = text_render("ПОБЕДА")
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            self.screen.blit(text, text_rect)
            text2 = text_render("Маг в правом углу")
            text_rect2 = text2.get_rect(center=(SCREEN_WIDTH // 2, 320))
            self.screen.blit(text2, text_rect2)

        pg.display.flip()


if __name__ == "__main__":
    Menu()
