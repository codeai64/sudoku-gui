import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
GUI_DIR = ROOT / 'sudoku-gui'
if str(GUI_DIR) not in sys.path:
    sys.path.insert(0, str(GUI_DIR))

from sudoku_core.sudoku import generate_puzzle, format_grid, is_valid_move, copy_grid


def print_board(grid):
    print(format_grid(grid))


def play():
    puzzle = generate_puzzle(removals=40)
    board = copy_grid(puzzle)
    print('--- Sudoku Básico ---')
    while True:
        print_board(board)
        command = input('Ingresa fila,columna,valor o "salir": ').strip().lower()
        if command == 'salir':
            print('Juego terminado.')
            break
        try:
            parts = [int(x) for x in command.split(',')]
            if len(parts) != 3:
                raise ValueError
            row, col, value = parts
            row -= 1
            col -= 1
            if not is_valid_move(board, row, col, value):
                print('Movimiento inválido. Revisa fila, columna y valor.')
                continue
            board[row][col] = value
            if all(all(cell != 0 for cell in row) for row in board):
                print_board(board)
                print('¡Felicidades! Has completado el Sudoku.')
                break
        except ValueError:
            print('Entrada incorrecta. Usa el formato: fila,columna,valor')


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]
    if '--cli' in argv:
        play()
    else:
        try:
            from sudoku_gui.desktop_tkinter_gui import run as run_gui
        except ImportError as exc:
            print('No se pudo iniciar la interfaz gráfica. Asegúrate de tener instalado tkinter.')
            print('Error:', exc)
            print('Ejecutando la versión de consola en su lugar...')
            play()
            return
        run_gui()


if __name__ == '__main__':
    main()
