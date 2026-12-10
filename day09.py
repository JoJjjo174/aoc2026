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

    def combine(self, other_grid):
        if other_grid == None:
            return self
        
        if len(other_grid.grid) != len(self.grid):
            return None

        new_grid = []
        for i, self_cell in enumerate(self.grid):
            if self_cell == ".":
                new_grid.append(other_grid.grid[i])
            else:
                new_grid.append(self_cell)

        new_grid_obj = Grid(self.width, self.height)
        new_grid_obj.grid = new_grid

        return new_grid_obj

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

    def is_closed_loop(self):
        copy = self.copy()

        directions = {
            "|": ((0,1), (0,-1)),
            "-": ((1,0), (-1,0)),
            "F": ((1,0), (0,1)),
            "7": ((-1,0), (0,1)),
            "L": ((1,0), (0,-1)),
            "J": ((-1,0), (0,-1))
        }

        x = 0
        y = 0
        while True:
            available_directions = directions[copy.get(x, y)]
            copy.set(x,y,"#")

            failed = True
            for direction in available_directions:
                nx = x+direction[0]
                ny = y+direction[1]
                if nx >= copy.length or ny >= copy.height or nx < 0 or ny < 0:
                    continue
                
                if copy.get(nx, ny) not in ["#", "."]:
                    x = nx
                    y = ny
                    failed = False
                    break

            if failed:
                break

        for cell in copy.grid:
            if cell != "#":
                return False

        return True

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

    ones = neighbour_visitibilities.count(1)

    if ones > 2:
        return []

    if ones == 2:
        directions = []
        for i in neighbours:
            if neighbours[i] == 1:
                directions.append(i)

        return [tiles[tuple(directions)]]

    elif ones == 1:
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

    else:
        zeroes = neighbour_visitibilities.count(0)
        if zeroes < 2:
            return []

        elif zeroes == 2:
            directions = []
            for i in neighbours:
                if neighbours[i] == 0:
                    directions.append(i)

            return [tiles[tuple(directions)]]

        elif zeroes == 3:
            anchor = None
            other_directions = []
            for i in neighbours:
                if neighbours[i] == 0 and anchor == None:
                    anchor = i
                elif neighbours[i] == 0:
                    other_directions.append(i)

            possible = []
            for dir in other_directions:
                possible.append(tiles[(anchor, dir)])

            return possible


        elif zeroes == 4:
            return ["-", "|", "F", "7", "L", "J"]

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

    def fill_hole(grid:Grid, hole:list):
        if len(hole) == 0:
            return [grid]
        
        x, y = hole.pop()

        neighbours = grid.get_neighbours(x, y)
        possible_shapes = get_possible_tiles(neighbours)

        results = []
        for shape in possible_shapes:
            grid_copy = grid.copy()
            grid_copy.set(x, y, shape)
            result = fill_hole(grid_copy, hole.copy())
            if result != None:
                results += result

        return results

    reversed_directions = {
        "left": "right",
        "right": "left",
        "up": "down",
        "down": "up"
    }

    filled_holes = []

    for x in range(grid.width):
        for y in range(grid.height):
            if grid.get(x,y) == ".":
                discovered = []
                def find_hole_points(x,y):
                    if grid.get(x, y) != ".":
                        return
                    discovered.append((x,y))
                        
                    for direction in [(0,1), (0,-1), (1,0), (-1,0)]:
                        nx = x + direction[0]
                        ny = y + direction[1]
                
                        if nx < 0 or ny < 0 or nx >= grid.width or ny >= grid.height or (nx, ny) in discovered:
                            continue

                        find_hole_points(nx, ny)

                find_hole_points(x, y)
                possible_grids = fill_hole(grid, discovered.copy())
                if len(possible_grids) == 0:
                    continue
                filled_holes.append(possible_grids)
                grid = possible_grids[0]
                print(f"{grid.grid.count('.')} remaining")

    total_possibilities = 1
    for hole_possibilities in filled_holes:
        total_possibilities *= len(hole_possibilities)

    print(f"Total possibilities: {total_possibilities}")

    def find_fitting_combination_recursively(holes:list, previous_grid:Grid):
        possible_holes = holes.pop()

        for hole in possible_holes:
            if previous_grid == None:
                new_hole = hole.copy()
            else:
                new_hole = hole.copy().combine(previous_grid)

            if len(holes) == 0:
                if new_hole.is_closed_loop():
                    return new_hole

            else:
                result = find_fitting_combination_recursively(holes.copy(), new_hole)
                if result != None:
                    return result

        return None

    grid = find_fitting_combination_recursively(filled_holes, None)

    return calculate_grid_hash(grid)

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
