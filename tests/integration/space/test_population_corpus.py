"""Optional offline acceptance on the exact public population corpus."""
from datetime import date
from hashlib import sha256
import os
from pathlib import Path

import pytest

from stratbox.actions.products.regional_mart.periods.inputs.real_economy import extract
from stratbox.domains.rosstat.common.population.editions import BULLETIN, OPERATIONAL, candidate
from stratbox.domains.rosstat.common.population.records import rows, table_metadata
from stratbox.sdk import DataSpace
from stratbox.sdk.analytical.regional.inputs import sources
from tests.integration.standard_routes.test_regional_economy import _Collector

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


def _spots(space, ref, *addresses):
    items = rows(space.read(ref), "municipalities", ref.metadata["target"],
                 ref.metadata["issue"], metadata=table_metadata(ref),
                 source_hash=ref.metadata["source_sha256"])
    return {int(row["source_row"]): row for row in items if int(row["source_row"]) in addresses}


def test_publisher_corpus(tmp_path):
    directory = os.getenv("STRATBOX_POPULATION_FIXTURES")
    if not directory:
        pytest.skip("Set STRATBOX_POPULATION_FIXTURES to the checked local corpus")
    source = Path(directory)
    with DataSpace.open(tmp_path / "space", mode="offline") as space:
        # A later bulletin supersedes a pinned estimate. Other years exercise the opposite order.
        sequence = sorted(CORPUS, key=lambda x: candidate(x[0]) != (OPERATIONAL, "2023"))
        for name, digest, count, errors, fractions in sequence:
            target, issue = candidate(name)
            assert sha256((source / name).read_bytes()).hexdigest() == digest
            space.import_originals(space.plan_import(target, source, paths=[name]))
            result = space.run("scenario.series.refresh", target=target, issue=issue)
            regions = result.table("regions")
            details = table_metadata(result.table("municipalities"))
            assert details["nonempty_totals"] == count, name
            assert details["findings"].get("component_mismatch", 0) == errors
            assert details["findings"].get("non_integral_person", 0) == fractions
            if (target, issue) == (OPERATIONAL, "2023"):
                assert regions.metadata["release_status"] == "preliminary"
                early = space.pin_population("2023")
            if target == BULLETIN:
                assert table_metadata(regions)["row_count"] == 87
                assert list(regions.metadata["national_deltas"].values()) == [0] * 6
        assert sum(len(space.inventory(target, role="records")) for target in
                   {candidate(name)[0] for name, *_ in CORPUS}) == 24

        live = space.select_population()
        assert [(choice.issue, choice.target) for choice in live] == [
            (str(year), BULLETIN if year < 2025 else OPERATIONAL) for year in range(2019, 2026)]
        assert all(not choice.restriction for choice in live)
        previous, = space.select_population(pinned=early)
        assert _spots(space, previous.municipalities_ref, 4263)[4263]["total"] == "309618"
        by_year = {item.issue: item for item in live}
        assert _spots(space, by_year["2023"].municipalities_ref, 4262)[4262]["total"] == "309619"
        assert by_year["2019"].regions_ref.metadata["regional_differences"]
        empty = _spots(space, by_year["2022"].municipalities_ref, 76, 77)
        assert empty[76]["total"] == "" and empty[77]["total"] == "64558"
        separate = _spots(space, by_year["2025"].municipalities_ref, 18234, 18235)
        assert {item["source_code"] for item in separate.values()} == {"7100000000"}
        assert len({item["perimeter"] for item in separate.values()}) == 2

        refs, bound = sources(space, (BULLETIN,), date(2026, 1, 1), None)
        assert len(refs) == len(bound) == 6 and {r.member for r in refs} == {"regions/part-0001.csv"}
        end = {date(y, 12, 31) for y in range(2019, 2025)}
        adygea = {}
        for source_item in bound:
            sink = _Collector(source_item)
            sink.months = tuple(sorted(end))
            extract(source_item, sink)
            assert len(sink.facts) == 87
            for (metric, identity, period), (value, status, _, day) in sink.facts.items():
                assert metric == "population.permanent" and period == date(day.year - 1, 12, 31)
                if identity == "sb-ru:adygea@subject":
                    assert status == "observed"
                    adygea[period] = value
        assert adygea.keys() == end
        assert adygea[date(2023, 12, 31)] == 500591 and adygea[date(2024, 12, 31)] == 500731

        members = [r for item in live for r in item.records_refs]
        model = space.universe.population_model()
        facts = space.universe.integrate(members, **model)
        assert facts.rows == sum(table_metadata(r)["observation_count"] for r in members)
        assert facts.facts == 87 * (6 * 6 + 3) and facts.conflicts == 0
        assert facts.unmapped == facts.rows - facts.facts
        current = by_year["2025"]
        refresh = space.run("scenario.series.refresh", target=current.target, issue=current.issue)
        assert {r.key for r in refresh.records_refs} == {r.key for r in current.records_refs}
        assert not space.store.list("readables")
        print("Population corpus verified", len(live), len(bound), facts.rows, facts.facts, facts.unmapped)


@pytest.mark.parametrize("year,digest,subjects,totals", [
    ("2012", "83d9a6a0026235542e03a570927891af3e0bb0e54df0433d5b30d4b001521ecd", 84, 25896),
    ("2013", "37791d3230211395628d7e8cb92b42ecc84e847f6b8d0794646062827b587218", 85, 25764),
    ("2014", "37ab79dfc4e880d1d5c132cba5bd51f419d6d0918f469da90dcb71042bdd2cba", 85, 25521),
    ("2015", "ba73d81709f45613d36b6e4a24754b0c0482abd3e79f57d2e0e00f4825ab6531", 87, 25670),
    ("2016", "80f0c44b09ba4ab244d5cf2e75a1f602dd2bbcc6819a0cc789f0406a54f51d3b", 87, 25148),
    ("2017", "53405c960a0875b4ef8057543bab1a2b6f060d13d54fd32c99354c3ac92b7909", 87, 25034),
    ("2018", "18d7be8b1de957a8d5ab46e1dde7245221ede8e54b4521e6388d4dd5ffcb501e", 87, 24655),
])
def test_early_bulletins(year, digest, subjects, totals):
    from stratbox.domains.rosstat.common.population.records import MEMBERS
    from stratbox.sdk import StrategyBox
    from stratbox.shared.data.materials.carriers import Material

    directory = os.getenv("STRATBOX_POPULATION_FIXTURES")
    if not directory:
        pytest.skip("Set STRATBOX_POPULATION_FIXTURES to the checked local corpus")
    path = Path(directory) / f"BUL_MO_{year}.zip"
    data = path.read_bytes()
    assert sha256(data).hexdigest() == digest
    with StrategyBox(providers={"http": None}, provider_discovery=False) as box:
        with box.invoke("operation.rosstat.population.extract", target=BULLETIN,
                        inputs={"material": Material(data, source_id=BULLETIN)},
                        parameters={"format": "zip", "issue_id": year}) as result:
            result.require()
            meta = result.output("metadata")
            tables = meta["tables"]
            assert tables[MEMBERS["municipalities"]]["nonempty_totals"] == totals
            regions = list(rows(result.output("regions"), "regions", BULLETIN, year,
                                source_hash=digest, metadata=tables[MEMBERS["regions"]]))
            assert len(regions) == subjects
            assert len({r["region_id"] for r in regions}) == subjects
            if year == "2012":
                assert all(r["source_table"] == "municipalities" for r in regions)
            else:
                assert list(meta["national_deltas"].values()) == [0] * (6 if year == "2018" else 3)
                assert all(r["source_table"] == "regions" for r in regions)
            if year != "2018":
                assert all(not r["average_total"] and not r["average_start"] for r in regions)
            if year == "2014":
                moscow = next(r for r in regions if r["region_id"] == "sb-ru:moscow-oblast@subject")
                assert (moscow["total"], moscow["rural"]) == ("7133620", "1315943")
