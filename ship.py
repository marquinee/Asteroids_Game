from PIL import Image, ImageTk
import math
from config import width, height, ship_rotation_speed, ship_speed, braking


class Ship:
    """
    Представляет космический корабль игрока.

    Атрибуты:
    ----------
    canvas : tk.Canvas
        Холст для рисования корабля.
    x : int
        Текущая позиция корабля по оси X.
    y : int
        Текущая позиция корабля по оси Y.
    angle : float
        Угол поворота корабля в градусах (0 соответствует направлению вправо).
    image : ImageTk.PhotoImage
        Текущая визуализация корабля.
    flame_image : ImageTk.PhotoImage
        Визуализация корабля с включенными двигателями.
    ship_id : int
        ID объекта корабля на canvas.
    velocity_x : float
        Скорость корабля по оси X.
    velocity_y : float
        Скорость корабля по оси Y.
    max_speed : float
        Максимально допустимая скорость корабля.
    accelerating : bool
        Флаг, указывающий на ускорение корабля.
    braking : bool
        Флаг, указывающий на процесс торможения.
    """
    def __init__(self, canvas):
        self.canvas = canvas
        self.x = width // 2
        self.y = height // 2
        self.angle = 0
        self.image = self.load_image("spaceship.png", (60, 60))
        self.flame_image = self.load_image("spaceship_with_flame.png", (60, 60))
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
        """Обновление позиций (движение корабля)"""
        self.x = (self.x + self.velocity_x) % width
        self.y = (self.y + self.velocity_y) % height
        self.canvas.coords(self.ship_id, self.x, self.y)

    def rotate(self, direction):
        """Вращение корабля вправо или влево"""
        self.angle = (self.angle + direction * ship_rotation_speed) % 360
        self.update_image()

    def update_image(self):
        """Изменение изображения корабля при обычном состоянии"""
        pil_image = Image.open("spaceship.png")
        pil_image = pil_image.resize((60, 60), Image.Resampling.LANCZOS)
        pil_image = pil_image.rotate(-self.angle)
        self.image = ImageTk.PhotoImage(pil_image)
        self.canvas.itemconfig(self.ship_id, image=self.image)

    def accelerate(self):
        """Ускорение корабля в направлении его движения"""
        self.accelerating = True
        self.braking = False
        self.change_image(True)
        radians = math.radians(self.angle)
        if self.velocity_x < self.max_speed and self.velocity_y < self.max_speed:
            self.velocity_x += ship_speed * math.cos(radians)
            self.velocity_y += ship_speed * math.sin(radians)

    def brake(self):
        """Замедление"""
        self.braking = True
        self.accelerating = False
        self.change_image(False)
        self.velocity_x *= braking
        self.velocity_y *= braking

    def change_image(self, accelerating):
        """Изменение изображения корабля при ускорении"""
        if accelerating:
            pil_image = Image.open("spaceship_with_flame.png")
            pil_image = pil_image.resize((60, 60), Image.Resampling.LANCZOS)
            pil_image = pil_image.rotate(-self.angle)
            self.image = ImageTk.PhotoImage(pil_image)
            self.canvas.itemconfig(self.ship_id, image=self.image)
        else:
            self.update_image()
