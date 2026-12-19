"""Public composition of a local operating profile and catalog facade."""
from stratbox.core.runtime.profiles import OperatingProfile, PersistentLimits, MaintenancePolicy
from stratbox.sdk.client import StrategyBox


class LocalProfile:
    """Expose one operating owner set through the ordinary StrategyBox API."""

    def __init__(self, directory, *, artifact_root, dataset_root=None, file_locations=(), limits=None,
                 settings=None, providers=None, catalog=None, domains=None, observer=None,
                 errors=None, snapshot=None, provider_discovery=None, provider_policy=None):
        from stratbox.actions.catalog.assembly import CatalogSnapshot, catalog_snapshot
        from stratbox.sdk.bootstrap import payload_codecs
        from stratbox.shared.errors import StratboxTypeError, StratboxValueError
        if snapshot is not None:
            if not isinstance(snapshot, CatalogSnapshot):
                raise StratboxTypeError('sdk.snapshot_invalid')
            if any(value is not None for value in (catalog, domains, errors)):
                raise StratboxValueError('sdk.snapshot_arguments')
        selected = snapshot if snapshot is not None else catalog_snapshot(actions=catalog, domains=domains, errors=errors)
        self._runtime = OperatingProfile(directory, artifact_root=artifact_root,
            dataset_root=dataset_root, file_locations=file_locations, limits=limits, providers=providers,
            settings=settings, provider_discovery=provider_discovery, provider_policy=provider_policy,
            observer=observer,
            catalog_identity=selected.identity,
            error_catalog=selected.errors, payload_codecs=payload_codecs(selected))
        try:
            self.box = StrategyBox._from_profile(self._runtime, selected)
        except BaseException:
            try:
                self._runtime.close()
            except BaseException:
                # The profile rollback has already released its owner resources.
                pass
            raise

    @property
    def directory(self):
        return self._runtime.directory

    @property
    def artifact_root(self):
        return self._runtime.artifact_root

    @property
    def dataset_root(self):
        return self._runtime.dataset_root

    @property
    def limits(self):
        return self._runtime.limits

    @property
    def provider_policy(self):
        return self._runtime.configuration.provider_policy

    @property
    def providers(self):
        return self._runtime.providers

    @property
    def journal(self):
        return self._runtime.journal

    def maintain(self, **options):
        return self._runtime.maintain(**options)

    def preview_maintenance(self, *, policy=None):
        return self._runtime.preview_maintenance(policy=policy)

    def usage(self):
        return self._runtime.usage()

    def export_recovery(self, destination, **options):
        return self._runtime.export_recovery(destination, **options)

    def close(self, *, wait=True, cancel=False):
        self.box.close(wait=wait, cancel=cancel)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
