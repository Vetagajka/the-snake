from random import choice, randint

import pygame as pg

# Константы для размеров поля и сетки:
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE
SCREEN_CENTER = SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2

# Направления движения:
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Цвет фона, границ, яблока и змейки:
BOARD_BACKGROUND_COLOR = (0, 0, 0)
BORDER_COLOR = (93, 216, 228)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 255, 0)

# Скорость движения змейки:
SPEED = 10

# Настройка игрового окна:
screen = pg.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)

# Заголовок окна игрового поля:
pg.display.set_caption('Змейка')

# Настройка времени:
clock = pg.time.Clock()


class GameObject:
    """
    Класс для описания игровых объектов.

    Атрибуты
    --------
    position: tuple
        положение на поле.
    color: tuple
        цвет объекта.
    """

    def __init__(self, body_color=(0, 0, 255)):
        self.position = SCREEN_CENTER
        self.body_color = body_color

    def draw_cell(self, position, color=None,):
        """
        Отрисовка одной ячейки.

        Параметры
        ---------
        position: tuple
            Координаты ячейки (x, y).
        color: tuple, необязательный
            Цвет ячейки. Если не передан, используется self.body_color.
        """
        if color is None:
            color = self.body_color
        rect = pg.Rect(position, (GRID_SIZE, GRID_SIZE))
        pg.draw.rect(screen, color, rect)
        if color not in (BORDER_COLOR, BOARD_BACKGROUND_COLOR):
            pg.draw.rect(screen, BORDER_COLOR, rect, 1)

    def draw(self):
        """
        Метод для прорисовки объекта, позже будет
        переопределён в дочерних классах.
        """
        raise NotImplementedError(
            "Метод draw будет реализован в дочернем классе."
        )


class Apple(GameObject):
    """
    Класс для описания яблока.

    Атрибуты:
    --------
    randomize_position: случайное положение яблока на поле.
    """

    def __init__(self, occupied_positions=None):
        super().__init__(body_color=APPLE_COLOR)
        self.occupied_positions = occupied_positions or []
        self.randomize_position()

    def randomize_position(self):
        """Случайное положение яблока на поле."""
        while True:
            position = (
                randint(0, GRID_WIDTH - 1) * GRID_SIZE,
                randint(0, GRID_HEIGHT - 1) * GRID_SIZE
            )
            if position not in self.occupied_positions:
                self.position = position
                break

    def draw(self):
        """Отрисовка яблока."""
        self.draw_cell(self.position)


class Snake(GameObject):
    """
    Класс для описания змейки.

    Атрибуты:
    --------
    length: int
        длина (количетсво сегментов).
    direction: tuple
        направление движения.
    next_direction:
        изменение направления после нажатия клавиш.
    last: tuple
        хвост змеи.
    """

    def __init__(self):
        super().__init__(body_color=SNAKE_COLOR)
        self.length = 1
        self.positions = [SCREEN_CENTER]
        self.direction = RIGHT
        self.next_direction = None
        self.last = None
        self.is_full_redraw = True

    def get_head_position(self):
        """
        Возвращает координаты головы, первый элемент списка:
        нужен при столкновении, поедании яблока и вычислении нового положения.
        """
        return self.positions[0]

    def move(self):
        """
        Обновление координат всех сигментов: добавление головы
        и удаление последнего сегмента, если яблоко не съедено.
        """
        head_x, head_y = self.get_head_position()
        move_x, move_y = self.direction
        new_head = (
            (head_x + move_x * GRID_SIZE) % SCREEN_WIDTH,
            (head_y + move_y * GRID_SIZE) % SCREEN_HEIGHT
        )
        self.positions.insert(0, new_head)

        if len(self.positions) > self.length:
            self.last = self.positions.pop()
        else:
            self.last = None

    def update_direction(self):
        """Обновление направления движения змейки."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def draw(self):
        """Отрисовка змейки"""
        if self.is_full_redraw:
            # Если нужно полностью перерисовать (сброс или старт)
            screen.fill(BOARD_BACKGROUND_COLOR)
            for position in self.positions:
                self.draw_cell(position)
            self.is_full_redraw = False
            self.last = None
        else:
            # Частичная отрисовка: только новая голова
            if self.last is not None:
                # Затираем старый хвост
                self.draw_cell(self.last, BOARD_BACKGROUND_COLOR)
                self.last = None

        self.draw_cell(self.positions[0])

    def reset(self):
        """Столкновение змейки с самой собой."""
        self.length = 1
        self.positions = [SCREEN_CENTER]
        self.direction = choice([UP, DOWN, LEFT, RIGHT])
        self.next_direction = None
        self.last = None
        self.is_full_redraw = True


def handle_keys(game_object):
    """Обработка нажатия клавиш для изменения направления движения."""
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            raise SystemExit
        if event.type == pg.KEYDOWN:
            if event.key == pg.K_UP and game_object.direction != DOWN:
                game_object.next_direction = UP
            elif event.key == pg.K_DOWN and game_object.direction != UP:
                game_object.next_direction = DOWN
            elif event.key == pg.K_LEFT and game_object.direction != RIGHT:
                game_object.next_direction = LEFT
            elif event.key == pg.K_RIGHT and game_object.direction != LEFT:
                game_object.next_direction = RIGHT


def main():
    """Управление обновлением игры."""
    # Инициализация PyGame:
    pg.init()
    snake = Snake()
    apple = Apple(occupied_positions=snake.positions)

    while True:
        handle_keys(snake)
        snake.update_direction()
        snake.move()

        if snake.get_head_position() == apple.position:
            snake.length += 1  # увеличиваем длину
            apple = Apple(occupied_positions=snake.positions)

        elif snake.get_head_position() in snake.positions[1:]:
            snake.reset()
            apple = Apple(occupied_positions=snake.positions)

        # Рисуем обновлённую змейку и яблоко
        snake.draw()
        apple.draw()

        # Обновление экрана
        pg.display.flip()
        clock.tick(SPEED)


if __name__ == '__main__':
    main()
