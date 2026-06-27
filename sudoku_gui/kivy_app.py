import random
import sys
from pathlib import Path
from kivy.app import App
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.popup import Popup
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.core.window import Window

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sudoku_core.sudoku import generate_puzzle, copy_grid, solve, is_valid_move


class SudokuCell(TextInput):
    def __init__(self, row, col, **kwargs):
        super().__init__(**kwargs)
        self.row = row
        self.col = col
        self.multiline = False
        self.font_size = 32
        self.halign = 'center'
        self.valign = 'middle'
        self.write_tab = False
        self.input_filter = 'int'
        self.max_text_length = 1
        self.background_color = (1, 1, 1, 1)
        self.foreground_color = (0, 0, 0, 1)
        self.readonly = False

    def insert_text(self, substring, from_undo=False):
        if substring.isdigit() and 1 <= int(substring) <= 9:
            return super().insert_text(substring, from_undo=from_undo)
        return ''


class SudokuGrid(GridLayout):
    def __init__(self, controller, **kwargs):
        super().__init__(**kwargs)
        self.controller = controller
        self.cols = 9
        self.spacing = 2
        self.padding = 2
        self.cells = [[None for _ in range(9)] for _ in range(9)]
        for r in range(9):
            for c in range(9):
                cell = SudokuCell(r, c)
                cell.bind(on_text_validate=self.controller.on_cell_enter)
                cell.bind(focus=self.controller.on_cell_focus)
                self.cells[r][c] = cell
                self.add_widget(cell)

    def fill_board(self, puzzle):
        for r in range(9):
            for c in range(9):
                cell = self.cells[r][c]
                value = puzzle[r][c]
                cell.text = str(value) if value != 0 else ''
                cell.readonly = value != 0
                cell.background_color = (0.9, 0.9, 0.9, 1) if value != 0 else (1, 1, 1, 1)

    def read_board(self):
        board = [[0 for _ in range(9)] for _ in range(9)]
        for r in range(9):
            for c in range(9):
                text = self.cells[r][c].text.strip()
                if text.isdigit():
                    board[r][c] = int(text)
        return board


class SudokuController:
    def __init__(self, app):
        self.app = app
        self.puzzle = None
        self.solution = None

    def new_game(self):
        self.puzzle = generate_puzzle(removals=40)
        self.solution = copy_grid(self.puzzle)
        if not solve(self.solution):
            self.app.show_alert('Error', 'No se pudo generar el sudoku.')
            return
        self.app.grid.fill_board(self.puzzle)
        self.app.set_status('Juego generado.')

    def on_cell_enter(self, instance):
        self.validate_cell(instance)

    def on_cell_focus(self, instance, value):
        if not value:
            self.validate_cell(instance)

    def validate_cell(self, instance):
        if instance.readonly or instance.text == '':
            return
        row, col = instance.row, instance.col
        try:
            number = int(instance.text)
        except ValueError:
            instance.text = ''
            return
        board = self.app.grid.read_board()
        board[row][col] = 0
        if not is_valid_move(board, row, col, number):
            self.app.show_alert('Error', f'Valor inválido en fila {row+1}, columna {col+1}.')
            instance.text = ''

    def show_solution(self):
        self.app.grid.fill_board(self.solution)
        self.app.set_status('Solución mostrada.')

    def show_hint(self):
        board = self.app.grid.read_board()
        empty_cells = [(r, c) for r in range(9) for c in range(9) if board[r][c] == 0]
        if not empty_cells:
            self.app.show_alert('Aviso', 'El tablero ya está completo.')
            return
        row, col = random.choice(empty_cells)
        self.puzzle[row][col] = self.solution[row][col]
        self.app.grid.fill_board(self.puzzle)
        self.app.set_status(f'Pista: fila {row+1}, columna {col+1}.')


class SudokuAndroidApp(App):
    def build(self):
        self.controller = SudokuController(self)
        root = BoxLayout(orientation='vertical', padding=10, spacing=10)
        self.grid = SudokuGrid(self.controller)
        buttons = BoxLayout(size_hint=(1, 0.15), spacing=8)
        actions = [
            ('Nuevo', self.controller.new_game),
            ('Pista', self.controller.show_hint),
            ('Solución', self.controller.show_solution),
        ]
        for label, callback in actions:
            buttons.add_widget(Button(text=label, on_release=lambda inst, cb=callback: cb()))
        self.status = Label(text='Presiona Nuevo para iniciar', size_hint=(1, 0.1))
        root.add_widget(self.grid)
        root.add_widget(buttons)
        root.add_widget(self.status)
        self.controller.new_game()
        return root

    def show_alert(self, title, message):
        popup = Popup(title=title, content=Label(text=message), size_hint=(0.8, 0.4))
        popup.open()

    def set_status(self, text):
        self.status.text = text


def run():
    SudokuAndroidApp().run()
