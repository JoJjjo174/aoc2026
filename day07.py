import time
import sys
import math
import csv
from functools import lru_cache
from PIL import Image, ImageDraw
from z3 import Int, Solver, If, sat, Real

import tools

DAY = 7
TEST_DATA = False

# -----------------------------------------------------------------------------------------

class Instruction_At():
    def __init__(self, waypoint, location):
        self.waypoint = waypoint
        self.location = location

    def get_waypoints(self):
        return [self.waypoint]

    def generate_constraints(self, wp_coords):
        wp_x, wp_y = wp_coords
        constraints = [wp_x == self.location[0], wp_y == self.location[1]]
        return constraints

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

    def get_waypoints(self):
        return [self.waypoint, self.from_waypoint]

    def generate_constraints(self, wp_coords, from_coords):
        wp_x, wp_y = wp_coords
        from_wp_x, from_wp_y = from_coords
        constraints = [wp_x==from_wp_x+self.vector[0], wp_y==from_wp_y+self.vector[1]]
        return constraints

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

    def get_waypoints(self):
        return [self.waypoint, self.reference1, self.reference2]

    def generate_constraints(self, wp_coords, reference1_coords, reference2_coords):
        wp_x, wp_y = wp_coords
        r1_x, r1_y = reference1_coords
        r2_x, r2_y = reference2_coords

        constraints = [wp_x==r1_x+(r2_x-r1_x)/2, wp_y==r1_y+(r2_y-r1_y)/2]
        return constraints


    @staticmethod
    def parse(str):
        # D is between E and B

        split_str = str.split()
        waypoint = split_str[0]
        reference1 = split_str[3]
        reference2 = split_str[5]

        return Instruction_Between(waypoint, reference1, reference2)

def process_data(data):
    all_instructions = []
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
            continue

        all_instructions.append(instruction)
        data_dict[instruction.waypoint] = instruction

    return data_dict, all_instructions

def find_coordinates(waypoint, instructions):
    if waypoint not in instructions:
        return None
    instruction = instructions[waypoint]

    if isinstance(instruction, Instruction_At):
        return instruction.location

    elif isinstance(instruction, Instruction_Add):
        reference_waypoint = find_coordinates(instruction.from_waypoint, instructions)
        if reference_waypoint == None:
            return None
        return (reference_waypoint[0]+instruction.vector[0], reference_waypoint[1]+instruction.vector[1])

    elif isinstance(instruction, Instruction_Between):
        reference1 = find_coordinates(instruction.reference1, instructions)
        if reference1 == None:
            return None
        reference2 = find_coordinates(instruction.reference2, instructions)
        if reference2 == None:
            return None
        middle_x = int(min(reference1[0], reference2[0]) + abs(reference1[0] - reference2[0])/2)
        middle_y = int(min(reference1[1], reference2[1]) + abs(reference1[1] - reference2[1])/2)

        return (middle_x, middle_y)

def part1(data):
    instructions, _ = data
    return data, find_coordinates("SHOVEL", instructions)

def part2(data, data1):
    instructions, instructions_list = data

    #HFMTW is between RDJ and CM

    solver = Solver()

    variables = {}

    for instruction in instructions_list:
        instruction_variables = instruction.get_waypoints()
        for variable in instruction_variables:
            if variable not in variables:
                variables[variable] = (Real(f"{variable}_x"), Real(f"{variable}_y"))

        if isinstance(instruction, Instruction_Add):
            solver.add(instruction.generate_constraints(variables[instruction.waypoint], variables[instruction.from_waypoint]))
        elif isinstance(instruction, Instruction_At):
            solver.add(instruction.generate_constraints(variables[instruction.waypoint]))
        elif isinstance(instruction, Instruction_Between):
            solver.add(instruction.generate_constraints(variables[instruction.waypoint], variables[instruction.reference1], variables[instruction.reference2]))

    solver.add([
        variables["X"][0] >= 0,
        variables["X"][0] <= 25000,
        variables["X"][1] >= 0,
        variables["X"][1] <= 25000
    ])

    if solver.check() != sat:
        return None
    
    model = solver.model()

    result = (model[variables["X"][0]], model[variables["X"][1]])
    return result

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