from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Iterable

from vm import VMError, VirtualMachine


ROOT = Path(__file__).parent
PROGRAMS_DIR = ROOT / "programs"
DEMO_FILES = [
    "immediate.json",
    "direct.json",
    "indirect.json",
    "main_program.json",
]


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def print_trace(trace_log: Iterable[str]) -> None:
    for line in trace_log:
        print(line)


def run_single_program(path: Path, trace: bool) -> int:
    vm = VirtualMachine()
    data = load_json(path)
    vm.load_program(data)
    output = vm.run(trace=trace)

    print(f"Program: {data.get('name', path.stem)}")
    print(f"Description: {data.get('description', 'No description')}" )
    if trace:
        print("--- Trace ---")
        print_trace(vm.trace_log)
    print(f"Output: {output}")
    print(f"Final ACC: {vm.acc}")
    print("-" * 40)
    return 0


def run_demos(trace: bool) -> int:
    for file_name in DEMO_FILES:
        path = PROGRAMS_DIR / file_name
        if not path.exists():
            print(f"Missing demo file: {path}")
            return 1
        code = run_single_program(path, trace=trace)
        if code != 0:
            return code
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Hands-on 1: Virtual Machine simulator"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser("run", help="Run a single JSON program")
    run_parser.add_argument("file", type=Path, help="Path to JSON program file")
    run_parser.add_argument(
        "--trace", action="store_true", help="Print execution trace"
    )

    demos_parser = subparsers.add_parser(
        "demos", help="Run all addressing mode demos"
    )
    demos_parser.add_argument(
        "--trace", action="store_true", help="Print execution trace"
    )

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    try:
        if args.command == "run":
            return run_single_program(args.file, trace=args.trace)
        if args.command == "demos":
            return run_demos(trace=args.trace)
    except FileNotFoundError:
        print(f"File not found: {args.file}")
        return 1
    except json.JSONDecodeError as exc:
        print(f"Invalid JSON: {exc}")
        return 1
    except VMError as exc:
        print(f"VM error: {exc}")
        return 1

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
