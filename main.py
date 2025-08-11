from kivy.app import App
from kivy.uix.widget import Widget
from kivy.clock import Clock
from kivy.graphics import Rectangle, Color
from kivy.core.window import Window
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.popup import Popup
import random

# Настройки игрового поля
CELL_SIZE = 30
GRID_WIDTH = 10
GRID_HEIGHT = 20

# Цвета для фигур (R, G, B)
COLORS = [
    (0, 1, 1),    # Cyan - I
    (0, 0, 1),    # Blue - J
    (1, 0.647, 0),# Orange - L
    (1, 1, 0),    # Yellow - O
    (0, 1, 0),    # Green - S
    (0.502, 0, 0.502), # Purple - T
    (1, 0, 0)     # Red - Z
]

# Фигуры, заданные как список координат (x,y) относительно центра вращения
FIGURES = [
    # I
    [[(0,1), (1,1), (2,1), (3,1)],
     [(2,0), (2,1), (2,2), (2,3)]],
    # J
    [[(0,0), (0,1), (1,1), (2,1)],
     [(1,0), (2,0), (1,1), (1,2)],
     [(0,1), (1,1), (2,1), (2,2)],
     [(1,0), (1,1), (0,2), (1,2)]],
    # L
    [[(2,0), (0,1), (1,1), (2,1)],
     [(1,0), (1,1), (1,2), (2,2)],
     [(0,1), (1,1), (2,1), (0,2)],
     [(0,0), (1,0), (1,1), (1,2)]],
    # O
    [[(1,0), (2,0), (1,1), (2,1)]],
    # S
    [[(1,0), (2,0), (0,1), (1,1)],
     [(1,0), (1,1), (2,1), (2,2)]],
    # T
    [[(1,0), (0,1), (1,1), (2,1)],
     [(1,0), (1,1), (2,1), (1,2)],
     [(0,1), (1,1), (2,1), (1,2)],
     [(1,0), (0,1), (1,1), (1,2)]],
    # Z
    [[(0,0), (1,0), (1,1), (2,1)],
     [(2,0), (1,1), (2,1), (1,2)]]
]

class Tetromino:
    def __init__(self, figure_index):
        self.figure_index = figure_index
        self.rotation = 0
        self.position = [3, GRID_HEIGHT - 2]  # Стартовая позиция чуть ниже вершины
        self.blocks = FIGURES[figure_index]
        self.color = COLORS[figure_index]

    def get_cells(self):
        shape = self.blocks[self.rotation]
        cells = [(x + self.position[0], y + self.position[1]) for x, y in shape]
        return cells

    def rotate(self, grid):
        next_rotation = (self.rotation + 1) % len(self.blocks)
        shape = self.blocks[next_rotation]
        cells = [(x + self.position[0], y + self.position[1]) for x, y in shape]
        if all(0 <= x < GRID_WIDTH and 0 <= y < GRID_HEIGHT and grid[y][x] is None for x, y in cells):
            self.rotation = next_rotation
            return True
        return False

    def move(self, dx, dy, grid):
        new_pos = [self.position[0] + dx, self.position[1] + dy]
        cells = [(x + new_pos[0], y + new_pos[1]) for x, y in self.blocks[self.rotation]]
        if all(0 <= x < GRID_WIDTH and 0 <= y < GRID_HEIGHT and grid[y][x] is None for x, y in cells):
            self.position = new_pos
            return True
        return False


class TetrisWidget(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.grid = [[None for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        self.current_tetromino = Tetromino(random.randint(0, len(FIGURES) - 1))
        self.next_tetromino = Tetromino(random.randint(0, len(FIGURES) - 1))
        self.drop_interval = 0.5  # seconds
        self.score = 0
        self.game_over = False
        self.paused = False
        self._update_event = Clock.schedule_interval(self.update, self.drop_interval)

    def pause(self):
        if not self.paused:
            self.paused = True
            if self._update_event:
                self._update_event.cancel()
                self._update_event = None

    def resume(self):
        if self.paused:
            self.paused = False
            if not self._update_event:
                self._update_event = Clock.schedule_interval(self.update, self.drop_interval)

    def pause_game(self):
        if not self.game_over and not self.paused:
            self.pause()
            self.show_pause_menu()

    def restart_game(self, *args):
        self.game_over = False
        self.paused = False
        self.grid = [[None for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        self.current_tetromino = Tetromino(random.randint(0, len(FIGURES) - 1))
        self.next_tetromino = Tetromino(random.randint(0, len(FIGURES) - 1))
        self.score = 0
        self.draw()
        self.resume()

    def update(self, dt):
        if self.game_over or self.paused:
            return
        moved = self.current_tetromino.move(0, -1, self.grid)
        if not moved:
            self.fix_tetromino()
        self.draw()

    def fix_tetromino(self):
        for x, y in self.current_tetromino.get_cells():
            if 0 <= x < GRID_WIDTH and 0 <= y < GRID_HEIGHT:
                self.grid[y][x] = self.current_tetromino.color
        self.clear_lines()
        self.current_tetromino = self.next_tetromino
        self.next_tetromino = Tetromino(random.randint(0, len(FIGURES) - 1))
        # Проверка на столкновение новой фигуры — Гейм овер
        if any(
            x < 0 or x >= GRID_WIDTH or y < 0 or y >= GRID_HEIGHT or self.grid[y][x] is not None
            for x, y in self.current_tetromino.get_cells()
        ):
            self.game_over = True
            self.pause()  # Останавливаем обновление при game over

    def clear_lines(self):
        new_grid = []
        cleared = 0
        for row in self.grid:
            if all(cell is not None for cell in row):
                cleared += 1
            else:
                new_grid.append(row)
        for _ in range(cleared):
            new_grid.insert(0, [None for _ in range(GRID_WIDTH)])
        self.grid = new_grid
        self.score += cleared * 100

    def draw(self):
        self.canvas.clear()
        with self.canvas:
            # Фон
            Color(0, 0, 0)
            Rectangle(pos=self.pos, size=self.size)
            # Поле
            for y in range(GRID_HEIGHT):
                for x in range(GRID_WIDTH):
                    color = self.grid[y][x]
                    if color:
                        Color(*color)
                        Rectangle(pos=(self.x + x * CELL_SIZE, self.y + y * CELL_SIZE), size=(CELL_SIZE - 1, CELL_SIZE - 1))
            # Текущая фигура
            Color(*self.current_tetromino.color)
            for x, y in self.current_tetromino.get_cells():
                if 0 <= x < GRID_WIDTH and 0 <= y < GRID_HEIGHT:
                    Rectangle(pos=(self.x + x * CELL_SIZE, self.y + y * CELL_SIZE), size=(CELL_SIZE - 1, CELL_SIZE - 1))
            # Проверка на GAME OVER
            if self.game_over:
                Color(1, 0, 0)  # Красный цвет
                label = Label(text="GAME OVER", font_size=50)
                label.pos_hint = {'center_x': 0.5, 'center_y': 0.5}
                self.add_widget(label)

    def show_pause_menu(self):
        layout = BoxLayout(orientation='vertical', spacing=10, padding=10)
        label = Label(text="Paused", font_size=50, size_hint=(1, 0.4))
        continue_button = Button(text="Continue", size_hint=(1, 0.2))
        restart_button = Button(text="Restart", size_hint=(1, 0.2))
        exit_button = Button(text="Exit", size_hint=(1, 0.2))

        layout.add_widget(label)
        layout.add_widget(continue_button)
        layout.add_widget(restart_button)
        layout.add_widget(exit_button)

        popup = Popup(title='Pause Menu', content=layout, size_hint=(0.5, 0.5), auto_dismiss=False)

        continue_button.bind(on_release=lambda x: (popup.dismiss(), self.resume()))
        restart_button.bind(on_release=lambda x: (popup.dismiss(), self.restart_game()))
        exit_button.bind(on_release=lambda x: App.get_running_app().stop())

        popup.open()


class TetrisApp(App):
    def build(self):
        root = BoxLayout(orientation='vertical')
        self.tetris_widget = TetrisWidget(size=(GRID_WIDTH * CELL_SIZE, GRID_HEIGHT * CELL_SIZE))
        root.add_widget(self.tetris_widget)

        # Кнопки управления
        controls_layout = BoxLayout(size_hint=(1, 0.1))
        left_button = Button(text="Left")
        right_button = Button(text="Right")
        down_button = Button(text="Down")
        rotate_button = Button(text="Rotate")
        pause_button = Button(text="Pause")

        left_button.bind(on_release=lambda x: self.tetris_widget.current_tetromino.move(-1, 0, self.tetris_widget.grid))
        right_button.bind(on_release=lambda x: self.tetris_widget.current_tetromino.move(1, 0, self.tetris_widget.grid))
        down_button.bind(on_release=lambda x: self.tetris_widget.current_tetromino.move(0, -1, self.tetris_widget.grid))
        rotate_button.bind(on_release=lambda x: self.tetris_widget.current_tetromino.rotate(self.tetris_widget.grid))
        pause_button.bind(on_release=lambda x: self.tetris_widget.pause_game())

        controls_layout.add_widget(left_button)
        controls_layout.add_widget(right_button)
        controls_layout.add_widget(down_button)
        controls_layout.add_widget(rotate_button)
        controls_layout.add_widget(pause_button)

        root.add_widget(controls_layout)
        return root


if __name__ == '__main__':
    Window.size = (GRID_WIDTH * CELL_SIZE, GRID_HEIGHT * CELL_SIZE + 100)
    TetrisApp().run()