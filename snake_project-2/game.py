"""
Snake Game - Terminal Mode
OOP Coursework 2026
"""

import os
import sys
import time
import random
import threading
from abc import ABC, abstractmethod
from enum import Enum


# ─────────────────────────────────────────────
# Enums
# ─────────────────────────────────────────────

class Direction(Enum):
    UP = "UP"
    DOWN = "DOWN"
    LEFT = "LEFT"
    RIGHT = "RIGHT"


# ─────────────────────────────────────────────
# Abstraction – abstract base class
# ─────────────────────────────────────────────

class GameObject(ABC):
    """Abstract base class for all game objects."""

    def __init__(self, x: int, y: int):
        self._x = x  # Encapsulation: protected attributes
        self._y = y

    @property
    def x(self) -> int:
        return self._x

    @property
    def y(self) -> int:
        return self._y

    @abstractmethod
    def render(self) -> str:
        """Return character representation of the object."""
        pass

    @abstractmethod
    def update(self):
        """Update object state."""
        pass


# ─────────────────────────────────────────────
# Inheritance + Encapsulation – Food classes
# ─────────────────────────────────────────────

class Food(GameObject):
    """Base food class."""

    SYMBOL = "*"

    def __init__(self, x: int, y: int):
        super().__init__(x, y)

    def render(self) -> str:
        return self.SYMBOL

    def update(self):
        pass  # Food does not move

    def get_points(self) -> int:
        return 1


class BonusFood(Food):
    """Bonus food worth more points – Inheritance from Food."""

    SYMBOL = "$"

    def __init__(self, x: int, y: int):
        super().__init__(x, y)
        self.__spawn_time = time.time()  # Encapsulation: private attribute
        self.__lifetime = 8.0  # seconds

    def get_points(self) -> int:
        return 3

    def is_expired(self) -> bool:
        return (time.time() - self.__spawn_time) > self.__lifetime


# ─────────────────────────────────────────────
# Composition – Snake is composed of segments
# ─────────────────────────────────────────────

class Segment:
    """A single segment of the snake body (used in composition)."""

    def __init__(self, x: int, y: int):
        self.x = x
        self.y = y

    def position(self) -> tuple:
        return (self.x, self.y)


class Snake(GameObject):
    """Snake – composed of Segment objects (Composition)."""

    HEAD_SYMBOL = "O"
    BODY_SYMBOL = "o"

    def __init__(self, start_x: int, start_y: int):
        super().__init__(start_x, start_y)
        # Composition: Snake owns its segments
        self.__segments = [
            Segment(start_x, start_y),
            Segment(start_x - 1, start_y),
            Segment(start_x - 2, start_y),
        ]
        self.__direction = Direction.RIGHT
        self.__next_direction = Direction.RIGHT
        self.__alive = True

    # Encapsulation: public interface via properties
    @property
    def alive(self) -> bool:
        return self.__alive

    @property
    def direction(self) -> Direction:
        return self.__direction

    @property
    def head(self) -> Segment:
        return self.__segments[0]

    @property
    def body(self) -> list:
        return self.__segments[1:]

    @property
    def all_segments(self) -> list:
        return list(self.__segments)

    def length(self) -> int:
        return len(self.__segments)

    def set_direction(self, new_dir: Direction):
        """Prevent 180-degree turns."""
        opposites = {
            Direction.UP: Direction.DOWN,
            Direction.DOWN: Direction.UP,
            Direction.LEFT: Direction.RIGHT,
            Direction.RIGHT: Direction.LEFT,
        }
        if new_dir != opposites.get(self.__direction):
            self.__next_direction = new_dir

    def update(self):
        """Move snake one step."""
        self.__direction = self.__next_direction
        head = self.__segments[0]

        moves = {
            Direction.UP:    (head.x, head.y - 1),
            Direction.DOWN:  (head.x, head.y + 1),
            Direction.LEFT:  (head.x - 1, head.y),
            Direction.RIGHT: (head.x + 1, head.y),
        }
        nx, ny = moves[self.__direction]
        self.__segments.insert(0, Segment(nx, ny))
        self.__segments.pop()
        self._x = nx
        self._y = ny

    def grow(self):
        """Append a new segment at the tail."""
        tail = self.__segments[-1]
        self.__segments.append(Segment(tail.x, tail.y))

    def die(self):
        self.__alive = False

    def render(self) -> str:
        return self.HEAD_SYMBOL

    def occupies(self, x: int, y: int) -> bool:
        return any(s.x == x and s.y == y for s in self.__segments)

    def self_collision(self) -> bool:
        head = self.__segments[0]
        return any(
            s.x == head.x and s.y == head.y
            for s in self.__segments[1:]
        )


# ─────────────────────────────────────────────
# Singleton Pattern – ScoreManager
# ─────────────────────────────────────────────

class ScoreManager:
    """
    Singleton: Only ONE ScoreManager instance exists during the game.
    Responsible for tracking the current score.
    """

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.__score = 0
        return cls._instance

    def add(self, points: int):
        self.__score += points

    def reset(self):
        self.__score = 0

    def get(self) -> int:
        return self.__score


# ─────────────────────────────────────────────
# Aggregation – Board aggregates GameObjects
# ─────────────────────────────────────────────

class Board:
    """
    Board manages the game area and aggregates game objects.
    Aggregation: Board references Snake and Food but does not own them.
    """

    def __init__(self, width: int, height: int):
        self.__width = width
        self.__height = height
        # Aggregation: board holds references, not ownership
        self.__snake: Snake = None
        self.__food: Food = None
        self.__bonus_food: BonusFood = None

    @property
    def width(self) -> int:
        return self.__width

    @property
    def height(self) -> int:
        return self.__height

    def set_snake(self, snake: Snake):
        self.__snake = snake

    def set_food(self, food: Food):
        self.__food = food

    def set_bonus_food(self, bonus: BonusFood):
        self.__bonus_food = bonus

    def remove_bonus_food(self):
        self.__bonus_food = None

    def is_wall(self, x: int, y: int) -> bool:
        return x <= 0 or y <= 0 or x >= self.__width - 1 or y >= self.__height - 1

    def random_free_position(self) -> tuple:
        while True:
            x = random.randint(1, self.__width - 2)
            y = random.randint(1, self.__height - 2)
            if self.__snake and not self.__snake.occupies(x, y):
                return x, y

    def render(self) -> str:
        """Build the board string frame."""
        grid = {}

        if self.__food:
            grid[(self.__food.x, self.__food.y)] = self.__food.render()

        if self.__bonus_food:
            grid[(self.__bonus_food.x, self.__bonus_food.y)] = self.__bonus_food.render()

        if self.__snake:
            for seg in self.__snake.body:
                grid[(seg.x, seg.y)] = Snake.BODY_SYMBOL
            head = self.__snake.head
            grid[(head.x, head.y)] = Snake.HEAD_SYMBOL

        lines = []
        for y in range(self.__height):
            row = []
            for x in range(self.__width):
                if y == 0 or y == self.__height - 1:
                    row.append("─")
                elif x == 0 or x == self.__width - 1:
                    row.append("│")
                else:
                    row.append(grid.get((x, y), " "))
            lines.append("".join(row))
        return "\n".join(lines)

    @property
    def food(self):
        return self.__food

    @property
    def bonus_food(self):
        return self.__bonus_food

    @property
    def snake(self):
        return self.__snake


# ─────────────────────────────────────────────
# Polymorphism – Renderer base + implementations
# ─────────────────────────────────────────────

class Renderer(ABC):
    """Abstract renderer – Polymorphism."""

    @abstractmethod
    def draw(self, board: Board, score: int, high_score: int):
        pass


class TerminalRenderer(Renderer):
    """Concrete renderer for terminal output."""

    def draw(self, board: Board, score: int, high_score: int):
        os.system("cls" if os.name == "nt" else "clear")
        print(board.render())
        print(f"  Score: {score}   High Score: {high_score}")
        print("  Controls: W A S D  |  Q – quit")


# ─────────────────────────────────────────────
# Game Controller
# ─────────────────────────────────────────────

class GameController:
    """Orchestrates game logic."""

    BOARD_W = 40
    BOARD_H = 20
    SPEED = 0.15  # seconds per tick
    BONUS_CHANCE = 0.15  # probability after eating food

    def __init__(self, player_name: str):
        self.__player_name = player_name
        self.__board = Board(self.BOARD_W, self.BOARD_H)
        self.__score_manager = ScoreManager()
        self.__renderer = TerminalRenderer()
        self.__running = False
        self.__high_score = 0
        self.__bonus_timer = 0

    def __spawn_food(self):
        x, y = self.__board.random_free_position()
        self.__board.set_food(Food(x, y))

    def __spawn_bonus(self):
        x, y = self.__board.random_free_position()
        self.__board.set_bonus_food(BonusFood(x, y))

    def __setup(self):
        self.__score_manager.reset()
        cx, cy = self.BOARD_W // 2, self.BOARD_H // 2
        snake = Snake(cx, cy)
        self.__board.set_snake(snake)
        self.__spawn_food()

    def __handle_input(self):
        """Non-blocking key reader (cross-platform best-effort)."""
        try:
            import msvcrt  # Windows
            while self.__running:
                if msvcrt.kbhit():
                    key = msvcrt.getch().decode("utf-8").lower()
                    self.__apply_key(key)
                time.sleep(0.05)
        except ImportError:
            import tty
            import termios
            fd = sys.stdin.fileno()
            old = termios.tcgetattr(fd)
            try:
                tty.setraw(fd)
                while self.__running:
                    ch = sys.stdin.read(1).lower()
                    self.__apply_key(ch)
            finally:
                termios.tcsetattr(fd, termios.TCSADRAIN, old)

    def __apply_key(self, key: str):
        snake = self.__board.snake
        mapping = {
            "w": Direction.UP,
            "s": Direction.DOWN,
            "a": Direction.LEFT,
            "d": Direction.RIGHT,
        }
        if key in mapping:
            snake.set_direction(mapping[key])
        elif key == "q":
            self.__running = False

    def run(self) -> int:
        """Main game loop. Returns final score."""
        self.__setup()
        self.__running = True

        input_thread = threading.Thread(target=self.__handle_input, daemon=True)
        input_thread.start()

        score_manager = self.__score_manager
        board = self.__board

        while self.__running:
            snake = board.snake
            snake.update()

            head = snake.head

            # Wall collision
            if board.is_wall(head.x, head.y):
                snake.die()
                break

            # Self collision
            if snake.self_collision():
                snake.die()
                break

            # Food collision
            food = board.food
            if food and head.x == food.x and head.y == food.y:
                snake.grow()
                score_manager.add(food.get_points())
                self.__spawn_food()
                if random.random() < self.BONUS_CHANCE and not board.bonus_food:
                    self.__spawn_bonus()

            # Bonus food
            bonus = board.bonus_food
            if bonus:
                if head.x == bonus.x and head.y == bonus.y:
                    snake.grow()
                    score_manager.add(bonus.get_points())
                    board.remove_bonus_food()
                elif bonus.is_expired():
                    board.remove_bonus_food()

            score = score_manager.get()
            if score > self.__high_score:
                self.__high_score = score

            self.__renderer.draw(board, score, self.__high_score)
            time.sleep(self.SPEED)

        self.__running = False
        return score_manager.get()

    @property
    def player_name(self) -> str:
        return self.__player_name
