"""Optional offline acceptance on the exact public population corpus."""
from hashlib import sha256
import os
from pathlib import Path

import pytest

from stratbox.domains.rosstat.common.population.editions import candidate
from stratbox.domains.rosstat.common.population.records import table_metadata
from stratbox.sdk import DataSpace

CORPUS = (
    ("BUL_MO_2019.zip", "ff2c8a6a3d1185e64d998bce006d31c8c9d65fcde4d2ee9a364fb9463fe7e3c0", 24295, 0, 1),
    ("BUL_MO_2020.zip", "0d918cec7df2e4cda38b17750d3c4fe37aa83a216df8af01e833c1e5b20b3fb5", 23558, 0, 1),
    ("BUL_MO_2021.zip", "2775a2bd56ac2ebf61a1b389874a7f2c965dd52c9a71df66ea991b8b3b4321a2", 22904, 0, 1),
    ("BUL_MO_2022.xlsx", "bfbf55cfb81ee7a31a4d2700878548cb0ab70a464c15c3c94ecb8636bb2bcd33", 22250, 2, 0),
    ("BUL_MO_2023.xlsx", "6759601d7a94dd16c11cb8ef1173e94c5edba10149c4e38c9f10cc4198c2c443", 21069, 2, 0),
    ("BUL_MO_2024.xlsx", "25f020e9a4662d27a06ce7f87b9771004abd9c172a651da62c5be1090f70dcfe", 20407, 0, 0),
    ("Chisl_MO_01-01-2020.xlsx", "b71c309b9467e8204137839edb62d4a804f7bedd45063fe7bb40556626d1fec3", 23558, 0, 1),
    ("Chisl_MO_01-01-2021.xlsx", "58fea3b14350de7e2f4f8836ac04e14983a9103eea63fa668d20b96490ac1171", 22904, 0, 1),
    ("Chisl_MO_01-01-2022.xlsx", "afbeffcd8b5822a9f415ed237dd73dbd134e329eb9e5684127f495a844f7c608", 22242, 2, 0),
    ("Chisl_MO_01-01-2023.xlsx", "6473906f2ea7059a2a2341b6542fb45be8421996a79c42dbf87ca7acbc48f7f1", 21069, 2, 0),
    ("Chisl_MO_01-01-2024.xlsx", "6af1b4c3687ec4fc855977e244c0f68e0ec5eb3bed8c24a826364937375442f2", 20407, 0, 0),
    ("Chisl_MO_01-01-2025.xlsx", "96ec196a9d03c94762f7ded05fd5126217073c4a7029a4b2a3c23038cbf3258d", 19716, 0, 0),
)


def test_publisher_corpus(tmp_path):
    directory = os.getenv("STRATBOX_POPULATION_FIXTURES")
    # Temporary verification on one public acceptance runner. Validate each body before parsing.
    import sys
    if not directory and os.environ.get("GITHUB_ACTIONS") and sys.version_info[:2] == (3, 12):
        from urllib.request import urlopen
        directory = tmp_path / "corpus"
        directory.mkdir()
        root = "https://raw.githubusercontent.com/ForestTiger-GH/tabularium/17edfbabcf0991e71a3f1c2e1726e03ef877b238/data/originals/russia/authorities/rosstat/population-municipalities/"
        for filename, digest, *_ in CORPUS:
            with urlopen(root + filename, timeout=30) as response:
                data = response.read(4000000)
            assert sha256(data).hexdigest() == digest
            (directory / filename).write_bytes(data)
    if not directory:
        pytest.skip("Set STRATBOX_POPULATION_FIXTURES to the checked local corpus")
    source = Path(directory)
    with DataSpace.open(tmp_path / "space", mode="offline") as space:
        for name, digest, count, errors, fractions in CORPUS:
            target, issue = candidate(name)
            assert sha256((source / name).read_bytes()).hexdigest() == digest
            space.import_originals(space.plan_import(target, source, paths=[name]))
            try:
                result = space.run("scenario.series.refresh", target=target, issue=issue)
            except Exception:
                from types import SimpleNamespace
                from stratbox.shared.data.materials.carriers import Material
                from stratbox.domains.rosstat.methods.population.extract import encode
                encode({"material": Material((source / name).read_bytes(), source_id=target),
                        "issue": {"issue_id": issue, "source_name": name}},
                       SimpleNamespace(source_id=target, publication_id=target + ".publications"),
                       SimpleNamespace(parameters={}, budget=None, checkpoint=lambda: None))
                raise
            regions = result.table("regions")
            details = table_metadata(result.table("municipalities"))
            assert details["nonempty_totals"] == count, name
            assert details["findings"].get("component_mismatch", 0) == errors
            assert details["findings"].get("non_integral_person", 0) == fractions
            if name.startswith("BUL"):
                assert table_metadata(regions)["row_count"] == 87
                assert list(regions.metadata["national_deltas"].values()) == [0] * 6
        assert sum(len(space.inventory(target, role="records")) for target in
                   {candidate(name)[0] for name, *_ in CORPUS}) == 24
