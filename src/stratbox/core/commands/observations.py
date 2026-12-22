"""Bound adapters for immutable semantic observation operations."""
from stratbox.shared.data.datasets import operations


def table_extract(inputs, settings, context):
    return operations.table_extract(inputs, settings, context.parameters,
        verify_certificate=getattr(context, "verify_validation_certificate", None))


def table_interpret(inputs, settings, context):
    return operations.table_interpret(inputs, settings, context.parameters,
        verify_certificate=getattr(context, "verify_validation_certificate", None))


def observations_validate(inputs, settings, context):
    from stratbox.shared.data.datasets.statistical import StatisticalTable
    if isinstance(inputs['dataset'], StatisticalTable):
        from stratbox.shared.data.space.statistical_csv import validate_table
        from stratbox.shared.errors import StratboxValueError
        try:
            dataset = inputs['dataset']
            if any(context.parameters.get(k) for k in ('grain', 'expected_issues', 'expected_members')):
                raise ValueError('records.incompatible_controls')
            return {'dataset': dataset, 'assessment': validate_table(dataset)}
        except (ValueError, KeyError, TypeError) as error:
            raise StratboxValueError('statistics.coverage_conflict') from error
    return operations.observations_validate(inputs, settings, context.parameters,
        verify_certificate=getattr(context, "verify_validation_certificate", None))


def observations_select(inputs, settings, context):
    return operations.observations_select(inputs, settings, context.parameters,
        verify_certificate=getattr(context, "verify_validation_certificate", None))


def observations_resolve_revisions(inputs, settings, context):
    return operations.observations_resolve_revisions(inputs, settings, context.parameters,
        verify_certificate=getattr(context, "verify_validation_certificate", None))


def observations_align(inputs, settings, context):
    return operations.observations_align(inputs, settings, context.parameters,
        verify_certificate=getattr(context, "verify_validation_certificate", None))


def observations_merge(inputs, settings, context):
    return operations.observations_merge(inputs, settings, context.parameters,
        verify_certificate=getattr(context, "verify_validation_certificate", None))
