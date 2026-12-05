PATH = "demo_input.txt"

def get_input(path: str) -> str:
    with open(path,"r",encoding="utf-8") as f:
        content = f.read()
    return content

def parse_input(raw: str) -> tuple[list[list[str]], list[tuple[int,int]], list[list[int]]]:

    pieces, dims, reqs = [], [], []
    split_input = raw.split()
    idx = 0

    while split_input[idx].rstrip(":").isnumeric():
        idx += 1 #skipping a header
        new_piece = []
        while set(split_input[idx]) <= {"#", "."}:
            new_piece.append(split_input[idx])
            idx+=1
        pieces.append(new_piece)

    while idx < len(split_input):
        width, height = split_input[idx].rstrip(":").split("x")
        dims.append((int(width), int(height)))
        reqs.append([int(split_input[i]) for i in range(idx+1,idx+1+len(pieces))])
        idx += 1 + len(pieces)

    return pieces, dims, reqs

def rotate_piece(piece:list[str], rotation: int) -> list[str]:
    p_rows, p_cols = len(piece), len(piece[0])
    if rotation == 1:
        return ["".join([piece[i][j] for i in range(p_rows - 1, -1, -1)]) for j in range(p_cols)]
    if rotation == 2:
        return ["".join([piece[i][j] for j in range(p_cols - 1, -1, -1)]) for i in range(p_rows - 1, -1, -1)]
    if rotation == 3:
        return ["".join([piece[i][j] for i in range(p_rows)]) for j in range(p_cols - 1, -1, -1)]
    return piece

def place_piece(piece: list[str], board: list[list[str]], b_r: int, b_c: int) -> bool:
    piece_rows, piece_cols = len(piece), len(piece[0])
    board_rows, board_cols = len(board), len(board[0])

    can_place = all(
        0 <= b_r + p_r < board_rows
        and 0 <= b_c + p_c < board_cols
        and board[b_r + p_r][b_c + p_c] != "#"
        for p_r in range(piece_rows)
        for p_c in range(piece_cols)
        if piece[p_r][p_c] == "#"
    )

    if can_place:
        for p_x in range(piece_rows):
            for p_c in range(piece_cols):
                if (piece[p_x][p_c] == "#"
                        and 0 <= b_r + p_x < board_rows
                        and 0 <= b_c + p_c < board_cols):
                    board[b_r + p_x][b_c + p_c] = "#"

    return can_place

def remove_piece(piece: list[str], board: list[list[str]], b_r: int, b_c: int) -> None:
    piece_rows, piece_cols = len(piece), len(piece[0])
    board_rows, board_cols = len(board), len(board[0])

    for p_r in range(piece_rows):
        for p_c in range(piece_cols):
            if (piece[p_r][p_c] == "#"
                    and 0 <= b_r + p_r < board_rows
                    and 0 <= b_c + p_c < board_cols):
                board[b_r + p_r][b_c + p_c] = "."

def next_idx(i: int, j: int, cols: int) -> tuple[int,int]:
    if j == cols - 1:
        return i+1,0
    return i, j+1

def solve_rec(pieces: list[list[str]], board: list[list[str]], pieces_left: list[int], b_r: int = 0, b_c: int = 0) -> bool:
    """is conceptually true, but extremely slow, since this problem is NP-Complete"""
    board_rows, board_cols = len(board), len(board[0])

    if not any(pieces_left):
        return True

    if b_r >= board_rows:
        return False

    for piece_idx in range(len(pieces_left)):

        if pieces_left[piece_idx] == 0: continue

        for rotation in range(4):
            oriented = rotate_piece(pieces[piece_idx],rotation)
            if place_piece(oriented, board, b_r, b_c):
                pieces_left[piece_idx] -= 1

                if solve_rec(pieces, board, pieces_left, b_r, b_c):
                    return True

                pieces_left[piece_idx] += 1
                remove_piece(oriented, board, b_r, b_c)

    next_b_r, next_b_c = next_idx(b_r, b_c, board_cols)
    return solve_rec(pieces, board, pieces_left, next_b_r, next_b_c)

def piece_cells(piece: list[str]) -> int:
    return sum(row.count("#") for row in piece)

def cells_to_fill(pieces: list[list[str]], pieces_left: list[int]) -> int:
    return sum(piece_left * piece_cells(piece) for piece, piece_left in zip(pieces,pieces_left))

def separate_slots(pieces: list[list[str]], rows: int, cols: int) -> int:
    box_rows = max(len(p) for p in pieces)
    box_cols = max(len(p[0]) for p in pieces)
    return (rows // box_rows) * (cols // box_cols)

def is_solvable(pieces: list[list[str]], dimensions: tuple[int,int], pieces_left: list[int]) -> bool:
    width, height = dimensions

    if separate_slots(pieces, height, width) >= sum(pieces_left):
        #every piece gets its own bounding-box slot, so the board certainly fits
        return True

    if height * width < cells_to_fill(pieces,pieces_left):
        #the pieces' cells exceed the board's area, so it certainly doesn't
        return False

    board = [["." for _ in range(width)] for _ in range(height)]

    return solve_rec(pieces,board,pieces_left)

if __name__ == "__main__":
    text = get_input(path=PATH)
    puzzle_pieces, board_dimensions, requirements = parse_input(text)
    results = [is_solvable(puzzle_pieces, dims, reqs) for dims, reqs in zip(board_dimensions, requirements)]
    print(f"There are {sum(results)} solvable boards")