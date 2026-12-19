"""One-shot validated observation stream. Only the owner holds its file handle."""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import json
from tempfile import SpooledTemporaryFile
from time import monotonic

from .registry import encode, digest


@dataclass(frozen=True)
class Limits:
    max_rows: int = 5_000_000
    max_file_bytes: int = 128 * 1024**2
    max_input_bytes: int = 4 * 1024**3
    max_stage_bytes: int = 8 * 1024**3
    max_row_bytes: int = 2 * 1024**2
    memory_bytes: int = 8 * 1024**2
    max_seconds: int = 3600
    max_unmapped: int = 5_000_000
    max_raw_rows: int = 5_000_000

    def __post_init__(self):
        if any(type(x) is not int or x < 1 for x in vars(self).values()):
            raise ValueError("universe.invalid_policy")


class Budget:
    def __init__(self, limits, checkpoint):
        self.limits = limits
        self.checkpoint = checkpoint
        self.deadline = monotonic() + limits.max_seconds

    def check(self):
        if self.checkpoint is not None:
            self.checkpoint()
        if monotonic() > self.deadline:
            raise TimeoutError("universe.time_limit")

    def admit(self, snapshot, audit, strict, min_facts):
        self.check()
        if snapshot.rows > self.limits.max_rows:
            raise ValueError("universe.row_limit")
        if audit["max_row_bytes"] > self.limits.max_row_bytes:
            raise ValueError("universe.field_limit")
        if audit["bytes"] > self.limits.max_stage_bytes:
            raise ValueError("universe.stage_limit")
        if audit["raw_rows"] > self.limits.max_raw_rows:
            raise ValueError("universe.raw_row_limit")
        if snapshot.unmapped > self.limits.max_unmapped:
            raise ValueError("universe.unmapped_limit")
        if strict and (snapshot.unmapped or snapshot.conflicts or snapshot.gaps):
            raise ValueError("universe.unresolved_inputs")
        if snapshot.facts < min_facts:
            raise ValueError("universe.insufficient_facts")


class Stage:
    """Decode before taking the writer lease. Reverify all bytes during SQL insertion."""

    def __init__(self, members, budget):
        self.members, self.budget = tuple(members), budget
        self.file = SpooledTemporaryFile(max_size=budget.limits.memory_bytes, mode="w+b")
        self.audit = None

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.file.close()

    def prepare(self, read, profiles):
        if self.audit is not None:
            raise ValueError("universe.stage_closed")
        limits = self.budget.limits
        state = sha256()
        total = raw = max_row_bytes = 0
        counts = []
        for pos, ref in enumerate(self.members):
            self.budget.check()
            count = 0
            for count, (value, restriction) in enumerate(read(ref, profiles[pos]), 1):
                total += 1
                if total > limits.max_rows:
                    raise ValueError("universe.row_limit")
                if total % 256 == 0:
                    self.budget.check()
                frame = encode([pos, count, value, restriction]) + b"\n"
                max_row_bytes = max(max_row_bytes, len(frame))
                if max_row_bytes > limits.max_row_bytes:
                    raise ValueError("universe.field_limit")
                if self.file.tell() + len(frame) > limits.max_stage_bytes:
                    raise ValueError("universe.stage_limit")
                state.update(frame)
                self.file.write(frame)
            if not count:
                raise ValueError("universe.empty_table")
            info = ref.metadata.get("tables", {}).get(ref.member, ref.metadata)
            raw_count = info.get("row_count", count)
            if type(raw_count) is not int or raw_count <= 0:
                raise ValueError("universe.record_count_invalid")
            if info.get("observation_count", count) != count or (
                    profiles[pos] == "source-observations.v1" and raw_count != count):
                raise ValueError("universe.observation_count_mismatch")
            raw += raw_count
            if raw > limits.max_raw_rows:
                raise ValueError("universe.raw_row_limit")
            counts.append((raw_count, count))
        self.audit = dict(sha256=state.hexdigest(), bytes=self.file.tell(), counts=counts,
                          raw_rows=raw, rows=total, max_row_bytes=max_row_bytes,
                          scope=digest([[m.key, m.sha256] for m in self.members]))

    def __iter__(self):
        if self.audit is None:
            raise ValueError("universe.stage_incomplete")
        self.file.seek(0)
        state = sha256()
        total = 0
        for line in self.file:
            total += 1
            if total % 256 == 0:
                self.budget.check()
            pos, ordinal, row, restriction = json.loads(line)
            state.update(line)
            yield self.members[pos], ordinal, row, restriction
        if (state.hexdigest() != self.audit["sha256"] or total != self.audit["rows"]
                or self.file.tell() != self.audit["bytes"]):
            raise ValueError("universe.stage_changed")
        self.budget.check()
