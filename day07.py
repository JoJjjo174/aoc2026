import time
import sys
import math
import csv
from functools import lru_cache

import tools

DAY = 7
TEST_DATA = False

# -----------------------------------------------------------------------------------------

class Instruction_At():
    def __init__(self, waypoint, location):
        self.waypoint = waypoint
        self.location = location

    @staticmethod
    def parse(str):
        # A is at 10606,13707

        split_str = str.split()
        waypoint = split_str[0]
        coordinates = split_str[3]
        x, y = coordinates.split(",")
        x = int(x)
        y = int(y)

        return Instruction_At(waypoint, (x,y))

class Instruction_Add():
    def __init__(self, waypoint, vector, from_waypoint):
        self.waypoint = waypoint
        self.vector = vector
        self.from_waypoint = from_waypoint

    @staticmethod
    def parse(str):
        # B is +17,-161 from A

        split_str = str.split()
        waypoint = split_str[0]
        from_waypoint = split_str[4]
        coordinates = split_str[2]
        x, y = coordinates.split(",")
        x = int(x)
        y = int(y)

        return Instruction_Add(waypoint, (x,y), from_waypoint)

class Instruction_Between():
    def __init__(self, waypoint, reference1, reference2):
        self.waypoint = waypoint
        self.reference1 = reference1
        self.reference2 = reference2

    @staticmethod
    def parse(str):
        # D is between E and B

        split_str = str.split()
        waypoint = split_str[0]
        reference1 = split_str[3]
        reference2 = split_str[5]

        return Instruction_Between(waypoint, reference1, reference2)


def process_data(data):
    data_dict = {}

    for line in data:
        instruction = None
        if "at" in line:
            instruction = Instruction_At.parse(line)
        elif "from" in line:
            instruction = Instruction_Add.parse(line)
        elif "between" in line:
            instruction = Instruction_Between.parse(line)
        else:
            print(line)

        data_dict[instruction.waypoint] = instruction

    return data_dict

def part1(data):

    def find_coordinates(waypoint):
        instruction = data[waypoint]

        if isinstance(instruction, Instruction_At):
            return instruction.location

        elif isinstance(instruction, Instruction_Add):
            reference_waypoint = find_coordinates(instruction.from_waypoint)
            return (reference_waypoint[0]+instruction.vector[0], reference_waypoint[1]+instruction.vector[1])

        elif isinstance(instruction, Instruction_Between):
            reference1 = find_coordinates(instruction.reference1)
            reference2 = find_coordinates(instruction.reference2)
            middle_x = int(min(reference1[0], reference2[0]) + abs(reference1[0] - reference2[0])/2)
            middle_y = int(min(reference1[1], reference2[1]) + abs(reference1[1] - reference2[1])/2)

            return (middle_x, middle_y)

    return data, find_coordinates("SHOVEL")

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
