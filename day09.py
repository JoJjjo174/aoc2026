import time
import sys
import math
import csv
from functools import lru_cache
import textwrap
import sys

import tools

sys.setrecursionlimit(100000)

DAY = 9
TEST_DATA = False

# -----------------------------------------------------------------------------------------

class Grid():
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.grid = ["." for _ in range(width*height)]

    def __str__(self):
        string = ""
        for i, char in enumerate(self.grid):
            string+=char
            if (i+1) % self.width == 0:
                string+="\n"

        return string

    def copy(self):
        copy_grid = Grid(self.width, self.height)
        copy_grid.grid = self.grid.copy()
        return copy_grid

    def set(self, x, y, shape):
        index = x+self.width*y
        self.grid[index] = shape

    def get(self, x, y):
        index = x+self.width*y
        return self.grid[index]

    def get_neighbours(self, x, y):
        neighbours = {"left": 0, "right": 0, "up": 0, "down": 0}
        # -1 --> no connection
        # 0  --> unknown
        # 1  --> connection

        for vector in [(1,0), (-1,0), (0,1), (0,-1)]:
            nx = x+vector[0]
            ny = y+vector[1]

            neighbour = 0
            if nx < 0 or nx >= self.width or ny < 0 or ny >= self.height:
                neighbour = -1

            else:
                nc = self.get(nx,ny)
                if nc == "#":
                    neighbour = -1
                elif vector == (1,0) and nc in ["-", "7", "J"]:
                    neighbour = 1
                elif vector == (-1, 0) and nc in ["-", "F", "L"]:
                    neighbour = 1
                elif vector == (0,1) and nc in ["|", "L", "J"]:
                    neighbour = 1
                elif vector == (0,-1) and nc in ["|", "F", "7"]:
                    neighbour = 1

                if neighbour == 0 and nc != ".":
                    neighbour = -1

            match vector:
                case (1,0):
                    neighbours["right"] = neighbour
                case (-1,0):
                    neighbours["left"] = neighbour
                case (0,1):
                    neighbours["down"] = neighbour
                case (0,-1):
                    neighbours["up"] = neighbour

        return neighbours



def process_data(data):
    width = len(data[0])
    height = len(data)
    grid = Grid(width, height)

    for y, row in enumerate(data):
        for x, col in enumerate(row):
            grid.set(x,y,col)

    return grid

def get_possible_tiles(neighbours):
    possible = []

    neighbour_visitibilities = list(neighbours.values())

    tiles = {
        ("right", "left"): "-", ("left", "right"): "-",
        ("up", "down"): "|", ("down", "up"): "|",
        ("right", "down"): "F", ("down", "right"): "F",
        ("left", "down"): "7", ("down", "left"): "7",
        ("right", "up"): "L", ("up", "right"): "L",
        ("left", "up"): "J", ("up", "left"): "J",
    }

    if neighbour_visitibilities.count(1) == 2:
        directions = []
        for i in neighbours:
            if neighbours[i] == 1:
                directions.append(i)

        return [tiles[tuple(directions)]]

    else:
        from_direction = None
        other_directions = []

        for i in neighbours:
            if neighbours[i] == 1:
                from_direction = i
            elif neighbours[i] == 0:
                other_directions.append(i)

        for other_direction in other_directions:
            possible.append(tiles[(from_direction, other_direction)])

        return possible

def calculate_grid_hash(grid):
    times = {
        "|": 2,
        "-": 3,
        "F": 5,
        "7": 7,
        "L": 11,
        "J": 13
    }

    total = 0
    for x in range(grid.width):
        for y in range(grid.height):
            tile = grid.get(x, y)
            if tile  in [".", "#"]:
                continue

            position_factor = 1 + y + 1000*x
            time = times[tile]
            total += time*position_factor

    return total

def part1(data: Grid):

    changed = 0
    while True:
        changed = 0
        for x in range(data.width):
            for y in range(data.height):
                if data.get(x, y) != ".":
                    continue

                neighbours = data.get_neighbours(x,y)

                if (neighbours["right"] == 1 and neighbours["left"] == 1) or (neighbours["up"] == -1 and neighbours["down"] == -1):
                    data.set(x, y, "-")
                    changed += 1

                elif (neighbours["up"] == 1 and neighbours["down"] == 1) or (neighbours["left"] == -1 and neighbours["right"] == -1):
                    data.set(x, y, "|")
                    changed += 1

                elif (neighbours["right"] == 1 and neighbours["down"] == 1) or (neighbours["left"] == -1 and neighbours["up"] == -1):
                    data.set(x, y, "F")
                    changed += 1

                elif (neighbours["left"] == 1 and neighbours["down"] == 1) or (neighbours["right"] == -1 and neighbours["up"] == -1):
                    data.set(x, y, "7")
                    changed += 1

                elif (neighbours["right"] == 1 and neighbours["up"] == 1) or (neighbours["left"] == -1 and neighbours["down"] == -1):
                    data.set(x, y, "L")
                    changed += 1

                elif (neighbours["left"] == 1 and neighbours["up"] == 1) or (neighbours["right"] == -1 and neighbours["down"] == -1):
                    data.set(x, y, "J")
                    changed += 1 

        if changed == 0:
            break

    return data, calculate_grid_hash(data)

def part2(data, grid):

    def find(x, y, come_from, grid:Grid, visited:set):
        if (x,y) in visited:
            return False
        visited.add((x,y))
        next_tile = {
            ("|", "up"): (0,1,"up"), ("F", "right"): (0,1,"up"), ("7", "left"): (0,1,"up"),
            ("|", "down"): (0,-1,"down"), ("L", "right"): (0,-1,"down"), ("J", "left"): (0,-1,"down"),
            ("-", "left"): (1,0,"left"), ("L", "up"): (1,0,"left"), ("F", "down"): (1,0,"left"),
            ("-", "right"): (-1,0,"right"), ("J", "up"): (-1,0,"right"), ("7", "down"): (-1,0,"right")
        }
        current_tile = grid.get(x, y)
        if current_tile != ".":
            dx, dy, new_come_from = next_tile[(current_tile, come_from)]
            nx = x+dx
            ny = y+dy
            return find(nx, ny, new_come_from, grid, visited.copy())

        neighbours = grid.get_neighbours(x, y)
        possible_tiles = get_possible_tiles(neighbours)

        if len(possible_tiles) == 0:
            return False

        for shape in possible_tiles:
            grid_copy = grid.copy()
            grid_copy.set(x, y, shape)
            if not "." in grid_copy.grid:
                return grid_copy

            dx, dy, new_come_from = next_tile[(shape, come_from)]
            nx = x+dx
            ny = y+dy
            result = find(nx, ny, new_come_from, grid_copy, visited.copy())
            if result != False:
                return result

        return False

    reversed_directions = {
        "left": "right",
        "right": "left",
        "up": "down",
        "down": "up"
    }

    print(grid.grid.count("."))

    start_direction = None
    start = None
    found = False
    for x in range(grid.width):
        for y in range(grid.height):
            if grid.get(x, y) not in [".", "#"]:
                neighbours = grid.get_neighbours(x, y)
                for direction in neighbours:
                    if neighbours[direction] == 1 or neighbours[direction] == 0:
                        start_direction = reversed_directions[direction]
                        match direction:
                            case "right":
                                start = (x+1, y)
                            case "left":
                                start = (x-1, y)
                            case "up":
                                start = (x, y-1)
                            case "down":
                                start = (x, y+1)    
                        found = True
                        break

                    if found:
                        break

        if found:
            break


    result = find(start[0], start[1], start_direction, grid, set())
    
    return calculate_grid_hash(result)

# -----------------------------------------------------------------------------------------

if __name__ == "__main__":
    if not tools.download_input(DAY):
        sys.exit()

    print("----------")

    preparation_start = time.perf_counter()

    data = []
    with open(f"inputs/{'test' if TEST_DATA else ''}{DAY}.txt", "r") as input_file:
        for line in input_file.readlines():
            data.append(line.rstrip())
    data = process_data(data)

    start = time.perf_counter()

    data1, result1 = part1(data)
    print(f"First part result: {result1}")

    mid = time.perf_counter()
    
    print(f"Second part result: {part2(data, data1)}")

    end = time.perf_counter()

    print("----------")
    print(f"Preparation: {tools.format_time(start-preparation_start)}")
    print(f"Part 1: {tools.format_time(mid-start)}")
    print(f"Part 2: {tools.format_time(end-mid)}")
    print(f"Total: {tools.format_time(end-preparation_start)}")
