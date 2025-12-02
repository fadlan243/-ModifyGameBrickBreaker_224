import tkinter as tk
import random


# ==========================================
# BASE OBJECT
# ==========================================
class GameObject(object):
    def __init__(self, canvas, item):
        self.canvas = canvas
        self.item = item

    def get_position(self):
        return self.canvas.coords(self.item)

    def move(self, x, y):
        self.canvas.move(self.item, x, y)

    def delete(self):
        self.canvas.delete(self.item)


# ==========================================
# BALL (Meteor)
# ==========================================
class Ball(GameObject):
    def __init__(self, canvas, x, y):
        self.radius = 10
        self.direction = [1, -1]
        self.speed = 6

        item = canvas.create_oval(
            x - self.radius, y - self.radius,
            x + self.radius, y + self.radius,
            fill='#FF7F00', outline="#FFD27F", width=2
        )
        super().__init__(canvas, item)

    def update(self):
        coords = self.get_position()
        width = self.canvas.winfo_width()

        if coords[0] <= 0 or coords[2] >= width:
            self.direction[0] *= -1
        if coords[1] <= 0:
            self.direction[1] *= -1

        self.move(self.direction[0] * self.speed,
                  self.direction[1] * self.speed)

    def collide(self, game_objects):
        coords = self.get_position()
        x_center = (coords[0] + coords[2]) / 2

        if len(game_objects) > 1:
            self.direction[1] *= -1

        elif len(game_objects) == 1:
            obj = game_objects[0]
            obj_coords = obj.get_position()

            if x_center > obj_coords[2]:
                self.direction[0] = 1
            elif x_center < obj_coords[0]:
                self.direction[0] = -1
            else:
                self.direction[1] *= -1

        for obj in game_objects:
            if isinstance(obj, Brick):
                obj.hit()


# ==========================================
# PADDLE (Spaceship)
# ==========================================
class Paddle(GameObject):
    def __init__(self, canvas, x, y):
        self.width = 100
        self.height = 12
        self.ball = None

        item = canvas.create_rectangle(
            x - self.width / 2, y - self.height / 2,
            x + self.width / 2, y + self.height / 2,
            fill='#00CFFF'
        )
        # Rocket flame effect
        canvas.create_rectangle(
            x - 10, y + 5, x + 10, y + 18,
            fill="#FF4F00", outline="", tags="flame"
        )

        super().__init__(canvas, item)

    def set_ball(self, ball):
        self.ball = ball

    def move_to(self, mouse_x):
        coords = self.get_position()
        width = self.canvas.winfo_width()

        paddle_center = (coords[0] + coords[2]) / 2
        offset = mouse_x - paddle_center

        if coords[0] + offset >= 0 and coords[2] + offset <= width:
            self.move(offset, 0)
            # Move flame together
            self.canvas.move("flame", offset, 0)

            if self.ball is not None:
                self.ball.move(offset, 0)


# ==========================================
# BRICK (Asteroid)
# ==========================================
class Brick(GameObject):
    COLORS = {1: "#6E6E6E", 2: "#9E9E9E", 3: "#CFCFCF"}

    def __init__(self, canvas, x, y, hits):
        self.width = 75
        self.height = 25
        self.hits = hits
        color = Brick.COLORS[hits]

        item = canvas.create_oval(
            x - self.width/2, y - self.height/2,
            x + self.width/2, y + self.height/2,
            fill=color, outline="#222222", width=2,
            tags="brick"
        )
        super().__init__(canvas, item)

    def hit(self):
        self.hits -= 1
        if self.hits == 0:
            self.delete()
        else:
            self.canvas.itemconfig(self.item,
                                   fill=Brick.COLORS[self.hits])


# ==========================================
# MAIN GAME
# ==========================================
class Game(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.lives = 3
        self.width = 620
        self.height = 420

        self.canvas = tk.Canvas(self, bg='#0B0F2F',
                                width=self.width,
                                height=self.height)
        self.canvas.pack()
        self.pack()

        # create star background
        self.create_stars(120)

        self.items = {}
        self.ball = None

        self.paddle = Paddle(self.canvas, self.width/2, 350)
        self.items[self.paddle.item] = self.paddle

        # Bricks
        for x in range(5, self.width - 5, 75):
            self.add_brick(x + 37.5, 60, 3)
            self.add_brick(x + 37.5, 100, 2)
            self.add_brick(x + 37.5, 140, 1)

        self.hud = None
        self.setup_game()
        self.canvas.focus_set()

        # Mouse control
        self.canvas.bind('<Motion>', self.handle_mouse)

    # Draw stars
    def create_stars(self, count):
        for _ in range(count):
            x = random.randint(0, self.width)
            y = random.randint(0, self.height)
            size = random.choice([1, 2])
            self.canvas.create_oval(x, y, x+size, y+size,
                                    fill="white", outline="")

    def handle_mouse(self, event):
        self.paddle.move_to(event.x)

    def setup_game(self):
        self.add_ball()
        self.update_lives_text()

        self.text = self.draw_text(self.width/2, 220,
                                   "Press SPACE to Launch",
                                   size=22)

        self.canvas.bind('<space>', lambda _: self.start_game())

    def add_ball(self):
        if self.ball is not None:
            self.ball.delete()

        p_coords = self.paddle.get_position()
        x = (p_coords[0] + p_coords[2]) / 2

        self.ball = Ball(self.canvas, x, 330)
        self.paddle.set_ball(self.ball)

    def add_brick(self, x, y, hits):
        brick = Brick(self.canvas, x, y, hits)
        self.items[brick.item] = brick

    def draw_text(self, x, y, text, size=40):
        return self.canvas.create_text(
            x, y, text=text, fill='white',
            font=('Consolas', size, 'bold')
        )

    def update_lives_text(self):
        text = f'Lives: {self.lives}'
        if self.hud is None:
            self.hud = self.draw_text(70, 20, text, 17)
        else:
            self.canvas.itemconfig(self.hud, text=text)

    def start_game(self):
        self.canvas.unbind('<space>')
        self.canvas.delete(self.text)
        self.paddle.ball = None
        self.game_loop()

    def game_loop(self):
        self.check_collisions()
        num_bricks = len(self.canvas.find_withtag('brick'))

        if num_bricks == 0:
            self.ball.speed = 0
            self.draw_text(self.width/2, 220,
                           "YOU WIN, ASTRONAUT!", 28)
            return

        if self.ball.get_position()[3] >= self.height:
            self.ball.speed = 0
            self.lives -= 1
            if self.lives < 0:
                self.draw_text(self.width/2, 220,
                               "MISSION FAILED!", 28)
                return
            self.after(1000, self.setup_game)
            return

        self.ball.update()
        self.after(30, self.game_loop)

    def check_collisions(self):
        ball_coords = self.ball.get_position()
        items = self.canvas.find_overlapping(*ball_coords)
        objects = [self.items[x] for x in items if x in self.items]
        self.ball.collide(objects)


# ==========================================
# RUN GAME
# ==========================================
if __name__ == '__main__':
    root = tk.Tk()
    root.title('Space Brick Breaker – Astronaut Edition')
    game = Game(root)
    game.mainloop()
