from collections import Counter

PATH = "demo_input.txt"
WAYPOINTS = "roygbv"

def get_input(path: str) -> str:
    with open(path,"r",encoding="utf-8") as f:
        content = f.read()
    return content

def parse_input(raw : str) -> str:
    return "".join(raw.split())

def get_distances_map(waypoints:str = WAYPOINTS) -> dict[tuple[str,str],int]:
    n = len(waypoints)
    distances_map = dict()
    for i in range(n):
        for j in range(n):
            distances_map[(waypoints[i],waypoints[j])] = ((j-i-1) % n) + 1
    return distances_map

def get_instructions_counter(program: str) -> Counter[str]:
    return Counter(program)

def calculate_distance(distances_map:dict, program:str, waypoints: str = WAYPOINTS)-> int:
    total_distance = 0
    position = waypoints[0]
    for instruction in program:
        total_distance += distances_map[(position,instruction)]
        position = instruction
    return total_distance

def calculate_max_distance(distances_map:dict[tuple[str,str],int],instructions_counter:Counter[str], waypoints= WAYPOINTS) -> int:
    reversed_waypoint = waypoints[0] + waypoints[:0:-1]
    optimal_program = "".join([color * instructions_counter[color] for color in reversed_waypoint])
    return calculate_distance(distances_map, optimal_program)


if __name__ == "__main__":
    data = get_input(PATH)
    input_program = parse_input(data)
    distances = get_distances_map()

    print(f"The program would cause the robot to travel distance {calculate_distance(distances, input_program)}")
    print(f"However, we could rearrange the program, making the robot travel distance {calculate_max_distance(distances, get_instructions_counter(input_program))}")