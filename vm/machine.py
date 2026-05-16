from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List

Instruction = Dict[str, Any]
ProgramData = Dict[str, Any]


class VMError(Exception):
    """Error raised when a VM program is invalid or cannot be executed."""


@dataclass
class VirtualMachine:
    memory_size: int = 256
    memory: List[int] = field(init=False)
    program: List[Instruction] = field(default_factory=list)
    pc: int = 0
    acc: int = 0
    halted: bool = False
    output: List[int] = field(default_factory=list)
    trace_log: List[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.memory = [0 for _ in range(self.memory_size)]

    def reset(self) -> None:
        self.memory = [0 for _ in range(self.memory_size)]
        self.program = []
        self.pc = 0
        self.acc = 0
        self.halted = False
        self.output = []
        self.trace_log = []

    def load_program(self, data: ProgramData) -> None:
        self.reset()
        if "program" not in data or not isinstance(data["program"], list):
            raise VMError("The JSON program must contain a list under 'program'.")

        initial_memory = data.get("initial_memory", {})
        if not isinstance(initial_memory, dict):
            raise VMError("'initial_memory' must be an object with address:value pairs.")

        for raw_address, raw_value in initial_memory.items():
            address = int(raw_address)
            value = int(raw_value)
            self._check_address(address)
            self.memory[address] = value

        self.program = data["program"]

    def _check_address(self, address: int) -> None:
        if address < 0 or address >= self.memory_size:
            raise VMError(f"Memory address out of bounds: {address}")

    def _read_addr(self, field_name: str, instruction: Instruction) -> int:
        if field_name not in instruction:
            raise VMError(f"Missing field '{field_name}' in instruction {instruction}")
        address = int(instruction[field_name])
        self._check_address(address)
        return address

    def _read_value(self, field_name: str, instruction: Instruction) -> int:
        if field_name not in instruction:
            raise VMError(f"Missing field '{field_name}' in instruction {instruction}")
        return int(instruction[field_name])

    def step(self, trace: bool = False) -> None:
        if self.halted:
            return
        if self.pc < 0 or self.pc >= len(self.program):
            raise VMError(f"Program counter out of range: {self.pc}")

        instruction = self.program[self.pc]
        if "op" not in instruction:
            raise VMError(f"Instruction missing 'op': {instruction}")

        op = str(instruction["op"]).upper()
        next_pc = self.pc + 1

        if op == "HALT":
            self.halted = True
        elif op == "NOP":
            pass
        elif op == "LOADI":
            self.acc = self._read_value("value", instruction)
        elif op == "LOAD":
            address = self._read_addr("addr", instruction)
            self.acc = self.memory[address]
        elif op == "LOADIND":
            pointer = self._read_addr("ptr", instruction)
            target = self.memory[pointer]
            self._check_address(target)
            self.acc = self.memory[target]
        elif op == "STORE":
            address = self._read_addr("addr", instruction)
            self.memory[address] = self.acc
        elif op == "ADDI":
            self.acc += self._read_value("value", instruction)
        elif op == "ADD":
            address = self._read_addr("addr", instruction)
            self.acc += self.memory[address]
        elif op == "ADDIND":
            pointer = self._read_addr("ptr", instruction)
            target = self.memory[pointer]
            self._check_address(target)
            self.acc += self.memory[target]
        elif op == "SUBI":
            self.acc -= self._read_value("value", instruction)
        elif op == "SUB":
            address = self._read_addr("addr", instruction)
            self.acc -= self.memory[address]
        elif op == "JMP":
            next_pc = self._read_value("target", instruction)
        elif op == "JZ":
            target = self._read_value("target", instruction)
            if self.acc == 0:
                next_pc = target
        elif op == "PRINT":
            self.output.append(self.acc)
        else:
            raise VMError(f"Unknown operation: {op}")

        if trace:
            self.trace_log.append(
                f"PC={self.pc:02d} OP={op:<7} ACC={self.acc:<6} OUT={self.output}"
            )

        self.pc = next_pc

    def run(self, max_steps: int = 10000, trace: bool = False) -> List[int]:
        steps = 0
        while not self.halted:
            self.step(trace=trace)
            steps += 1
            if steps > max_steps:
                raise VMError("Execution stopped: maximum number of steps exceeded.")
        return self.output
