import tkinter as tk
import math
import random
from PIL import Image, ImageTk  # Для загрузки изображений

# Global parameters
WIDTH = 800
HEIGHT = 600
ASTEROID_COUNT = 5
ROCKET_LIFETIME = 50
SHIP_SPEED = 5
SHIP_ROTATION_SPEED = 5
ASTEROID_SPEED = 3
ROCKET_SPEED = 10
BRAKING_ACCELERATION = 0.5  # Ускоренное торможение при удержании стрелки вниз


class Ship:
    def __init__(self, canvas):
        self.canvas = canvas
        self.x = WIDTH // 2
        self.y = HEIGHT // 2
        self.angle = 0  # В градусах
        self.image = self.load_image("spaceship.png", (60, 60))  # Масштабируем изображение
        self.flame_image = self.load_image("spaceship_with_flame.png", (60, 60))  # Масштабируем изображение с огнем
        self.ship_id = self.canvas.create_image(self.x, self.y, image=self.image)
        self.velocity_x = 0
        self.velocity_y = 0
        self.max_speed = 10
        self.accelerating = False
        self.braking = False

    @staticmethod
    def load_image(filename, size):
        image = Image.open(filename)
        image = image.resize(size, Image.Resampling.LANCZOS)
        return ImageTk.PhotoImage(image)

    def move(self):
        # Обновляем позицию с учетом скорости
        self.x = (self.x + self.velocity_x) % WIDTH
        self.y = (self.y + self.velocity_y) % HEIGHT
        self.canvas.coords(self.ship_id, self.x, self.y)

    def rotate(self, direction):
        # Вращаем корабль (влево или вправо)
        self.angle = (self.angle + direction * SHIP_ROTATION_SPEED) % 360
        self.update_image()

    def update_image(self):
        pil_image = Image.open("spaceship.png")  # Загружаем изображение с помощью PIL
        pil_image = pil_image.resize((60, 60), Image.Resampling.LANCZOS)  # Масштабируем изображение
        pil_image = pil_image.rotate(-self.angle)  # Вращаем изображение с помощью PIL
        self.image = ImageTk.PhotoImage(pil_image)  # Преобразуем обратно в PhotoImage
        self.canvas.itemconfig(self.ship_id, image=self.image)

    def accelerate(self):
        # Ускорение корабля в направлении его движения
        self.accelerating = True
        self.braking = False  # Сбрасываем тормоз
        self.change_image(True)
        radians = math.radians(self.angle)
        if self.velocity_x < self.max_speed and self.velocity_y < self.max_speed:
            self.velocity_x += SHIP_SPEED * math.cos(radians)
            self.velocity_y += SHIP_SPEED * math.sin(radians)

    def brake(self):
        # Применяем более сильное торможение при зажатии стрелки вниз
        self.braking = True
        self.accelerating = False
        self.change_image(False)
        self.velocity_x *= BRAKING_ACCELERATION
        self.velocity_y *= BRAKING_ACCELERATION

    def change_image(self, accelerating):
        if accelerating:
            # При ускорении меняем изображение на картинку с огнем
            pil_image = Image.open("spaceship_with_flame.png")
            pil_image = pil_image.resize((60, 60), Image.Resampling.LANCZOS)
            pil_image = pil_image.rotate(-self.angle)  # Вращаем с учетом угла
            self.image = ImageTk.PhotoImage(pil_image)
            self.canvas.itemconfig(self.ship_id, image=self.image)
        else:
            # Если не ускоряемся, возвращаем обычное изображение
            self.update_image()


class Asteroid:
    def __init__(self, canvas, size=(50, 50)):
        self.canvas = canvas
        self.x = random.randint(0, WIDTH)
        self.y = random.randint(0, HEIGHT)
        self.angle = random.uniform(0, 360)
        self.speed = random.uniform(1, ASTEROID_SPEED)
        self.size = size  # Добавляем размер
        self.image = self.load_image("asteroid.png", self.size)  # Масштабируем изображение
        self.asteroid_id = self.canvas.create_image(self.x, self.y, image=self.image)

    @staticmethod
    def load_image(filename, size):
        image = Image.open(filename)
        image = image.resize(size, Image.Resampling.LANCZOS)
        return ImageTk.PhotoImage(image)

    def move(self):
        radians = math.radians(self.angle)
        self.x = (self.x + self.speed * math.cos(radians)) % WIDTH
        self.y = (self.y + self.speed * math.sin(radians)) % HEIGHT
        self.canvas.coords(self.asteroid_id, self.x, self.y)

    def collide_with_rocket(self, rocket):
        # Проверка на столкновение с ракетой
        dist = math.sqrt((self.x - rocket.x) ** 2 + (self.y - rocket.y) ** 2)
        return dist < 30  # Радиус столкновения

    def collide_with_ship(self, ship):
        # Проверка на столкновение с кораблем
        dist = math.sqrt((self.x - ship.x) ** 2 + (self.y - ship.y) ** 2)
        return dist < 40  # Радиус столкновения с кораблем


class Rocket:
    def __init__(self, canvas, x, y, angle):
        self.canvas = canvas
        self.x = x
        self.y = y
        self.angle = angle
        self.lifetime = 50  # Количество обновлений, после которых ракета исчезает
        self.image = self.load_and_rotate_image("rocket.png", (50, 30), -self.angle)
        self.rocket_id = self.canvas.create_image(self.x, self.y, image=self.image)

    @staticmethod
    def load_and_rotate_image(filename, size, angle):
        image = Image.open(filename)
        image = image.resize(size, Image.Resampling.LANCZOS)
        image = image.rotate(angle)
        return ImageTk.PhotoImage(image)

    def move(self):
        self.lifetime -= 1  # Уменьшение времени жизни
        radians = math.radians(self.angle)
        self.x += ROCKET_SPEED * math.cos(radians)
        self.y += ROCKET_SPEED * math.sin(radians)

        # Удаление ракеты при выходе за границы экрана
        if self.x < 0 or self.x > WIDTH or self.y < 0 or self.y > HEIGHT:
            self.lifetime = 0

        # Обновление координат ракеты
        self.canvas.coords(self.rocket_id, self.x, self.y)

    def is_expired(self):
        # Удаление, если ракета "умирает" от времени или выходит за экран
        return self.lifetime <= 0



class Explosion:
    def __init__(self, canvas, x, y):
        self.canvas = canvas
        self.x = x
        self.y = y
        self.explosion_image = self.load_image("explosion.png", (50, 50))  # Используем одно изображение взрыва
        self.explosion_id = self.canvas.create_image(self.x, self.y, image=self.explosion_image)
        self.exploded = False

    @staticmethod
    def load_image(filename, size):
        image = Image.open(filename)
        image = image.resize(size, Image.Resampling.LANCZOS)
        return ImageTk.PhotoImage(image)

    def show_and_remove(self):
        # После задержки удаляем взрыв
        if not self.exploded:
            self.canvas.after(500, self.remove)  # Через 500 мс удаляем изображение взрыва
            self.exploded = True

    def remove(self):
        self.canvas.delete(self.explosion_id)


class AsteroidsGame:
    def __init__(self, root):
        self.root = root
        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT)
        self.canvas.pack()
        self.start_screen()  # Показываем заставку

    def start_screen(self):
        self.rectangle = self.canvas.create_rectangle(WIDTH // 2 - 400 // 2, HEIGHT // 2 - 300 // 2,
                                                      WIDTH // 2 + 400 // 2, HEIGHT // 2 + 300 // 2,
                                                      fill="purple", stipple="gray50")
        # Создаем заставку
        self.title = tk.PhotoImage(file="title_name.png")
        self.title_image = self.canvas.create_image(WIDTH // 2, HEIGHT // 2 - 50, image=self.title)
        self.start_button = tk.Button(self.root, text="Click to Start", font=("Arial", 16),
                                      bg="#8E388E", fg="white", command=self.start_game)
        self.start_button.place(x=WIDTH // 2 - 70, y=HEIGHT // 2 + 30)


        # Создаем астероиды для анимации на начальном экране
        self.start_asteroids = [Asteroid(self.canvas, size=(30, 30)) for _ in range(20)]
        for asteroid in self.start_asteroids:
            self.canvas.tag_lower(asteroid.asteroid_id)

        self.background_image = tk.PhotoImage(file="bg.png")
        background_id = self.canvas.create_image(0, 0, anchor="nw", image=self.background_image)
        self.canvas.tag_lower(background_id)
        self.animate_start_screen_asteroids()

    def animate_start_screen_asteroids(self):
        # Двигаем астероиды справа налево на начальном экране
        for asteroid in self.start_asteroids:
            asteroid.x += ASTEROID_SPEED
            if asteroid.x > WIDTH:
                asteroid.x = 0  # Если астероид вышел за правую границу, начинаем его с левой стороны
            asteroid.canvas.coords(asteroid.asteroid_id, asteroid.x, asteroid.y)

        # Повторяем анимацию
        self.root.after(30, self.animate_start_screen_asteroids)

    def start_game(self):
        # Останавливаем анимацию астероидов на заставке
        for asteroid in self.start_asteroids:
            self.canvas.delete(asteroid.asteroid_id)

        # Убираем заставку и запускаем игру
        self.canvas.delete(self.title_image)
        self.canvas.delete(self.rectangle)
        self.start_button.destroy()

        # Останавливаем анимацию
        # self.root.after_cancel(self.animate_start_screen_asteroids)  # Останавливаем повтор анимации астероидов

        # Инициализация объектов игры
        self.initialize_game()  # Инициализация объектов игры
        self.game_loop()

    def initialize_game(self):
        # Инициализация игровых объектов
        self.ship = Ship(self.canvas)
        self.asteroids = [Asteroid(self.canvas) for _ in range(ASTEROID_COUNT)]  # Астероиды обычного размера
        self.rockets = []
        self.explosions = []
        self.score = 0
        self.lives = 3  # Изначально у игрока 3 жизни

        # Система подсчета очков и жизней
        self.score_label = tk.Label(self.root, text="Score: 0", fg="white", bg="black", font=("Arial", 14))
        self.score_label.place(x=WIDTH - 100, y=10)  # Счет в правом верхнем углу
        self.lives_label = tk.Label(self.root, text="Lives: 3", fg="white", bg="black", font=("Arial", 14))
        self.lives_label.place(x=10, y=10)  # Счет жизней в левом верхнем углу

        # Управление
        self.root.bind("<Left>", lambda event: self.ship.rotate(-1))
        self.root.bind("<Right>", lambda event: self.ship.rotate(1))
        self.root.bind("<Up>", lambda event: self.ship.accelerate())
        self.root.bind("<Down>", lambda event: self.ship.brake())
        self.root.bind("<space>", lambda event: self.fire_rocket(event))

    def fire_rocket(self, event):
        # Запуск ракеты
        rocket = Rocket(self.canvas, self.ship.x, self.ship.y, self.ship.angle)
        self.rockets.append(rocket)

    def respawn_asteroids(self):
        for asteroid in self.asteroids:
            self.canvas.delete(asteroid.asteroid_id)
        self.asteroids = [Asteroid(self.canvas) for _ in range(ASTEROID_COUNT)]

    def game_loop(self):
        self.ship.move()
        for asteroid in self.asteroids:
            asteroid.move()

        for rocket in self.rockets[:]:
            rocket.move()
            if rocket.is_expired():
                self.canvas.delete(rocket.rocket_id)
                self.rockets.remove(rocket)
            else:
                for asteroid in self.asteroids[:]:
                    if asteroid.collide_with_rocket(rocket):
                        # Столкновение ракеты с астероидом
                        explosion = Explosion(self.canvas, asteroid.x, asteroid.y)
                        explosion.show_and_remove()
                        self.explosions.append(explosion)
                        self.score += 1
                        self.canvas.delete(asteroid.asteroid_id)
                        self.asteroids.remove(asteroid)
                        self.canvas.delete(rocket.rocket_id)
                        self.rockets.remove(rocket)
                        self.asteroids.append(Asteroid(self.canvas))

        # Проверка на столкновение с кораблем
        for asteroid in self.asteroids[:]:
            if asteroid.collide_with_ship(self.ship):
                # Столкновение с астероидом
                explosion = Explosion(self.canvas, self.ship.x, self.ship.y)
                explosion.show_and_remove()
                self.explosions.append(explosion)
                self.lives -= 1
                self.lives = max(0, self.lives)  # Не даем счетчику жизней уйти ниже 0
                self.ship.x = WIDTH // 2  # Возвращаем корабль в центр
                self.ship.y = HEIGHT // 2
                self.ship.velocity_x = 0
                self.ship.velocity_y = 0
                self.respawn_asteroids()
                if self.lives <= 0:
                    self.game_over()  # Игра закончена
                break

        # Обновляем счет и количество жизней
        self.score_label.config(text=f"Score: {self.score}")
        self.lives_label.config(text=f"Lives: {self.lives}")

        self.root.after(16, self.game_loop)  # Частота обновления

    def game_over(self):
        # Отображаем текст "Game Over"
        self.canvas.create_text(WIDTH // 2, HEIGHT // 2 - 50, text="Game Over", fill="white",
                                font=("Arial", 36, "bold"))

        # Кнопка для перезапуска игры
        restart_button = tk.Button(self.root, text="Restart", font=("Arial", 16),
                                   bg="white", fg="black", command=self.restart_game)
        restart_button.place(x=WIDTH // 2 - 50, y=HEIGHT // 2)

        # Кнопка для выхода из игры
        exit_button = tk.Button(self.root, text="Exit", font=("Arial", 16),
                                bg="white", fg="black", command=self.root.quit)
        exit_button.place(x=WIDTH // 2 - 30, y=HEIGHT // 2 + 50)

        # Отключаем все события управления (клавиши)
        self.root.unbind("<Left>")
        self.root.unbind("<Right>")
        self.root.unbind("<Up>")
        self.root.unbind("<Down>")
        self.root.unbind("<space>")

        # Прячем корабль
        self.canvas.delete(self.ship.ship_id)

    def restart_game(self):
        # Перезапуск игры
        for widget in self.root.winfo_children():
            if isinstance(widget, tk.Button):  # Удаляем кнопки с экрана
                widget.destroy()
        self.canvas.delete("all")  # Удаляем все элементы с холста
        self.score = 0  # Сбрасываем очки
        self.background_image = tk.PhotoImage(file="bg.png")
        self.canvas.create_image(0, 0, anchor="nw", image=self.background_image)
        self.initialize_game()
        self.game_loop()

# Создаем главное окно
root = tk.Tk()
game = AsteroidsGame(root)
root.mainloop()
