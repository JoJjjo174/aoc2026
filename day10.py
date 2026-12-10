import time
import sys
import math
import csv
from functools import lru_cache
import sys

import tools

sys.setrecursionlimit(10000)

DAY = 10
TEST_DATA = True

# -----------------------------------------------------------------------------------------

class Grid():
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.tiles = []

def process_data(data):

    all_grids = []
    current_grid = Grid(0, 0)

    for line in data:
        if line == "":
            all_grids.append(current_grid)
            current_grid = Grid(0, 0)
            continue

        if current_grid.width == 0:
            current_grid.width = len(line)
        current_grid.height += 1

        for char in line:
            current_grid.tiles.append(char)

    all_grids.append(current_grid)

    return all_grids

def part1(data):

    def search(start, grid: Grid, discovered):
        self_index = start[0] + grid.width*start[1]
        discovered.add(self_index)
        if grid.tiles[self_index] == "S":
            return 0

        best_result = float("inf")
        for adjacent in [(0,1), (0,-1), (1,0), (-1,0)]:
            nx = start[0] + adjacent[0]
            ny = start[1] + adjacent[1]
            index = nx + grid.width*ny

            if nx >= grid.width or ny >= grid.height or nx < 0 or ny < 0 or grid.tiles[index] == "#" or index in discovered:
                continue

            best_result = min(search((nx,ny), grid, discovered.copy()), best_result)

        return best_result+1

    total_result = 1
    for grid in data:
        robot_locations = []
        for x in range(grid.width):
            for y in range(grid.height):
                index = x+grid.width*y
                if grid.tiles[index] == "@":
                    robot_locations.append((x,y))

        result = 0
        for robot in robot_locations:
            result += search(robot, grid, set())

        total_result *= result


    return data, total_result

def part2(data, data1):

    def search_multiple(robot_locations:list, grid:Grid, discovered:set):
        discovered.add(tuple(robot_locations))
        all_in = True
        for location in robot_locations:
            location_index = location[0] + grid.width*location[1]
            if grid.tiles[location_index] != "S":
                all_in = False
                break

        if all_in:
            return 0

        best = float("inf")
        for direction in [(0,1), (0,-1), (1,0), (-1,0)]:
            new_robots = []
            for robot in robot_locations:
                nx = robot[0] + direction[0]
                ny = robot[1] + direction[1]
                index = nx + grid.width*ny

                if nx >= grid.width or ny >= grid.height or nx < 0 or ny < 0 or grid.tiles[index] == "#":
                    nx = robot[0]
                    ny = robot[1]

                new_robots.append((nx, ny))

            if tuple(new_robots) in discovered:
                continue

            else:
                best = min(search_multiple(new_robots, grid, discovered.copy()), best)

        return best+1

    total_result = 1
    for grid in data:
        robot_locations = []
        for x in range(grid.width):
            for y in range(grid.height):
                index = x+grid.width*y
                if grid.tiles[index] == "@":
                    robot_locations.append((x,y))
    
        total_result *= search_multiple(robot_locations, grid, set())
        print("a")

    return total_result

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
