import time
import sys
import math
import csv
from functools import lru_cache

import tools

DAY = 2
TEST_DATA = False

# -----------------------------------------------------------------------------------------

def calculate_distance(from_c, to_c):

    distance = 0
    current = from_c
    first = True
    while first or current != to_c:
        first = False
        current += 1
        current %= 6
        distance += 1

    return distance

def process_data(data):
    colours = {
        "r": 0,
        "o": 1,
        "y": 2,
        "g": 3,
        "b": 4,
        "v": 5
    }
    return [0] + [colours[i] for i in data[0]]

def part1(data):

    colours = "roygbv"
    total_distance = 0

    for i in range(1, len(data)):
        colour = data[i-1]
        colour2 = data[i]

        dis = calculate_distance(colour, colour2)
        
        total_distance += dis

    return data, total_distance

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
