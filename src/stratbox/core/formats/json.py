"""Bounded JSON physical values with exact numbers and source lexemes."""
from __future__ import annotations

from decimal import Context, Decimal, InvalidOperation
from json import JSONDecodeError
from json.decoder import scanstring
from json.scanner import NUMBER_RE
import re
import sys

from stratbox.core.materials.access import bounded_material_bytes
from stratbox.core.materials.attribution import evidence_original
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.configuration import parameter
from stratbox.shared.data.physical import JsonEvidence
from stratbox.shared.errors.failures import ExecutionFailure


_WHITESPACE = re.compile(r"[ \t\n\r]*")
_MAX_DEPTH = 128
_MAX_NODES = 1_000_000
_MAX_NUMBER_CHARS = 4096


class _Reader:
    def __init__(self, source, context, *, depth_limit, node_limit, number_limit):
        self.source = source
        self.context = context
        self.budget = getattr(context, "budget", None)
        self.depth_limit = depth_limit
        self.node_limit = node_limit
        self.number_limit = number_limit
        self.position = self.nodes = 0
        self.tokens = {}
        self.decimal_context = Context(flags=[], traps=[InvalidOperation])

    def _peek(self):
        self.position = _WHITESPACE.match(self.source, self.position).end()
        return self.source[self.position:self.position + 1]

    def _take(self, delimiter):
        if self._peek() != delimiter:
            return False
        self.position += 1
        return True

    def _string(self):
        try:
            value, self.position = scanstring(self.source, self.position + 1, True)
        except JSONDecodeError:
            raise ExecutionFailure("json.invalid_document") from None
        return value

    def _object(self, path):
        self.position += 1
        result = {}
        if self._take("}"):
            return result
        while True:
            if self._peek() != '"':
                raise ExecutionFailure("json.invalid_document")
            key = self._string()
            if key in result:
                raise ExecutionFailure("json.duplicate_key")
            if not self._take(":"):
                raise ExecutionFailure("json.invalid_document")
            result[key] = self._value((*path, key))
            if self._take("}"):
                return result
            if not self._take(","):
                raise ExecutionFailure("json.invalid_document")

    def _array(self, path):
        self.position += 1
        result = []
        if self._take("]"):
            return ()
        while True:
            result.append(self._value((*path, len(result))))
            if self._take("]"):
                return tuple(result)
            if not self._take(","):
                raise ExecutionFailure("json.invalid_document")

    def _scalar(self, token, path):
        if token == '"':
            return self._string()
        for spelling, value in (("true", True), ("false", False), ("null", None)):
            if self.source.startswith(spelling, self.position):
                self.position += len(spelling)
                return value
        if self.source.startswith(("NaN", "Infinity", "-Infinity"), self.position):
            raise ExecutionFailure("json.nonfinite")
        number = NUMBER_RE.match(self.source, self.position)
        if number is None:
            raise ExecutionFailure("json.invalid_document")
        if number.end() - self.position > self.number_limit:
            raise ExecutionFailure("json.number_limit")
        self.position = number.end()
        lexical = number[0]
        try:
            if number[2] is not None or number[3] is not None:
                value = Decimal(lexical, context=self.decimal_context)
            else:
                integer_limit = getattr(sys, 'get_int_max_str_digits', lambda: 0)()
                if integer_limit and len(number[1].lstrip("-")) > integer_limit:
                    raise ExecutionFailure("json.number_limit")
                value = int(lexical)
        except (InvalidOperation, ValueError):
            raise ExecutionFailure("json.number_limit") from None
        self.tokens[path] = lexical
        return value

    def _value(self, path):
        self.context.checkpoint()
        if len(path) > self.depth_limit or self.nodes == self.node_limit:
            raise ExecutionFailure("json.structure_limit")
        self.nodes += 1
        token = self._peek()
        if self.budget is not None:
            self.budget.charge("objects" if token in {"{", "["} else "cells", 1)
        if token == "{":
            return self._object(path)
        if token == "[":
            return self._array(path)
        return self._scalar(token, path)

    def read(self):
        value = self._value(())
        if self._peek():
            raise ExecutionFailure("json.invalid_document")
        return value


def json_decode(inputs, settings, parameters, context):
    original = inputs["material"]
    material = evidence_original(original)
    data = bounded_material_bytes(original, context, max_bytes=min(
        parameter(parameters, settings, "max_bytes", 128 * 1024**2),
        parameter(parameters, settings, "max_materialized_bytes", 32 * 1024**2)))
    try:
        source = data.decode(material.charset or "utf-8-sig")
    except (UnicodeDecodeError, LookupError):
        raise ExecutionFailure("json.encoding_invalid") from None
    reader = _Reader(source, context,
        depth_limit=min(parameter(parameters, settings, "max_nesting", _MAX_DEPTH), _MAX_DEPTH),
        node_limit=min(parameter(parameters, settings, "max_nodes", _MAX_NODES), _MAX_NODES),
        number_limit=min(parameter(parameters, settings, "max_number_chars", _MAX_NUMBER_CHARS), _MAX_NUMBER_CHARS))
    value = reader.read()
    assessment = Assessment("complete", qualifications=frozenset({"decoded_physical"}))
    return {"physical": JsonEvidence(material, value, assessment, tokens=reader.tokens)}
