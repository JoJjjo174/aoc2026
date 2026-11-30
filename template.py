import time
import sys
import math
import csv
from functools import lru_cache

import tools

DAY = 1
TEST_DATA = True

# -----------------------------------------------------------------------------------------

def part1():
    return None

def part2():
    return None

# -----------------------------------------------------------------------------------------

if __name__ == "__main__":
    if not tools.download_input(DAY):
        sys.exit()

    with open(f"inputs/{'test' if TEST_DATA else ''}{DAY}.txt", "r") as input_file:
        pass
        # Process input file

    start = time.perf_counter()

    print(part1())

    mid = time.perf_counter()
    
    #print(part2())

    end = time.perf_counter()

    print("Part 1 ", end="")
    tools.print_execution_time(mid - start)
    print("Part 2 ", end="")
    tools.print_execution_time(end - mid)
    print("Total ", end="")
    tools.print_execution_time(end - start) 
