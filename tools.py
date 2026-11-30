import requests
import os
from dotenv import load_dotenv

YEAR = 2025

load_dotenv()

def format_time(execution_time):
    formatted_time = ""

    minutes = int(execution_time / 60)
    if minutes > 0:
        formatted_time += f"{minutes}m "
        execution_time -= minutes*60

    seconds = int(execution_time)
    if seconds > 0:
        formatted_time += f"{seconds}s "
        execution_time -= seconds

    milliseconds = int(round(execution_time * 1000, 0))
    if milliseconds > 0 or not formatted_time:
        formatted_time += f"{milliseconds}ms"

    return formatted_time

def download_input(day):
    # Inspired from https://gist.github.com/felipedavi/41d08d57a9c026d4d5910897288002d3

    if not os.path.exists("inputs/"):
        os.mkdir("inputs")

    if os.path.exists(f"inputs/{day}.txt"):
        print(f"Input of day {day} already downloaded")
        return True

    url = f"https://adventofcode.com/{YEAR}/day/{day}/input"
    cookies = {
        "session": os.getenv("COOKIE")
    }

    try:
        with requests.get(url, cookies=cookies) as response:
            response.raise_for_status()

            with open(f"inputs/{day}.txt", "wb") as input_file:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        input_file.write(chunk)

        print(f"Downloaded Input of day {day}")
        return True

    except Exception as error:
        print(f"Couldn't download input of day {day}. Error: {error}")
        return False

