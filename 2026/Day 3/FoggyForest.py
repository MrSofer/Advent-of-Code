from collections import defaultdict
from itertools import combinations

PATH = "input.txt"

def get_input(path: str) -> str:
    with open(path,"r",encoding="utf-8") as f:
        content = f.read()
    return content

def parse_input(raw: str) -> set[tuple[int,int]]:
    forest = raw.split()
    return {(row,col) for row in range(len(forest)) for col in range(len(forest[0])) if forest[row][col] == "#"}

def get_diagonals_map(trees: set[tuple[int,int]]) -> defaultdict[int, list[tuple[int, int]]]:

    diagonals_map = defaultdict(list)

    for tree_x, tree_y in trees:
        diagonals_map[tree_y-tree_x].append((tree_x,tree_y))

    return diagonals_map

def count_squares(trees: set[tuple[int,int]]) -> int:
    total_squares = 0
    diagonals_map = get_diagonals_map(trees)

    for diagonal in diagonals_map.values():
        for (x1,y1), (x2,y2) in combinations(diagonal,2):
                if (x1, y2) in trees and (x2, y1) in trees:
                    total_squares += 1

    return total_squares

def count_rotated_squares(trees: set[tuple[int, int]]) -> int:
    total = 0
    for p, q in combinations(trees, 2):
        (a, b), (c, d) = sorted((p, q))
        dx, dy = c - a, d - b
        if not (dx > 0 and dy >= 0):
            continue
        if (dx - dy) % 2:
            continue
        delta = (dx - dy) // 2
        if (c - delta, b - delta) in trees and (a + delta, d + delta) in trees:
            total += 1
    return total


if __name__ == "__main__":
    text = get_input(path=PATH)
    forest_trees = parse_input(text)
    squares = count_squares(forest_trees)
    rotated_squares = count_rotated_squares(forest_trees)
    print(f"There are {squares} squares in the map")
    print(f"If we allow rotations, there are {rotated_squares} squares in the map")