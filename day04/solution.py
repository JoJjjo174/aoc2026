import time
import math

# -----------------------------------------------------------------------------------------

def part1():
    pass

def part2():
    pass

# -----------------------------------------------------------------------------------------

def print_execution_time(execution_time):
    print_string = ""

    minutes = math.floor(execution_time / 60)
    if minutes > 0:
        print_string += f"{minutes}m "
        execution_time -= minutes*60

    seconds = math.floor(execution_time)
    if seconds > 0:
        print_string += f"{seconds}s "
        execution_time -= seconds

    milliseconds = int(round(execution_time * 1000, 0))
    if milliseconds > 0 or not print_string:
        print_string += f"{milliseconds}ms"

    print(f"Execution time: {print_string}")

if __name__ == "__main__":
    start = time.perf_counter()

    print(part1())

    mid = time.perf_counter()
    
    #print(part2())

    end = time.perf_counter()

    print("Part 1 ", end="")
    print_execution_time(mid - start)
    print("Part 2 ", end="")
    print_execution_time(end - mid)
    print("Total ", end="")
    print_execution_time(end - start)
    
