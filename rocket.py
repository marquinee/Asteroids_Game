from PIL import Image, ImageTk
import math
from config import width, height, rocket_speed


class Rocket:
    """
    Класс для ракет, отвечающий за их движение и поведение.

    Атрибуты:
    ----------
    canvas : tkinter.Canvas
        Холст, на котором отображается ракета.
    x : float
        Начальная координата ракеты по оси X.
    y : float
        Начальная координата ракеты по оси Y.
    angle : float
        Угол движения ракеты в градусах.
    lifetime : int
        Количество игровых обновлений, после которых ракета исчезает.
    image : tkinter.PhotoImage
        Графическое изображение ракеты.
    rocket_id : int
        Идентификатор графического объекта на холсте.
    """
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
        """Обновление положения ракеты"""
        self.lifetime -= 1
        radians = math.radians(self.angle)
        self.x += rocket_speed * math.cos(radians)
        self.y += rocket_speed * math.sin(radians)

        # Удаление ракеты при выходе за границы экрана
        if self.x < 0 or self.x > width or self.y < 0 or self.y > height:
            self.lifetime = 0

        # Обновление координат ракеты
        self.canvas.coords(self.rocket_id, self.x, self.y)

    def is_expired(self):
        """Проверка, истекло ли время жизни ракеты"""
        return self.lifetime <= 0
