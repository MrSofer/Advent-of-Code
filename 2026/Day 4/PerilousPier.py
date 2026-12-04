PATH = "input.txt"

def get_input(path: str) -> str:
    with open(path,"r",encoding="utf-8") as f:
        content = f.read()
    return content

def parse_input(raw:str) -> list[str]:
    return raw.split()

def is_valid_instruction(instruction: list[str], sequence: str) -> bool:
    length = len(instruction)
    for i,sequence_color in enumerate(sequence):
        instruction_color = instruction[i % length]
        if sequence_color != "?":
            if instruction_color == "?":
                instruction[i % length] = sequence_color
            elif instruction_color != sequence_color:
                return False
    return True

def min_instructions(barcode: str) -> int:

    for length in range(1,len(barcode)):
        if is_valid_instruction(list(barcode[:length]),barcode[length:]):
            return length

    return len(barcode)

if __name__ == "__main__":
    text = get_input(PATH)
    barcodes = parse_input(text)
    instruction_counts = [min_instructions(barcode) for barcode in barcodes]
    print(f"The total number of required instructions for the given barcodes is {sum(instruction_counts)}")
    print(f"If we treat the barcodes as a single giant barcode, the total number of required instructions is {min_instructions("".join(barcodes))}")