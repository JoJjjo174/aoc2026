import time
import sys
import math
import csv
from functools import lru_cache

import tools

DAY = 9
TEST_DATA = False

# -----------------------------------------------------------------------------------------

class Grid():
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.grid = ["." for _ in range(width*height)]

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

    times = {
        "|": 2,
        "-": 3,
        "F": 5,
        "7": 7,
        "L": 11,
        "J": 13
    }

    total = 0
    for x in range(data.width):
        for y in range(data.height):
            tile = data.get(x, y)
            if tile  in [".", "#"]:
                continue

            position_factor = 1 + y + 1000*x
            time = times[tile]
            total += time*position_factor

    return data, total

def part2(data, data1):
    return None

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
