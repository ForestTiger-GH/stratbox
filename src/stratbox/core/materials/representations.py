"""Bounded representation writers with explicit buffered or staged placement."""
from __future__ import annotations
from contextlib import contextmanager
from io import BytesIO
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.data.materials.carriers import Material


class LimitedStream:
    """Seekable sink limit, applied before each allocation or physical write."""

    def __init__(self, stream, limit, budget=None):
        if type(limit) is not int or limit < 0:
            raise StratboxValueError("material.output_limit_invalid")
        self.stream, self.limit, self.budget = stream, limit, budget

    def write(self, data):
        end = self.stream.tell() + len(data)
        if end > self.limit:
            raise StratboxValueError("material.output_limit")
        if self.budget is not None:
            self.budget.check("output_bytes", end)
        written = self.stream.write(data)
        if written != len(data):
            raise StratboxValueError("material.short_write")
        return written

    def __getattr__(self, name):
        return getattr(self.stream, name)

class _RepresentationWriter:
    def __init__(self, stream, properties, *, staged=None, limit, budget):
        self.stream = LimitedStream(stream, limit, budget)
        self.properties, self.staged, self.sealed = properties, staged, None

    def seal(self, **properties):
        if self.sealed is not None:
            raise StratboxValueError("material.already_sealed")
        self.properties.update(properties)
        if self.staged is not None:
            self.sealed = self.staged.seal(**properties)
        else:
            self.sealed = Material(self.stream.getvalue(), **self.properties)
        return self.sealed

@contextmanager
def representation_writer(context, *, placement, max_bytes, **properties):
    budget = getattr(context, "budget", None)
    if placement == "staged":
        stage = getattr(context, "stage", None)
        if not callable(stage):
            raise StratboxValueError("material.staging_context_required")
        with stage(**properties) as builder:
            yield _RepresentationWriter(builder.stream, properties, staged=builder,
                                        limit=max_bytes, budget=budget)
    elif placement == "buffered":
        with BytesIO() as stream:
            yield _RepresentationWriter(stream, properties, limit=max_bytes, budget=budget)
    else:
        raise StratboxValueError("material.placement_invalid")
