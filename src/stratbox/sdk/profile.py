"""Public composition of a local operating profile and catalog facade."""
from stratbox.core.runtime.profiles import OperatingProfile, PersistentLimits, MaintenancePolicy
from stratbox.sdk.client import StrategyBox


class LocalProfile:
    """Expose one operating owner set through the ordinary StrategyBox API."""

    def __init__(self, directory, *, artifact_root, dataset_root=None, file_locations=(), limits=None,
                 settings=None, providers=None, catalog=None, domains=None, observer=None,
                 errors=None, snapshot=None):
        from stratbox.actions.catalog.assembly import catalog_snapshot
        from stratbox.sdk.bootstrap import payload_codecs
        from stratbox.shared.errors import StratboxValueError
        if snapshot is not None and any(value is not None for value in (catalog,domains,errors)):
            raise StratboxValueError('sdk.snapshot_arguments')
        selected=snapshot or catalog_snapshot(actions=catalog,domains=domains,errors=errors)
        self._runtime = OperatingProfile(directory, artifact_root=artifact_root,
            dataset_root=dataset_root, file_locations=file_locations, limits=limits, providers=providers,
            payload_codecs=payload_codecs(selected))
        try:
            self.box = StrategyBox(settings=settings, providers=self._runtime.providers,
                journal=self._runtime.journal, observer=observer, snapshot=selected,
                admission_guard=self._runtime.admit, session_factory=self._runtime.session)
        except BaseException:
            self._runtime.close()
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
        # Binding the facade first establishes the profile's sole service.
        self.box.session
        return self._runtime.export_recovery(destination, **options)

    def close(self):
        try:
            self.box.close(wait=True)
        finally:
            self._runtime.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
