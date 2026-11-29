from sys import argv
import struct
from dataclasses import dataclass

import numpy as np
from scipy.optimize import Bounds,LinearConstraint, milp

@dataclass
class Machine:
    upper_bounds : list[int]
    joltage : list[int]
    rows : list[list[int]]

def parse_data(path :str = "data.bin")-> list[Machine]:
    with open(path, "rb") as f:
        data = f.read()
    pos = 0

    def read(fmt):
        nonlocal pos
        values = struct.unpack_from(fmt,data,pos)
        pos += struct.calcsize(fmt)
        return values

    def size():
        return read("<Q")[0]

    def ints(n):
        return list(read(f"<{n}i"))

    machines = []

    for _ in range(size()):
        upper_bounds = ints(size())
        joltage = ints(size())
        rows = [ints(size()) for _ in range(size())]
        machines.append(Machine(upper_bounds,joltage,rows))
    assert pos == len(data) , "leftover bytes, layout missmatch"
    return machines

def min_presses(machine:Machine) -> int:

    c = np.ones(len(machine.upper_bounds))

    integrality = np.ones(len(machine.upper_bounds))

    bounds = Bounds(lb=np.zeros(len(machine.upper_bounds)),ub=machine.upper_bounds)

    A = np.array(machine.rows)
    constraints = LinearConstraint(A,lb=machine.joltage,ub=machine.joltage)

    res = milp(c=c, integrality=integrality, bounds=bounds,constraints=constraints) #noqa
    if not res.success:
        raise RuntimeError(res.message)
    x = np.round(res.x).astype(int)
    assert (A @ x == np.array(machine.joltage)).all()
    return int(x.sum())

def write_solutions(solutions: list[int],path: str = "solutions.bin"):
    with open(path,"wb") as f:
        f.write(struct.pack("<Q",len(solutions)))
        f.write(struct.pack(f"<{len(solutions)}i", *solutions))

if __name__ == "__main__":

    machines = parse_data(argv[1])

    solutions = [min_presses(machine) for machine in machines]

    write_solutions(solutions, argv[2])
