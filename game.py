import tkinter as tk
from config import width, height, asteroid_speed, asteroid_count
from asteroid import Asteroid
from ship import Ship
from rocket import Rocket
from explosion import Explosion


class Game:
    """
    Основной класс игры, управляющий начальным экраном и игровым процессом.

    Атрибуты:
    ----------
    root : tkinter.Tk
        Основное окно приложения.
    canvas : tkinter.Canvas
        Холст для отображения игровых объектов.
    """
    def __init__(self, root):
        self.root = root
        self.canvas = tk.Canvas(root, width=width, height=height)
        self.canvas.pack()
        self.start_screen()

    def start_screen(self):
        """Заставка игры"""
        self.rectangle = self.canvas.create_rectangle(width // 2 - 400 // 2, height // 2 - 300 // 2,
                                                      width // 2 + 400 // 2, height // 2 + 300 // 2,
                                                      fill="purple", stipple="gray50")
        self.title = tk.PhotoImage(file="title_name.png")
        self.title_image = self.canvas.create_image(width // 2, height // 2 - 50, image=self.title)
        self.start_button = tk.Button(self.root, text="Click to Start", font=("Arial", 16),
                                      bg="#8E388E", fg="white", command=self.start_game)
        self.start_button.place(x=width // 2 - 70, y=height // 2 + 30)
        self.start_asteroids = [Asteroid(self.canvas, size=(30, 30)) for _ in range(20)]
        for asteroid in self.start_asteroids:
            self.canvas.tag_lower(asteroid.asteroid_id)
        self.background_image = tk.PhotoImage(file="bg.png")
        background_id = self.canvas.create_image(0, 0, anchor="nw", image=self.background_image)
        self.canvas.tag_lower(background_id)
        self.animate_start_screen_asteroids()

    def animate_start_screen_asteroids(self):
        """Анимация астероидов на заставке"""
        for asteroid in self.start_asteroids:
            asteroid.x += asteroid_speed
            if asteroid.x > width:
                asteroid.x = 0  # Если астероид вышел за правую границу, начинаем его с левой стороны
            asteroid.canvas.coords(asteroid.asteroid_id, asteroid.x, asteroid.y)
        self.root.after(30, self.animate_start_screen_asteroids)

    def start_game(self):
        """Начало игры"""
        # Останавливаем анимацию астероидов на заставке и непосредственно удаляем её
        for asteroid in self.start_asteroids:
            self.canvas.delete(asteroid.asteroid_id)

        self.canvas.delete(self.title_image)
        self.canvas.delete(self.rectangle)
        self.start_button.destroy()

        self.initialize_game()
        self.game_loop()

    def initialize_game(self):
        """Инициализация игровых объектов"""
        self.ship = Ship(self.canvas)
        self.asteroids = [Asteroid(self.canvas) for _ in range(asteroid_count)]
        self.rockets = []
        self.explosions = []
        self.score = 0
        self.lives = 3

        # Система подсчета очков и жизней
        self.score_label = tk.Label(self.root, text="Score: 0", fg="white", bg="black", font=("Arial", 14))
        self.score_label.place(x=width - 100, y=10)
        self.lives_label = tk.Label(self.root, text="Lives: 3", fg="white", bg="black", font=("Arial", 14))
        self.lives_label.place(x=10, y=10)

        # Управление
        self.root.bind("<Left>", lambda event: self.ship.rotate(-1))
        self.root.bind("<Right>", lambda event: self.ship.rotate(1))
        self.root.bind("<Up>", lambda event: self.ship.accelerate())
        self.root.bind("<Down>", lambda event: self.ship.brake())
        self.root.bind("<space>", lambda event: self.fire_rocket())

    def fire_rocket(self):
        """Запуск ракеты"""
        rocket = Rocket(self.canvas, self.ship.x, self.ship.y, self.ship.angle)
        self.rockets.append(rocket)

    def respawn_asteroids(self):
        """Пересоздание астероидов"""
        for asteroid in self.asteroids:
            self.canvas.delete(asteroid.asteroid_id)
        self.asteroids = [Asteroid(self.canvas) for _ in range(asteroid_count)]

    def game_loop(self):
        """Основной игровой цикл"""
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
                explosion = Explosion(self.canvas, self.ship.x, self.ship.y)
                explosion.show_and_remove()
                self.explosions.append(explosion)
                self.lives -= 1
                self.lives = max(0, self.lives)
                self.ship.x = width // 2  # Возвращаем корабль в центр
                self.ship.y = height // 2
                self.ship.velocity_x = 0
                self.ship.velocity_y = 0
                self.respawn_asteroids()
                if self.lives <= 0:
                    self.game_over()
                break

        # Обновляем счет и количество жизней
        self.score_label.config(text=f"Score: {self.score}")
        self.lives_label.config(text=f"Lives: {self.lives}")

        self.root.after(16, self.game_loop)

    def game_over(self):
        """Окончание игры"""
        self.canvas.create_text(width // 2, height // 2 - 50, text="Game Over", fill="white",
                                font=("Arial", 36, "bold"))
        restart_button = tk.Button(self.root, text="Restart", font=("Arial", 16),
                                   bg="white", fg="black", command=self.restart_game)
        restart_button.place(x=width // 2 - 50, y=height // 2)
        exit_button = tk.Button(self.root, text="Exit", font=("Arial", 16),
                                bg="white", fg="black", command=self.root.quit)
        exit_button.place(x=width // 2 - 30, y=height // 2 + 50)

        self.root.unbind("<Left>")
        self.root.unbind("<Right>")
        self.root.unbind("<Up>")
        self.root.unbind("<Down>")
        self.root.unbind("<space>")

        self.canvas.delete(self.ship.ship_id)

    def restart_game(self):
        """Перезапуск игры"""
        for widget in self.root.winfo_children():
            if isinstance(widget, tk.Button):  # Удаляем кнопки с экрана
                widget.destroy()
        self.canvas.delete("all")
        self.score = 0
        self.background_image = tk.PhotoImage(file="bg.png")
        self.canvas.create_image(0, 0, anchor="nw", image=self.background_image)
        self.initialize_game()
        self.game_loop()