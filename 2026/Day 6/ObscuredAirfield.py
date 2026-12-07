from collections import defaultdict
from collections.abc import Callable
from copy import deepcopy

PATH = "input.txt"
COORDINATE1 = (47,30)
COORDINATE2 = (29,59)
COORDINATE3 = (56,35)

ORIENTATIONS = [(1,0,0,1), (0,-1,1,0), (-1,0,0,-1), (0,1,-1,0),    # 4 rotations
                (1,0,0,-1), (0,1,1,0), (-1,0,0,1), (0,-1,-1,0)]   # and their mirror images


def get_input(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()
    return content

def parse_line(grid: defaultdict[int,set], line: str) -> None:
    ID, neighbors = line.split("-")
    ID = int(ID)
    neighbors = set(map(int,neighbors.split(",")))
    grid[ID] |= neighbors
    for neighbor in neighbors:
        grid[neighbor].add(ID)

def parse_input(raw: str) -> defaultdict[int,set[int]]:

    raw_grid = raw.split()

    grid = defaultdict(set)

    for line in raw_grid:
        parse_line(grid, line)

    return grid


def remove_corners(grid_copy: defaultdict[int,set[int]]) -> None:
    outer_ring = {ID for ID,neighbors in grid_copy.items() if len(grid_copy[ID]) < 4}
    for ID in outer_ring:
        del grid_copy[ID]
    for ID in grid_copy:
        grid_copy[ID] -= outer_ring


class Lights:
    def __init__(self,grid: defaultdict[int, set[int]]):
        self.grid = grid
        self.distances = dict()
        self.position  = dict()

    def find_middle(self) -> int:
        grid_copy = deepcopy(self.grid)
        while any(len(neighbors) == 4 for neighbors in grid_copy.values()):
            remove_corners(grid_copy)
        return grid_copy.popitem()[0]


    def get_corners(self) -> list[int]:
        return [light for light, neighbors in self.grid.items() if len(neighbors) == 2]

    def get_distance(self, ID: int):

        self.distances[ID] = dict()

        visited = set()
        frontier = {ID}
        distance = 0

        while frontier:
            new_frontier = set()
            for light in frontier:
                self.distances[ID][light] = distance
                for neighbor in self.grid[light]:
                    if not neighbor in visited:
                        new_frontier.add(neighbor)
            visited |= frontier
            frontier = new_frontier
            distance += 1

    def get_position(self):
        corners = self.get_corners()
        corner1 = corners[0]
        self.get_distance(corner1)
        side_length = max(self.distances[corner1][light] for light in self.grid) // 2
        corner2 = next(corner for corner in corners if self.distances[corner1][corner] == side_length)
        self.get_distance(corner2)
        self.position = {light: ((self.distances[corner1][light] + self.distances[corner2][light] - side_length) // 2 ,
                                 (self.distances[corner1][light] - self.distances[corner2][light] + side_length) // 2)
                         for light in self.grid}

    def find_coordinates(self, target: int, anchors = None) -> tuple[int,int]:
        if anchors is None:
            anchors = {1:COORDINATE1, 2:COORDINATE2, 3:COORDINATE3}

        if not self.position:
            self.get_position()

        for a,b,c,d in ORIENTATIONS:
            turn = lambda row, col: (a * row + b * col, c * row + d * col)
            shift = tuple(w-g for w,g in zip(anchors[1],turn(*self.position[1])))
            place = lambda light : tuple(g+s for g,s in zip(turn(*self.position[light]),shift))
            if place(2) == anchors[2] and place(3) == anchors[3]:
                return place(target)


        raise ValueError("Could not find a coordinate matching the anchors")


if __name__ == "__main__":
    text = get_input(PATH)
    light_grid = parse_input(text)
    lights = Lights(light_grid)
    middle_light = lights.find_middle()

    print(f"The middle light is labeled {middle_light}")
    print(f"The coordinates of 2026 are {lights.find_coordinates(2026)}")
