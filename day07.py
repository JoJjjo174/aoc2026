import time
import sys
import math
import csv
from functools import lru_cache
from PIL import Image, ImageDraw
from z3 import Int, Solver, If, sat

import tools

DAY = 7
TEST_DATA = False

# -----------------------------------------------------------------------------------------

instructions = {}
instructions_list = []

def sym_max(vs):
  # https://stackoverflow.com/questions/68531787/z3py-symbolic-expressions-cannot-be-cast-to-concrete-boolean-values
  m = vs[0]
  for v in vs[1:]:
    m = If(v > m, v, m)
  return m

def sym_min(vs):
  # https://stackoverflow.com/questions/68531787/z3py-symbolic-expressions-cannot-be-cast-to-concrete-boolean-values
  m = vs[0]
  for v in vs[1:]:
    m = If(v < m, v, m)
  return m

def equals_instruction(in1, in2):
    if type(in1) != type(in2):
        return False

    if isinstance(in1, Instruction_At):
        return in1.waypoint == in2.waypoint and in1.location == in2.location
    elif isinstance(in1, Instruction_Add):
        return in1.waypoint == in2.waypoint and in1.from_waypoint == in2.from_waypoint and in1.vector == in2.vector
    elif isinstance(in1, Instruction_Between):
        return in1.waypoint == in2.waypoint and in1.reference1 == in2.reference1 and in1.reference2 == in2.reference2

    return False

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

    def reform(self, variable):
        return self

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

    def reform(self, variable):
        if variable == self.waypoint:
            return self

        return Instruction_Add(self.from_waypoint, (-self.vector[0], -self.vector[1]), self.waypoint)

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

        middle_x = sym_min((r1_x, r2_x)) + abs(r1_x - r2_x)/2
        middle_y = sym_min((r1_y, r2_y)) + abs(r1_y - r2_y)/2

        constraints = [wp_x==middle_x, wp_y==middle_y]
        return constraints

    def reform(self, variable):
        if variable == self.waypoint:
            return self

        other_variable = self.reference1 if variable == self.reference2 else self.reference2

        self_coords = find_coordinates(self.waypoint)
        if self_coords == None:
            return None
        self_x, self_y = self_coords

        other_coords = find_coordinates(other_variable)
        if other_coords == None:
            return None
        other_x, other_y = other_coords

        x = other_x - self_x
        y = other_y - self_y

        return Instruction_Add(variable, (-x, -y), self.waypoint)

    @staticmethod
    def parse(str):
        # D is between E and B

        split_str = str.split()
        waypoint = split_str[0]
        reference1 = split_str[3]
        reference2 = split_str[5]

        return Instruction_Between(waypoint, reference1, reference2)

def process_data(data):
    global instructions, instructions_list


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

        instructions_list.append(instruction)
        instructions[instruction.waypoint] = instruction

    return instructions, instructions_list

def find_coordinates(waypoint):
    if waypoint not in instructions:
        return None
    instruction = instructions[waypoint]

    if isinstance(instruction, Instruction_At):
        return instruction.location

    elif isinstance(instruction, Instruction_Add):
        reference_waypoint = find_coordinates(instruction.from_waypoint)
        if reference_waypoint == None:
            return None
        return (reference_waypoint[0]+instruction.vector[0], reference_waypoint[1]+instruction.vector[1])

    elif isinstance(instruction, Instruction_Between):
        reference1 = find_coordinates(instruction.reference1)
        if reference1 == None:
            return None
        reference2 = find_coordinates(instruction.reference2)
        if reference2 == None:
            return None
        middle_x = int(min(reference1[0], reference2[0]) + abs(reference1[0] - reference2[0])/2)
        middle_y = int(min(reference1[1], reference2[1]) + abs(reference1[1] - reference2[1])/2)

        return (middle_x, middle_y)

def part1(data):
    instructions, _ = data
    return data, find_coordinates("SHOVEL")

def part2(data, data1):
    instructions, instructions_list = data

    #print(find_coordinates("CM", instructions))
    #print(find_coordinates("HFMTW", instructions))

    #found = []

    #def find_unclear(point):
    #    if point in instructions:
    #        return

    #return None
    
    # HFMTW is between X and CM
    # HFMTW is between RDJ and CM
    # RDJ is -1,-262 from FTH

    # VSPWBT is between FTH and DFGK
    # RRP is -1,-262 from FTH

    # RRP is between NGNMKJ and WRTHRV



    #HFMTW is between RDJ and CM


    solver = Solver()

    relevant_waypoints = set(["X"])
    relevant_instructions = set()
    relevant_waypoints_amount = len(relevant_waypoints)
    while True:
        for instruction in instructions_list:
            add_instruction = False
            for wp in instruction.get_waypoints():
                if wp in relevant_waypoints:
                    add_instruction = True
                    break

            if add_instruction:
                relevant_instructions.add(instruction)
                for wp in instruction.get_waypoints():
                    relevant_waypoints.add(wp)

        if relevant_waypoints_amount == len(relevant_waypoints):
            break
        relevant_waypoints_amount = len(relevant_waypoints)

    variables = {}
    calculated_waypoints = set()

    for waypoint in relevant_waypoints:
        variables[waypoint] = (Int(f"{waypoint}_x"), Int(f"{waypoint}_y"))
        solver.add([variables[waypoint][0]>=0, variables[waypoint][1]>=0])

        result = find_coordinates(waypoint)
        if result != None:
            calculated_waypoints.add(waypoint)
            solver.add([variables[waypoint][0]==result[0], variables[waypoint][1]==result[1]])

    for instruction in relevant_instructions:
        useless = True
        for wp in instruction.get_waypoints():
            if wp not in calculated_waypoints:
                useless = False
                break

        if useless:
            continue

        if isinstance(instruction, Instruction_Add):
            solver.add(instruction.generate_constraints(variables[instruction.waypoint], variables[instruction.from_waypoint]))
        elif isinstance(instruction, Instruction_At):
            solver.add(instruction.generate_constraints(variables[instruction.waypoint]))
        elif isinstance(instruction, Instruction_Between):
            solver.add(instruction.generate_constraints(variables[instruction.waypoint], variables[instruction.reference1], variables[instruction.reference2]))

    if solver.check() != sat:
        return None

    model = solver.model()

    # NOT 17128,19002
    # 17119 18980
    # 17110 18978
    print(model[variables["X"][0]], model[variables["X"][1]])
    

    """
    if isinstance(x_instruction, Instruction_Between):
        waypoint1 = find_coordinates(x_instruction.waypoint, instructions)
        waypoint2 = find_coordinates(x_instruction.reference2, instructions)
        print(waypoint1)
        print(waypoint2)
        x_diff = int((waypoint1[0] - waypoint2[0])*2)
        y_diff = int((waypoint1[1] - waypoint2[1])*2)

        x_location = (waypoint2[0]+x_diff, waypoint2[1]+y_diff)
        return x_location
    """

    """
    
    min_y = float("inf")
    min_x = float("inf")
    max_y = -float("inf")
    max_x = -float("inf")
    for waypoint in all_coordinates:
        min_x = min(all_coordinates[waypoint][0], min_x)
        min_y = min(all_coordinates[waypoint][1], min_y)
        max_x = max(all_coordinates[waypoint][0], max_x)
        max_y = max(all_coordinates[waypoint][1], max_y)

    x_span = 1 + max_x-min_x
    y_span = 1 + max_y-min_y
    img = Image.new(mode="RGB", size=(x_span, y_span))
    draw = ImageDraw.Draw(img)
    img.paste( (255,255,255), (0, 0, img.size[0], img.size[1]))
    #pixel_map = img.load()

    for waypoint in all_coordinates:
        pixel_x = all_coordinates[waypoint][0] - min_x
        pixel_y = all_coordinates[waypoint][1] - min_y
        #pixel_map[pixel_x, pixel_y] = (255,0,0)
        draw.ellipse(
            xy=(pixel_x-3, pixel_y-3, pixel_x+3, pixel_y+3),
            fill=(255, 0, 0),
            outline=(255, 0, 0)
        )

    img.save("day07_visualization.png")
    """
    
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
