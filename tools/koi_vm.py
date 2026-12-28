#!/usr/bin/env python3
"""Assembler helper cho IFix VM bytecode (branch label, ldstr, float, ...)."""
from __future__ import annotations

import struct
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import ifix_asm  # noqa: E402
import ifix_codec as ic  # noqa: E402
import koi_hooklib as kh  # noqa: E402


def op(name: str) -> int:
    return ifix_asm.OPINDEX[name]


class Asm:
    def __init__(self, b: ic.IFixBinary, locals_count: int = 0, max_stack: int = 8) -> None:
        self.b = b
        self.locals = locals_count
        self.max_stack = max_stack
        self.ins: list[tuple[int, int]] = []
        self.labels: dict[str, int] = {}
        self.fixups: list[tuple[int, str]] = []

    def label(self, name: str) -> None:
        if name in self.labels:
            raise ValueError(f"duplicate label: {name}")
        self.labels[name] = len(self.ins)

    def emit(self, name: str, arg: int = 0) -> int:
        self.ins.append((op(name), arg))
        return len(self.ins) - 1

    def branch(self, name: str, label: str) -> int:
        idx = self.emit(name, 0)
        self.fixups.append((idx, label))
        return idx

    def ldstr(self, s: str) -> None:
        self.emit("Ldstr", kh.ensure_string(self.b, s))

    def ldnull(self) -> None:
        self.emit("Ldnull", 0)

    def ldc_i4(self, v: int) -> None:
        self.emit("Ldc_I4", int(v))

    def ldc_r4(self, v: float) -> None:
        self.emit("Ldc_R4", struct.unpack("<i", struct.pack("<f", float(v)))[0])

    def ldarg(self, i: int) -> None:
        self.emit("Ldarg", i)

    def starg(self, i: int) -> None:
        self.emit("Starg", i)

    def ldloc(self, i: int) -> None:
        self.emit("Ldloc", i)

    def stloc(self, i: int) -> None:
        self.emit("Stloc", i)

    def call(self, ext: int, nargs: int, pop: bool = False) -> None:
        self.emit("CallExtern", (nargs << 16) | ext)
        if pop:
            self.emit("Pop")

    def newobj(self, ext: int, nargs: int) -> None:
        self.emit("Newobj", (nargs << 16) | ext)

    def rect(self, rect_ctor_ext: int, x, y, w, h) -> None:
        """Push new Rect(x,y,w,h). x/y/w/h: float/int literal or ('ldloc', i)."""
        for v in (x, y, w, h):
            if isinstance(v, tuple) and v[0] == "ldloc":
                self.ldloc(v[1])
            elif isinstance(v, tuple) and v[0] == "int":
                self.ldc_i4(v[1])
                self.emit("Conv_R4")
            else:
                self.ldc_r4(v)
        self.newobj(rect_ctor_ext, 4)

    def finalize(self) -> ic.MethodDef:
        # VM branch: pc += pc->Operand (pc dang tro vao chinh lenh branch),
        # va sau khi chen StackSpace o dau thi bytecode index = ins index + 1.
        # target_bytecode - branch_bytecode = (target + 1) - (idx + 1) = target - idx.
        for idx, label in self.fixups:
            target = self.labels[label]
            self.ins[idx] = (self.ins[idx][0], target - idx)
        # StackSpace phai la instruction 0; chen vao khong lam doi offset tuong doi
        body = [(op("StackSpace"), (self.locals << 16) | self.max_stack)] + self.ins
        return ic.MethodDef(body, [])

    def add_method(self) -> int:
        mid = len(self.b.methods)
        self.b.methods.append(self.finalize())
        return mid
