import random
import sys
from pathlib import Path
import tkinter as tk
from tkinter import messagebox
from tkinter import ttk

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sudoku_core.sudoku import generate_puzzle, copy_grid, solve, is_valid_move


class SudokuGUI:
    def __init__(self, root):
        self.root = root
        self.root.title('Sudoku Moderno')
        self.root.configure(bg='#2b2f3a')
        self.root.resizable(False, False)

        self.cells = [[None for _ in range(9)] for _ in range(9)]
        self.fixed_cells = [[False for _ in range(9)] for _ in range(9)]
        self.puzzle = None
        self.solution = None
        self.selected_cell = None
        self.selected_number = None

        self.message = tk.StringVar(value='Presiona "Nuevo juego" para comenzar.')
        self.status_info = tk.StringVar(value='Claves: 0 • Dificultad: N/A')

        self._build_ui()
        self.new_game()

    def _build_ui(self):
        style = ttk.Style(self.root)
        style.theme_use('clam')
        style.configure('Accent.TButton', font=('Segoe UI', 11, 'bold'), foreground='#ffffff', background='#5c84ff')
        style.map('Accent.TButton', background=[('active', '#416bff')])
        style.configure('Secondary.TButton', font=('Segoe UI', 11), foreground='#333333', background='#e8e8e8')
        style.configure('Header.TLabel', font=('Segoe UI', 18, 'bold'), foreground='#f5f6f8', background='#2b2f3a')
        style.configure('Info.TLabel', font=('Segoe UI', 10), foreground='#cdd6f4', background='#2b2f3a')
        style.configure('SubInfo.TLabel', font=('Segoe UI', 9), foreground='#a8b4d1', background='#2b2f3a')

        header = ttk.Label(self.root, text='Sudoku Moderno', style='Header.TLabel')
        header.grid(row=0, column=0, pady=(16, 4), padx=16)

        subheader = ttk.Label(self.root, textvariable=self.status_info, style='SubInfo.TLabel')
        subheader.grid(row=1, column=0, pady=(0, 10), padx=16, sticky='w')

        board_frame = tk.Frame(self.root, bg='#1f2230', bd=2, relief='ridge')
        board_frame.grid(row=2, column=0, padx=16, pady=(0, 12))

        for r in range(9):
            for c in range(9):
                base_bg = self._default_bg(r, c)
                cell = tk.Entry(
                    board_frame,
                    width=2,
                    font=('Segoe UI', 18, 'bold'),
                    justify='center',
                    bd=0,
                    highlightthickness=1,
                    relief='flat',
                    disabledforeground='#1f2937',
                    fg='#1f2937',
                    bg=base_bg,
                    insertbackground='#1f2937'
                )
                cell.grid(row=r, column=c, padx=(0 if c % 3 else 2, 0), pady=(0 if r % 3 else 2, 0), ipady=6)
                cell.bind('<FocusIn>', self._on_focus)
                cell.bind('<FocusOut>', self._on_focus_out)
                cell.bind('<KeyRelease>', self._on_cell_change)
                cell.bind('<Button-1>', self._on_cell_click)
                self.cells[r][c] = cell

        number_frame = tk.Frame(self.root, bg='#2b2f3a')
        number_frame.grid(row=3, column=0, padx=16, pady=(0, 8), sticky='ew')
        tk.Label(number_frame, text='Selecciona un número:', bg='#2b2f3a', fg='#cdd6f4', font=('Segoe UI', 10)).pack(side='left', padx=(0, 8))
        self.number_buttons = []
        for value in range(1, 10):
            btn = tk.Button(
                number_frame,
                text=str(value),
                width=3,
                font=('Segoe UI', 11, 'bold'),
                bg='#3f4f76',
                fg='white',
                activebackground='#5c84ff',
                activeforeground='white',
                bd=0,
                command=lambda v=value: self.select_number(v)
            )
            btn.pack(side='left', padx=2, pady=2)
            self.number_buttons.append(btn)
        clear_btn = tk.Button(
            number_frame,
            text='Borrar',
            width=6,
            font=('Segoe UI', 11, 'bold'),
            bg='#ef4444',
            fg='white',
            activebackground='#f87171',
            bd=0,
            command=self.clear_selected_cell
        )
        clear_btn.pack(side='left', padx=(12, 0), pady=2)

        controls_frame = tk.Frame(self.root, bg='#2b2f3a')
        controls_frame.grid(row=4, column=0, padx=16, pady=(0, 12), sticky='ew')

        ttk.Button(controls_frame, text='Nuevo juego', command=self.new_game, style='Accent.TButton').grid(row=0, column=0, padx=6, ipadx=8)
        ttk.Button(controls_frame, text='Reiniciar', command=self.reset_board, style='Secondary.TButton').grid(row=0, column=1, padx=6, ipadx=8)
        ttk.Button(controls_frame, text='Pista', command=self.show_hint, style='Secondary.TButton').grid(row=0, column=2, padx=6, ipadx=8)
        ttk.Button(controls_frame, text='Verificar', command=self.verify_board, style='Secondary.TButton').grid(row=0, column=3, padx=6, ipadx=8)
        ttk.Button(controls_frame, text='Resolver', command=self.show_solution, style='Secondary.TButton').grid(row=0, column=4, padx=6, ipadx=8)
        ttk.Button(controls_frame, text='Salir', command=self.root.quit, style='Secondary.TButton').grid(row=0, column=5, padx=6, ipadx=8)

        status_frame = tk.Frame(self.root, bg='#232636')
        status_frame.grid(row=5, column=0, padx=16, pady=(0, 16), sticky='ew')
        self.status_label = ttk.Label(status_frame, textvariable=self.message, style='Info.TLabel', anchor='w')
        self.status_label.pack(fill='x', padx=10, pady=10)

    def new_game(self):
        self.puzzle = generate_puzzle(removals=40)
        self.solution = copy_grid(self.puzzle)
        if not solve(self.solution):
            messagebox.showerror('Error', 'No se pudo generar la solución del juego.')
            return
        self._fill_board(self.puzzle)
        self._update_status_info()
        self.message.set('Juego generado. Completa el Sudoku.')

    def reset_board(self):
        if self.puzzle is None:
            return
        self._fill_board(self.puzzle)
        self.message.set('Tablero reiniciado al estado inicial.')
        self._update_status_info()

    def _fill_board(self, puzzle):
        self.fixed_cells = [[False for _ in range(9)] for _ in range(9)]
        for r in range(9):
            for c in range(9):
                cell = self.cells[r][c]
                original_bg = self._default_bg(r, c)
                value = puzzle[r][c]
                cell.config(state='normal', bg=original_bg, fg='#1f2937')
                cell.delete(0, tk.END)
                if value != 0:
                    cell.insert(0, str(value))
                    cell.config(state='readonly', readonlybackground=original_bg, disabledforeground='#1f2937')
                    self.fixed_cells[r][c] = True
                else:
                    cell.config(state='normal')
        self._refresh_board_display()

    def _default_bg(self, row, col):
        return '#ffffff' if ((row // 3) + (col // 3)) % 2 == 0 else '#f1f4ff'

    def _read_board(self):
        board = [[0 for _ in range(9)] for _ in range(9)]
        for r in range(9):
            for c in range(9):
                text = self.cells[r][c].get().strip()
                if text.isdigit() and 1 <= int(text) <= 9:
                    board[r][c] = int(text)
        return board

    def _on_focus(self, event):
        self._refresh_board_display()
        widget = event.widget
        for r in range(9):
            for c in range(9):
                if self.cells[r][c] is widget:
                    widget.config(bg='#c7d2fe')
                    self.selected_cell = (r, c)
                    return

    def _on_focus_out(self, event):
        self._refresh_board_display()

    def _on_cell_change(self, event=None, widget=None):
        if event is not None:
            widget = event.widget
        board = self._read_board()
        if widget is None:
            return
        for r in range(9):
            for c in range(9):
                cell = self.cells[r][c]
                if cell is widget:
                    if self.fixed_cells[r][c]:
                        self.message.set('No puedes cambiar una celda fija.')
                        self._refresh_board_display(board)
                        return
                    value = cell.get().strip()
                    if value == '':
                        self.message.set('')
                        self._refresh_board_display(board)
                        return
                    if not value.isdigit() or not (1 <= int(value) <= 9):
                        cell.delete(0, tk.END)
                        self.message.set('Usa números del 1 al 9.')
                        self._refresh_board_display(board)
                        return
                    num = int(value)
                    if self._is_conflict(board, r, c, num):
                        self.message.set(f'Conflictivo en fila {r+1}, columna {c+1}.')
                    else:
                        self.message.set('')
                    self._refresh_board_display(board)
                    return

    def _is_conflict(self, board, row, col, value):
        board[row][col] = 0
        return not is_valid_move(board, row, col, value)

    def _refresh_board_display(self, board=None):
        if board is None:
            board = self._read_board()
        for r in range(9):
            for c in range(9):
                cell = self.cells[r][c]
                original_bg = self._default_bg(r, c)
                value = board[r][c]
                if self.selected_cell == (r, c):
                    selected_bg = '#c7d2fe'
                    if self.fixed_cells[r][c]:
                        cell.config(state='readonly', readonlybackground=selected_bg, disabledforeground='#1f2937', bg=selected_bg)
                    else:
                        cell.config(state='normal', bg=selected_bg)
                    continue
                if self.fixed_cells[r][c]:
                    if self.selected_number and value == self.selected_number and value != 0:
                        cell.config(state='readonly', readonlybackground='#fde68a', disabledforeground='#1f2937', bg='#fde68a')
                    else:
                        cell.config(state='readonly', readonlybackground=original_bg, disabledforeground='#1f2937', bg=original_bg)
                    continue
                if value == 0:
                    cell.config(state='normal', bg=original_bg)
                elif self.selected_number and value == self.selected_number:
                    cell.config(state='normal', bg='#fde68a')
                elif self._is_conflict(board, r, c, value):
                    cell.config(state='normal', bg='#fed7d7')
                else:
                    cell.config(state='normal', bg='#d1fae5')

    def select_number(self, number):
        if self.selected_number == number:
            self.selected_number = None
            self.message.set(f'Número {number} deseleccionado. Ya no se resaltan coincidencias.')
        else:
            self.selected_number = number
            self.message.set(f'Número {number} seleccionado. Se resaltarán todas las coincidencias en el tablero.')
        self._refresh_number_buttons()
        self._refresh_board_display()

    def _refresh_number_buttons(self):
        for btn in self.number_buttons:
            value = int(btn['text'])
            if value == self.selected_number:
                btn.config(bg='#fde68a', fg='#1f2937')
            else:
                btn.config(bg='#3f4f76', fg='white')

    def _on_cell_click(self, event):
        widget = event.widget
        for r in range(9):
            for c in range(9):
                if self.cells[r][c] is widget:
                    self.selected_cell = (r, c)
                    widget.focus_set()
                    if self.selected_number is not None and not self.fixed_cells[r][c]:
                        widget.delete(0, tk.END)
                        widget.insert(0, str(self.selected_number))
                        self._on_cell_change(widget=widget)
                    else:
                        self.message.set('Celda seleccionada. Elige un número o escribe directamente.')
                        self._refresh_board_display()
                    return

    def clear_selected_cell(self):
        if self.selected_cell is None:
            self.message.set('Selecciona una celda para borrar.')
            return
        r, c = self.selected_cell
        if self.fixed_cells[r][c]:
            self.message.set('No puedes borrar una celda fija.')
            return
        cell = self.cells[r][c]
        cell.delete(0, tk.END)
        self.message.set(f'Celda {r+1},{c+1} borrada.')
        self._refresh_board_display(self._read_board())

    def _update_status_info(self):
        if self.puzzle is None:
            return
        clues = sum(1 for row in self.puzzle for value in row if value != 0)
        difficulty = self._get_difficulty(clues)
        self.status_info.set(f'Claves: {clues} • Dificultad: {difficulty}')

    def _get_difficulty(self, clues):
        if clues >= 45:
            return 'Fácil'
        if clues >= 38:
            return 'Medio'
        return 'Difícil'

    def verify_board(self):
        board = self._read_board()
        for r in range(9):
            for c in range(9):
                value = board[r][c]
                if value == 0:
                    messagebox.showinfo('Verificar', 'El tablero aún no está completo.')
                    return
                board[r][c] = 0
                if not is_valid_move(board, r, c, value):
                    messagebox.showwarning('Verificar', 'El tablero contiene errores.')
                    self._refresh_board_display(board)
                    return
                board[r][c] = value
        messagebox.showinfo('Verificar', '¡El Sudoku está completo y es válido!')
        self.message.set('¡Sudoku completado correctamente!')

    def show_solution(self):
        self._fill_board(self.solution)
        self.message.set('Solución mostrada. Inicia un nuevo juego para volver a jugar.')

    def show_hint(self):
        board = self._read_board()
        empty_cells = [(r, c) for r in range(9) for c in range(9) if board[r][c] == 0]
        if not empty_cells:
            messagebox.showinfo('Pista', 'El tablero ya está completo.')
            return
        row, col = random.choice(empty_cells)
        self.puzzle[row][col] = self.solution[row][col]
        self.fixed_cells[row][col] = True
        self._fill_board(self.puzzle)
        self.message.set(f'Pista usada en fila {row+1}, columna {col+1}.')


def run():
    root = tk.Tk()
    app = SudokuGUI(root)
    root.mainloop()
