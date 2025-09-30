import random
import math
from PIL import Image, ImageTk
from config import width, height, asteroid_speed


class Asteroid:
    """
    Класс для астероидов, отвечающий за их создание и поведение.

    Атрибуты:
    ----------
    canvas : tkinter.Canvas
        Холст, на котором отображается астероид.
    x : int
        Начальная координата астероида по оси X.
    y : int
        Начальная координата астероида по оси Y.
    angle : float
        Угол движения астероида в градусах.
    speed : float
        Скорость движения астероида.
    size : tuple
        Размер астероида (ширина, высота) в пикселях.
    image : tkinter.PhotoImage
        Графическое изображение астероида.
    asteroid_id : int
        Идентификатор графического объекта на холсте.
    """
    def __init__(self, canvas, size=(50,50)):
        self.canvas = canvas
        self.x = random.randint(0, width)
        self.y = random.randint(0, height)
        self.angle = random.uniform(0, 360)
        self.speed = random.uniform(1, asteroid_speed)
        self.size = size
        self.image = self.load_image("asteroid.png", self.size)
        self.asteroid_id = self.canvas.create_image(self.x, self.y, image=self.image)

    @staticmethod
    def load_image(filename, size):
        image = Image.open(filename)
        image = image.resize(size, Image.Resampling.LANCZOS)
        return ImageTk.PhotoImage(image)

    def move(self):
        """Обновление положения астероида"""
        radians = math.radians(self.angle)
        #  Реализация "обертки" координат: если астероид выходит за пределы игрового поля, он появляется с противоположной сторон
        self.x = (self.x + self.speed * math.cos(radians)) % width
        self.y = (self.y + self.speed * math.sin(radians)) % height
        self.canvas.coords(self.asteroid_id, self.x, self.y)

    def collide_with_rocket(self, rocket):
        """Проверка на столкновение с ракетой"""
        # Вычисляет расстояние между центрами астероида и ракеты (формула расстояния между двумя точками)
        dist = math.sqrt((self.x - rocket.x) ** 2 + (self.y - rocket.y) ** 2)
        return dist < 30  # Радиус столкновения

    def collide_with_ship(self, ship):
        """Проверка на столкновение с кораблем"""
        dist = math.sqrt((self.x - ship.x) ** 2 + (self.y - ship.y) ** 2)
        return dist < 40



