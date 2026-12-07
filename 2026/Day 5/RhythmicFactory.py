from re import findall
from collections.abc import Callable

PATH = "input.txt"
MAX_DISPLAY = 9999

def get_input(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()
    return content

def parse_input(raw: str) -> set[Callable[[int],int]]:
    # noinspection RegExpRedundantEscape
    raw_actions =  findall(r"\[(.*?)\]",raw)

    buttons = set()

    for raw_action in raw_actions:
        if raw_action.isnumeric():
            buttons.add(lambda x, val = raw_action: (10**len(val)) * x + int(val))
        elif "->" in raw_action:
            num1, num2 = raw_action.split("->")
            buttons.add(lambda x, n1 = num1, n2 = num2: int(str(x).replace(n1,n2)))
        else:
            match raw_action[0]:
                case "*":
                    buttons.add(lambda x, val = raw_action: x*int(val[1:]))
                case "/":
                    buttons.add(lambda x, val = raw_action: x//int(val[1:]))
                case "o":
                    buttons.add(lambda x: int(f"{x:o}"))
                case "b":
                    buttons.add(lambda x: x//10)
                case _:
                    raise ValueError(raw_action)

    return buttons

def three_presses_count(buttons: set[Callable[[int],int]]) -> set[int]:
    reachable = frontier = {0}

    for _ in range(3):
        frontier = {button(number) for button in buttons for number in frontier} - reachable
        reachable |= frontier

    return reachable

def all_reachable(buttons: set[Callable[[int],int]]) -> set[int]:
    reachable = frontier =  {0}

    while frontier:
        new_numbers = {button(number) for button in buttons for number in frontier} - reachable
        frontier = {num for num in new_numbers if num < MAX_DISPLAY}
        reachable |= frontier

    return reachable

if __name__ == "__main__":
    text = get_input(PATH)
    buttons_set = parse_input(text)

    three_presses = three_presses_count(buttons_set)
    print(f"The sum of every number reachable in at most three button presses is {sum(three_presses)}")

    four_digits = all_reachable(buttons_set)
    print(f"The sum of every number reachable in any number of button presses is {sum(four_digits)}")