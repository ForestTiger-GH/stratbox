"""Functional action stages, independent of admitted data and processing policy."""

ACTION_STAGES = frozenset({
    'locate', 'inspect', 'acquire', 'decode', 'readable', 'extract', 'validate',
    'align', 'calculate', 'prepare', 'render', 'retain', 'release', 'deliver', 'maintain', 'notify',
})
