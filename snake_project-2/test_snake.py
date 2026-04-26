"""
Unit tests for Snake Game
Run: python -m unittest test_snake.py
"""

import unittest
from game import (
    Snake, Food, BonusFood, Board, ScoreManager,
    Direction, Segment
)


class TestSegment(unittest.TestCase):
    def test_position(self):
        s = Segment(3, 5)
        self.assertEqual(s.position(), (3, 5))


class TestSnake(unittest.TestCase):

    def setUp(self):
        self.snake = Snake(10, 10)

    def test_initial_length(self):
        self.assertEqual(self.snake.length(), 3)

    def test_initial_direction(self):
        self.assertEqual(self.snake.direction, Direction.RIGHT)

    def test_alive_on_creation(self):
        self.assertTrue(self.snake.alive)

    def test_die(self):
        self.snake.die()
        self.assertFalse(self.snake.alive)

    def test_move_right(self):
        old_head_x = self.snake.head.x
        self.snake.update()
        self.assertEqual(self.snake.head.x, old_head_x + 1)

    def test_grow_increases_length(self):
        self.snake.grow()
        self.assertEqual(self.snake.length(), 4)

    def test_set_direction_ignores_opposite(self):
        """Snake going RIGHT cannot immediately go LEFT."""
        self.snake.set_direction(Direction.LEFT)
        self.snake.update()
        # Direction should remain RIGHT (no 180 turn)
        self.assertEqual(self.snake.direction, Direction.RIGHT)

    def test_set_direction_valid(self):
        self.snake.set_direction(Direction.UP)
        self.snake.update()
        self.assertEqual(self.snake.direction, Direction.UP)

    def test_occupies(self):
        head = self.snake.head
        self.assertTrue(self.snake.occupies(head.x, head.y))
        self.assertFalse(self.snake.occupies(0, 0))

    def test_no_self_collision_initially(self):
        self.assertFalse(self.snake.self_collision())


class TestFood(unittest.TestCase):

    def test_food_points(self):
        f = Food(5, 5)
        self.assertEqual(f.get_points(), 1)

    def test_food_render(self):
        f = Food(5, 5)
        self.assertEqual(f.render(), "*")

    def test_bonus_food_points(self):
        b = BonusFood(5, 5)
        self.assertEqual(b.get_points(), 3)

    def test_bonus_food_render(self):
        b = BonusFood(5, 5)
        self.assertEqual(b.render(), "$")

    def test_bonus_food_not_expired_immediately(self):
        b = BonusFood(5, 5)
        self.assertFalse(b.is_expired())


class TestScoreManager(unittest.TestCase):

    def setUp(self):
        # Reset singleton score before each test
        ScoreManager._instance = None

    def test_singleton(self):
        s1 = ScoreManager()
        s2 = ScoreManager()
        self.assertIs(s1, s2)

    def test_initial_score(self):
        sm = ScoreManager()
        sm.reset()
        self.assertEqual(sm.get(), 0)

    def test_add_score(self):
        sm = ScoreManager()
        sm.reset()
        sm.add(5)
        self.assertEqual(sm.get(), 5)

    def test_reset(self):
        sm = ScoreManager()
        sm.add(10)
        sm.reset()
        self.assertEqual(sm.get(), 0)


class TestBoard(unittest.TestCase):

    def setUp(self):
        self.board = Board(20, 10)
        self.snake = Snake(10, 5)
        self.board.set_snake(self.snake)

    def test_wall_detection_top(self):
        self.assertTrue(self.board.is_wall(5, 0))

    def test_wall_detection_left(self):
        self.assertTrue(self.board.is_wall(0, 5))

    def test_no_wall_inside(self):
        self.assertFalse(self.board.is_wall(5, 5))

    def test_set_food(self):
        food = Food(3, 3)
        self.board.set_food(food)
        self.assertEqual(self.board.food, food)

    def test_remove_bonus_food(self):
        bonus = BonusFood(5, 5)
        self.board.set_bonus_food(bonus)
        self.board.remove_bonus_food()
        self.assertIsNone(self.board.bonus_food)

    def test_random_free_position_in_bounds(self):
        for _ in range(20):
            x, y = self.board.random_free_position()
            self.assertFalse(self.board.is_wall(x, y))


if __name__ == "__main__":
    unittest.main()
