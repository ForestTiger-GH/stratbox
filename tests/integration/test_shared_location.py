"""Two independent client caches and a create-only local test recipient."""
from contextlib import nullcontext
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from stratbox.sdk.space import DataSpace, SharedRoot, PublicationError, SpaceResult, HostRoot
from stratbox.sdk.space.results.shared_directory import visible
from stratbox.core.storage.filestore import FileStat


class Files:
    scope_id = "fixture"
    fail = None

    def __init__(self, path):
        self.base = path
        self.writes = []

    def check_root(self):
        if not self.base.is_dir():
            raise FileNotFoundError()

    def stat(self, name):
        p = self.base / visible(name)
        if not p.exists():
            return None
        return FileStat(name, p.is_file(), p.is_dir(), p.stat().st_size)

    def listdir(self, name):
        return [i.name for i in (self.base / visible(name)).iterdir()]

    def open_read(self, name):
        return (self.base / visible(name)).open("rb")

    def ensure_parent(self, name):
        self.check_root()
        (self.base / visible(name)).parent.mkdir(parents=True, exist_ok=True)

    def write_new(self, name, chunks):
        path = self.base / visible(name)
        with path.open("xb") as out:
            for chunk in chunks:
                out.write(chunk)
        self.writes.append(name)
        if self.fail == len(self.writes):
            raise TimeoutError("synthetic: this text must stay private")


class SharedTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.root = self.base / "shared"
        self.root.mkdir()
        self.files = Files(self.root)

    def location(self, user="one"):
        return SharedRoot(lambda: nullcontext(self.files), state=self.base / user)

    def result(self, space, count=1):
        refs = []
        for index in range(count):
            refs.extend(space.store.publish("originals",
                "russia/authorities/cbr/category/rolling/basic" + str(index),
                {"source.xlsx": b"data" + bytes([index])},
                metadata={"original_names": {"source.xlsx": f"{index:02}.xlsx"}}, basis="local"))
        return SpaceResult(space.store, self.base / "demo", {"task": {"run_id": "test"},
            "outcome": {"execution": "succeeded"}}, tuple(refs))

    def test_repeat_and_second_user(self):
        first = self.location()
        with DataSpace.open(first, mode="offline") as space:
            result = self.result(space)
            name = result.selection[0].relative_path
            self.assertEqual(space.freeze(result.selection, mode="tree").members, (name,))
            report = first.publish(space, result)
            self.assertEqual(report.confirmed, 1)
            self.assertEqual(first.publish(space, result).written, 0)
            self.assertTrue((self.root / name).is_file())
            self.assertFalse((self.root / ".stratbox").exists())
            self.assertEqual(len(self.files.writes), 2)
        second = self.location("two")
        with DataSpace.open(second, mode="offline") as space:
            self.assertEqual(second.imported, 1)
            self.assertEqual(space.read(space.store.list("originals")[0]), b"data\x00")

    def test_lost_reply_resumes_with_lookup(self):
        location = self.location()
        self.files.fail = 2
        with DataSpace.open(location, mode="offline") as space:
            result = self.result(space, 3)
            with self.assertRaises(PublicationError) as ctx:
                location.publish(space, result)
            self.assertNotIn("synthetic", str(ctx.exception))
            self.assertEqual(location.last.confirmed, 1)
            self.assertEqual(location.last.uncertain, 1)
            self.assertEqual(location.releases(), ())
        with DataSpace.open(location, mode="offline") as space:
            result = self.result(space, 3)
            self.assertEqual(location.publish(space, result).confirmed, 3)
            self.assertEqual(len(set(self.files.writes)), 4)
            self.assertEqual(len(self.files.writes), 4)

    def test_version_and_integrity(self):
        location = self.location()
        with DataSpace.open(location, mode="offline") as space:
            result = self.result(space)
            name = result.selection[0].relative_path
            self.files.ensure_parent(name)
            old = self.root / name
            old.write_bytes(b"prior")
            self.assertEqual(location.publish(space, result).versions, 1)
            self.assertEqual(old.read_bytes(), b"prior")
            (self.root / self.files.writes[0]).write_bytes(b"wrong")
        with self.assertRaises(ValueError):
            with DataSpace.open(self.location("other"), mode="offline"):
                self.fail("corrupt payload was accepted")

    def test_missing_root_and_changed_scope(self):
        target = self.location()
        self.root.rmdir()
        with self.assertRaises(FileNotFoundError):
            target.prepare()
        self.assertFalse(self.root.exists())
        self.files.scope_id = "other"
        with self.assertRaises(ValueError):
            target.prepare()

    def test_host_root_preserves_other_files(self):
        marker = self.root / "sample.txt"
        marker.write_bytes(b"unchanged")
        with self.assertRaises(ValueError):
            DataSpace.open(self.root, mode="offline")
        with DataSpace.open(HostRoot(self.root), mode="offline") as space:
            self.assertEqual(space.root, self.root)
        self.assertEqual(marker.read_bytes(), b"unchanged")


if __name__ == "__main__":
    unittest.main()
