from collections import Counter
from math import prod

PATH = "input.txt"

def get_input(path:str) -> str:
    with open(path,"r",encoding="utf-8") as f:
        content = f.read()
    return content

def parse_input(raw:str) -> list[int]:
    return [int(s) for s in raw.split()]

def count_ids(containers_ids: list[int]) -> Counter[int]:
    return Counter(containers_ids)

def product_of_common_ids(appearance_map: Counter[int], k: int, most: bool) -> int:
    #we assume there are no tiebreaks
    assert k <= len(appearance_map)
    ranked: list[tuple[int,int]] = appearance_map.most_common(k) if most else appearance_map.most_common()[-k:]
    return prod([id_ for id_,_ in ranked])

if __name__ == "__main__":
    text: str = get_input(path=PATH)
    ids: list[int] = parse_input(text)
    id_counts: Counter[int] = count_ids(ids)
    part1_answer: int = product_of_common_ids(id_counts, 3, most=True)
    part2_answer: int = product_of_common_ids(id_counts, 3, most=False)

    print(f"we get {part1_answer} if we multiply together the three IDs which appear most often")
    print(f"we get {part2_answer} if we multiply together the three IDs which appear least often")