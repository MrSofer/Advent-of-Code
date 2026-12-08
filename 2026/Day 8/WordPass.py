from math import isqrt

PATH = "input.txt"

def get_input(path: str) -> str:
    with open(path,"r",encoding="utf-8") as f:
        content = f.read()
    return content

def parse_input(raw: str) -> tuple[str, int, int]:
    """We assume input is the format -
    Seed: [seed]
    Password start: [integer]
    Password length: [another integer]
    """
    desc = {identifier: value for identifier, value in [line.split(": ") for line in raw.splitlines()]}

    return desc["Seed"], int(desc["Password start"]), int(desc["Password length"])


def step_containing(k: int) -> int:
    """Smallest n with 1+2+...+n >= k."""
    s = (isqrt(8*k + 1) - 1) // 2
    return s + int((s*(s+1))//2 < k)

def find_letter(seed: str, idx: int) -> str:
    """Letter at 0-based position `idx` of the fully extended string.

    Step s appends s letters, so after step s the string has len(seed) + 1+2+...+s letters.
    Step s copies positions s-1 .. 2s-2 in reverse order: the LAST letter it writes is a copy
    of position s-1, the second-to-last a copy of position s, and so on. Every appended letter
    is a copy of an earlier position, so we follow the copies back until we reach the seed.
    This fails if len(seed) = 1, but we handle this case seperately.
    """
    if len(seed) == 1:
        return seed[0]

    if idx < len(seed):  #base case
        return seed[idx]

    n = step_containing(idx - (len(seed) - 1)) - 1      #step where idx was written
    top = n * (n + 1) // 2 + len(seed) - 1              #last position written in step n
    offset = top - idx                                  #distance from the end of the block, which equals the distance from the start of the copied range

    return find_letter(seed,(n-1)+offset)

def compute_password(seed: str, start: int, p_length: int) -> str:
    return "".join([find_letter(seed, idx) for idx in range(start-1,start-1+p_length)])

if __name__ == "__main__":
    text = get_input(PATH)
    password_seed, password_start, password_length = parse_input(text)

    print(f"The password is {compute_password(password_seed, password_start, password_length)}")
    print(f"The *new* password is {compute_password(password_seed, password_start + 100_000_000_000_000, password_length)}")