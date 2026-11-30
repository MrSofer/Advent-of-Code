from collections import defaultdict
from functools import cache

PATH = "input.txt"

def get_input(path) -> list[str]:
    with open(path,"r", encoding="utf8") as f:
        content = f.read().strip()
    return content.split("\n")

def parse_input(inp: list[str]) -> defaultdict:
    spl_inp = [line.split() for line in inp]
    ret = defaultdict(list)
    for line in spl_inp:
        for output in line[1:]:
            ret[line[0].rstrip(":")].append(output)
    ret.setdefault("out",[])

    return ret

def make_path_counter(server):
    @cache
    def paths(src: str, dst: str) -> int:
        if src == dst:
            return 1
        return sum(paths(neighbor, dst) for neighbor in server[src])
    return paths


if __name__ == "__main__":
    current_input: list[str] = get_input(path=PATH)
    server_rack: defaultdict = parse_input(current_input)
    unique_paths = make_path_counter(server_rack)

    dac_fft_paths = (unique_paths("svr","dac") * unique_paths("dac","fft") * unique_paths("fft","out")
                     + unique_paths("svr","fft") * unique_paths("fft","dac") * unique_paths("dac","out"))

    print(f"There are {unique_paths("you","out")} different paths from you to out")
    print(f"There are {dac_fft_paths} different paths that lead from svr to out that pass both dac and fft")
