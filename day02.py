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

    total_distance = 0

    for i in range(1, len(data)):
        colour = data[i-1]
        colour2 = data[i]

        dis = calculate_distance(colour, colour2)
        
        total_distance += dis

    return data, total_distance

def part2(data, data1):

    available_colours = {}

    for colour in data[1:]:
        if colour in available_colours:
            available_colours[colour] += 1
        else:
            available_colours[colour] = 1

    total_length = 0
    path = [data[0]]
    for i in range(len(data)-1):
        current = path[-1]

        possibilities = {}
        for possible in available_colours.keys():
            possibilities[possible] = calculate_distance(current, possible)

        pos_list = list(possibilities.items())
        sorted_list = sorted(pos_list, key=lambda x: -x[1])
        best = sorted_list[0]

        available_colours[best[0]] -= 1
        if available_colours[best[0]] == 0:
            available_colours.pop(best[0])

        path.append(best[0])
        total_length += best[1]
    
    return total_length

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
