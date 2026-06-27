import random
from copy import deepcopy

SIZE = 9
SUBGRID = 3


def _valid_in_block(grid, row, col, value):
    for c in range(SIZE):
        if grid[row][c] == value:
            return False
    for r in range(SIZE):
        if grid[r][col] == value:
            return False
    start_row = (row // SUBGRID) * SUBGRID
    start_col = (col // SUBGRID) * SUBGRID
    for r in range(start_row, start_row + SUBGRID):
        for c in range(start_col, start_col + SUBGRID):
            if grid[r][c] == value:
                return False
    return True


def find_empty(grid):
    for r in range(SIZE):
        for c in range(SIZE):
            if grid[r][c] == 0:
                return r, c
    return None


def solve(grid):
    empty = find_empty(grid)
    if not empty:
        return True
    row, col = empty
    for value in range(1, SIZE + 1):
        if _valid_in_block(grid, row, col, value):
            grid[row][col] = value
            if solve(grid):
                return True
            grid[row][col] = 0
    return False


def is_valid_move(grid, row, col, value):
    if not (0 <= row < SIZE and 0 <= col < SIZE and 1 <= value <= SIZE):
        return False
    if grid[row][col] != 0:
        return False
    return _valid_in_block(grid, row, col, value)


def generate_full_grid():
    grid = [[0] * SIZE for _ in range(SIZE)]
    values = list(range(1, SIZE + 1))
    def fill_cell(pos=0):
        if pos == SIZE * SIZE:
            return True
        row, col = divmod(pos, SIZE)
        random.shuffle(values)
        for value in values:
            if _valid_in_block(grid, row, col, value):
                grid[row][col] = value
                if fill_cell(pos + 1):
                    return True
                grid[row][col] = 0
        return False
    fill_cell()
    return grid


def remove_cells(grid, removals=40):
    puzzle = deepcopy(grid)
    attempts = 0
    while removals > 0 and attempts < SIZE * SIZE * 5:
        row = random.randrange(SIZE)
        col = random.randrange(SIZE)
        if puzzle[row][col] == 0:
            attempts += 1
            continue
        backup = puzzle[row][col]
        puzzle[row][col] = 0
        test_grid = deepcopy(puzzle)
        if not _has_unique_solution(test_grid):
            puzzle[row][col] = backup
            attempts += 1
            continue
        removals -= 1
    return puzzle


def _count_solutions(grid, limit=2):
    empty = find_empty(grid)
    if not empty:
        return 1
    row, col = empty
    count = 0
    for value in range(1, SIZE + 1):
        if _valid_in_block(grid, row, col, value):
            grid[row][col] = value
            count += _count_solutions(grid, limit)
            grid[row][col] = 0
            if count >= limit:
                return count
    return count


def _has_unique_solution(grid):
    return _count_solutions(grid, limit=2) == 1


def generate_puzzle(removals=40):
    full = generate_full_grid()
    return remove_cells(full, removals)


def format_grid(grid):
    lines = []
    for r in range(SIZE):
        row = []
        for c in range(SIZE):
            value = grid[r][c]
            row.append(str(value) if value != 0 else '.')
            if c in {2, 5}:
                row.append('|')
        lines.append(' '.join(row))
        if r in {2, 5}:
            lines.append('-' * 21)
    return '\n'.join(lines)


def copy_grid(grid):
    return deepcopy(grid)
