"""Inverse for the complete, identity-preserving source-observations profile."""
from dataclasses import replace
import json

from stratbox.shared.data.codecs.portable import restore_tree
from stratbox.shared.data.datasets.models import SourceDataset


def reconstruct_source(meta, rows):
    if not meta.get('dataset_shell') or not meta.get('dataset_identity'):
        raise ValueError('records.basis_required')
    shell = restore_tree(json.loads(meta['dataset_shell']), max_nodes=100_000)
    if (type(shell) is not SourceDataset or shell.rows or shell.native is not None
            or shell.source_id != meta['target'] or meta['issue'] and shell.issue_id != meta['issue']):
        raise ValueError('records.qualified_shell_required')
    result = replace(shell, rows=rows)
    if result.assessment.status != meta['coverage'] or result.identity != meta['dataset_identity']:
        raise ValueError('records.dataset_identity_mismatch')
    return result
