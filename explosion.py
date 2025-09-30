from PIL import Image, ImageTk


class Explosion:
    """
    Класс для анимации взрывов, отображающихся при столкновении объектов.

    Атрибуты:
    ----------
    canvas : tkinter.Canvas
        Холст, на котором отображается взрыв.
    x : float
        Координата центра взрыва по оси X.
    y : float
        Координата центра взрыва по оси Y.
    explosion_image : tkinter.PhotoImage
        Графическое изображение взрыва.
    explosion_id : int
        Идентификатор графического объекта на холсте.
    exploded : bool
        Статус взрыва (True, если взрыв завершен).
    """
    def __init__(self, canvas, x, y):
        self.canvas = canvas
        self.x = x
        self.y = y
        self.explosion_image = self.load_image("explosion.png", (50, 50))
        self.explosion_id = self.canvas.create_image(self.x, self.y, image=self.explosion_image)
        self.exploded = False

    @staticmethod
    def load_image(filename, size):
        image = Image.open(filename)
        image = image.resize(size, Image.Resampling.LANCZOS)
        return ImageTk.PhotoImage(image)

    def show_and_remove(self):
        """Удаление взрыва после задержки"""
        if not self.exploded:
            self.canvas.after(500, self.remove)  # Через 500 мс удаляем изображение взрыва
            self.exploded = True

    def remove(self):
        """Удаление изображения взрыва"""
        self.canvas.delete(self.explosion_id)
