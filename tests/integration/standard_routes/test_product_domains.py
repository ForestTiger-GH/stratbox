"""Every baseline product enters managed composition through real domain work.

Twelve baseline IDs map to eleven logical definitions: the two KEP2 formats
share one monthly selection. Controlled inputs preserve their source limits.
"""
from dataclasses import replace
from datetime import datetime, timezone
from io import BytesIO

import pytest

from stratbox.core.storage.filestore import LocalFileStore
from stratbox.sdk import StrategyBox
from stratbox.sdk.profile import LocalProfile
from stratbox.shared.data.product_lifecycle import ProductPublicationIntent, ProductScope, ProductUseRequest
from stratbox.shared.data.qualifications import ScopeRef
from stratbox.shared.data.selection import ObservationQuery
from product_domain_fixtures import BASELINE_PRODUCT_PROFILES, FixtureHTTP, domain_content


AUTHORED_PROOF_LIMITS = {
    'cbr.industries.workbook': 32 * 1024**2,
    'cbr.industries.issue_workbook': 64 * 1024**2,
    'fns.1yur.regional': 8 * 1024**2,
    'rosstat.kep2.monthly': 16 * 1024**2,
}


def requirements_for(box, product_id, format, *, selection='controlled-selected-source'):
    contract = box.products.definition(product_id).product_contract
    scope = ProductScope(product_id, contract.slot_policy,
        tuple((axis, '802' if axis == 'form' else selection)
              for axis in contract.required_axes),
        'selected', ScopeRef('product', product_id), knowledge_policy='pinned',
        knowledge_cut=box.session.evidence.knowledge_cut(), evaluated_at=datetime.now(timezone.utc))
    requirements = box.products.requirements(scope)
    profile = next(profile for profile in requirements.profiles if profile.format == format)
    requirements = replace(requirements, policy=replace(requirements.policy,
        required_profiles=(profile.profile_id,)))
    return requirements, profile


def form_members(box, product_id, requirements, profile, contents):
    members = []
    for role, result in contents.items():
        role = 'content_' + profile.format if product_id == 'rosstat.kep2.monthly' else role
        rule = next(rule for rule in requirements.member_rules if rule.role == role)
        formed = box.invoke('operation.product.member', target=product_id,
            inputs={'dataset': box.evidence.bind(result.accepted_use('dataset')),
                'key': rule.key, 'profile': profile,
                'destination': product_id + '/' + profile.format + '/' + role},
            parameters={'format': profile.format})
        assert formed.outcome == 'succeeded', formed.diagnostics
        member = formed.output('member')
        assert member.content == result.accepted_use('dataset')
        assert member.artifact.byte_identity == member.artifact.reference.identity
        members.append(member)
    return tuple(members)


def qualify(box, requirements, members):
    assembled = box.invoke('command.release.assemble', inputs={
        'requirements': requirements, 'members': members})
    assert assembled.outcome == 'succeeded', assembled.diagnostics
    assessed = box.invoke('command.product.qualify', inputs={
        'candidate': box.evidence.bind(assembled.accepted_use('candidate'))})
    assert assessed.outcome == 'succeeded', assessed.diagnostics
    return assembled, assessed


@pytest.mark.parametrize('baseline_id,product_id,format', BASELINE_PRODUCT_PROFILES,
    ids=[item[0] for item in BASELINE_PRODUCT_PROFILES])
def test_all_baseline_products_have_real_managed_entrances_with_explicit_limits(
        tmp_path, record_property, baseline_id, product_id, format):
    with LocalProfile(tmp_path / 'profile', artifact_root=tmp_path / 'artifacts',
            providers={'http': FixtureHTTP()}) as local:
        box = local.box
        contents = domain_content(box, product_id)
        selection = 'controlled-selected-source'
        if product_id == 'cbr.industries.workbook':
            # The workbook promises one selected industry. The complete native
            # publisher table remains available through its exact parent ref.
            source = contents['content']
            record_property('source_decoded_bytes', local.box.session.evidence.value_size(source.accepted_use('dataset')))
            selection = 'agriculture_hunting_forestry'
            selected = box.invoke('command.observations.select',
                target='cbr.corporate_lending.debt_0105a', inputs={
                    'dataset': box.evidence.bind(source.accepted_use('dataset')),
                    'query': ObservationQuery(metrics=(selection,), max_items=20000)})
            assert selected.outcome == 'succeeded', selected.diagnostics
            assert len(source.output('dataset').rows) == 14976
            assert len(selected.output('dataset').rows) == 576
            assert selected.output('dataset').native is None
            record_property('selected_decoded_bytes', local.box.session.evidence.value_size(selected.accepted_use('dataset')))
            contents = {'content': selected}
        if product_id in AUTHORED_PROOF_LIMITS and product_id != 'cbr.industries.workbook':
            record_property('source_decoded_bytes',
                local.box.session.evidence.value_size(contents['content'].accepted_use('dataset')))
        requirements, profile = requirements_for(box, product_id, format, selection=selection)
        record_property('max_proof_bytes', requirements.limits.max_proof_bytes)
        members = form_members(box, product_id, requirements, profile, contents)
        if product_id in AUTHORED_PROOF_LIMITS:
            assert requirements.limits.max_proof_bytes == AUTHORED_PROOF_LIMITS[product_id]
            # Leave room for canonical headers, then exhaust the content-proof
            # budget independently of compact encoding and physical read sharing.
            probe_bytes = (256 * 1024 if baseline_id in {
                'fns.1yur.regional', 'rosstat.kep2.monthly.xlsx'} else 4 * 1024**2)
            insufficient_limit = replace(requirements, limits=replace(requirements.limits,
                max_proof_bytes=probe_bytes))
            _, limited = qualify(box, insufficient_limit, members)
            limited_assessment = limited.output('assessment')
            assert limited_assessment.outcome == 'unknown' and not limited_assessment.complete
            assert any(finding.code in {'evidence.page_limit', 'evidence.object_limit'}
                for finding in limited_assessment.findings)
            assert not box.products.editions().records
        assembled, assessed = qualify(box, requirements, members)
        assessment = assessed.output('assessment')
        assert assembled.output('candidate').coverage.status == 'complete'
        expected = 'fail' if product_id == 'cbr.sors.workbook' else 'pass'
        assert assessment.outcome == expected, (baseline_id, assessment.findings,
            tuple((role, result.output('dataset').assessment) for role, result in contents.items()))
        if expected == 'pass':
            assert assessment.complete
            assert not any(finding.code == 'evidence.page_limit' for finding in assessment.findings)
            sealed = box.invoke('command.product.seal', inputs={
                'candidate': box.evidence.bind(assembled.accepted_use('candidate')),
                'assessment': box.evidence.bind(assessed.accepted_use('assessment'))})
            assert sealed.outcome == 'succeeded', sealed.diagnostics
            edition = sealed.output('edition')
            assert edition.manifest.members == assembled.output('candidate').manifest.members
            assert box.products.edition(sealed.accepted_use('edition')).manifest_identity == edition.manifest_identity
        else:
            # The actual solver certified its one-region mathematical kernel.
            # The domain's full-source contract still requires all publisher
            # roles and exact accepted acquisition ancestry for publication.
            assert contents['content'].output('dataset').native.source_bundle.coverage.status == 'partial'
            assert not box.products.editions().records
        _, missing = qualify(box, requirements, ())
        assert missing.output('assessment').outcome == 'fail'
        assert not box.products.current(requirements.slot).current
        if product_id in AUTHORED_PROOF_LIMITS:
            intent = ProductPublicationIntent('controlled-selected-publication', 'publish',
                requirements.slot, box.products.current(requirements.slot),
                sealed.accepted_use('edition'), 'Controlled selected-scope qualification.',
                datetime.now(timezone.utc))
            published = box.invoke('command.release.publish', inputs={'intent': intent})
            assert published.outcome == 'succeeded', published.diagnostics
            use = box.products.currentness(ProductUseRequest(sealed.accepted_use('edition'),
                requirements.scope.coverage_scope, box.evidence.knowledge_cut(), datetime.now(timezone.utc),
                policy='pinned', max_bytes=requirements.limits.max_proof_bytes))
            assert use.qualification_status == 'pass' and use.complete and use.usable
            assert use.currentness.bytes_used <= requirements.limits.max_proof_bytes
            record_property('use_currentness_bytes', use.currentness.bytes_used)
            record_property('use_currentness_scanned', use.currentness.scanned)


def test_sme_partial_observation_does_not_satisfy_the_authored_complete_content_rule(tmp_path):
    from product_domain_fixtures import extract
    from tests.domains_target.fns.fixtures import encoded, fixture
    with StrategyBox(providers={'filestore': LocalFileStore(tmp_path), 'http': FixtureHTTP()}) as box:
        result = extract(box, 'fns.sme', encoded(fixture(count=2)), '2026-11-10',
            action='operation.series.extract_structured', parameters={'format': 'json'},
            media_type='application/json')
        assert result.output('dataset').assessment.status == 'partial'
        requirements, profile = requirements_for(box, 'fns.sme.regional', 'csv')
        members = form_members(box, 'fns.sme.regional', requirements, profile, {'content': result})
        _, assessed = qualify(box, requirements, members)
        assert assessed.output('assessment').outcome == 'fail'
        assert not box.products.editions().records


def test_form_workbook_reads_only_its_runtime_style_registry():
    from openpyxl import load_workbook
    from stratbox.core.rendering.excel import BlockStyle, ExcelStylesRegistry, StyleSpec

    requested, rendering = [], set()

    def style_registry(color):
        def registry():
            requested.append(color)
            if color not in rendering:
                raise AssertionError('The style registry belongs to workbook rendering')
            return ExcelStylesRegistry({'fixture': StyleSpec(
                header_block=BlockStyle(fill=color))}, 'fixture')
        return registry

    form, statistics = 'cbr.forms.workbook', 'cbr.statistics.table'
    blue, gold = 'FF1234AB', 'FFAB8912'
    with (
        StrategyBox(provider_discovery=False, providers={
            'http': FixtureHTTP(), 'excel_styles': style_registry(blue)}) as first,
        StrategyBox(provider_discovery=False, providers={
            'http': FixtureHTTP(), 'excel_styles': style_registry(gold)}) as second,
    ):
        for box, color in ((first, blue), (second, gold)):
            with domain_content(box, statistics)['content'] as data:
                with box.invoke('command.view.prepare', target=statistics,
                        inputs={'dataset': box.evidence.bind(data.accepted_use('dataset'))}) as prepared:
                    with box.invoke('command.product.render', target=statistics,
                            inputs={'view': box.evidence.bind(prepared.accepted_use('view'))},
                            parameters={'format': 'csv'}) as rendered:
                        assert rendered.outcome == 'succeeded', rendered.diagnostics
                        assert rendered.output('product').media_type == 'text/csv'

            with domain_content(box, form)['content'] as data:
                with box.invoke('command.view.prepare', target=form,
                        inputs={'dataset': box.evidence.bind(data.accepted_use('dataset'))}) as prepared:
                    assert prepared.outcome == 'succeeded', prepared.diagnostics
                    assert color not in requested
                    rendering.add(color)
                    with box.invoke('command.product.render', target=form,
                            inputs={'view': box.evidence.bind(prepared.accepted_use('view'))},
                            parameters={'format': 'xlsx'}) as rendered:
                        assert rendered.outcome == 'succeeded', rendered.diagnostics
                        workbook = load_workbook(BytesIO(rendered.output('product').data))
                        try:
                            assert workbook.active['A1'].fill.fgColor.rgb == color
                        finally:
                            workbook.close()
            assert requested.count(color) == 1
    assert requested == [blue, gold]


def test_reviewed_part_i_remains_explicitly_partial_and_strict_policy_refuses_it(tmp_path):
    with StrategyBox(providers={'filestore': LocalFileStore(tmp_path), 'http': FixtureHTTP()}) as box:
        product_id = 'fns.1yur.regional'
        contents = domain_content(box, product_id)
        dataset = contents['content'].output('dataset')
        assert dataset.assessment.status == 'partial'
        assert dataset.semantics['scope'] == 'reviewed_part_i'
        requirements, profile = requirements_for(box, product_id, 'csv')
        members = form_members(box, product_id, requirements, profile, contents)
        strict = replace(requirements, policy=replace(requirements.policy, allow_known_partial=False))
        _, assessed = qualify(box, strict, members)
        assert assessed.output('assessment').outcome == 'fail'


def test_one_kep2_content_proof_supports_two_profiles_and_a_required_profile_cannot_be_substituted(tmp_path):
    with StrategyBox(providers={'filestore': LocalFileStore(tmp_path), 'http': FixtureHTTP()}) as box:
        product_id = 'rosstat.kep2.monthly'
        contents = domain_content(box, product_id)
        csv_requirements, csv_profile = requirements_for(box, product_id, 'csv')
        xlsx_requirements, xlsx_profile = requirements_for(box, product_id, 'xlsx')
        csv_members = form_members(box, product_id, csv_requirements, csv_profile, contents)
        xlsx_members = form_members(box, product_id, xlsx_requirements, xlsx_profile, contents)
        assert csv_members[0].content == xlsx_members[0].content
        assert csv_members[0].artifact.byte_identity != xlsx_members[0].artifact.byte_identity
        assert csv_members[0].artifact.profile_identity != xlsx_members[0].artifact.profile_identity
        _, qualified = qualify(box, xlsx_requirements, xlsx_members)
        assert qualified.output('assessment').outcome == 'pass'
        _, refused = qualify(box, xlsx_requirements, csv_members)
        assert refused.output('assessment').outcome == 'fail'


def test_nwf_overview_requires_both_published_balances_and_exact_derived_liquid_assets(tmp_path):
    with StrategyBox(providers={'filestore': LocalFileStore(tmp_path), 'http': FixtureHTTP()}) as box:
        product_id = 'minfin.nwf.overview'
        contents = domain_content(box, product_id)
        requirements, profile = requirements_for(box, product_id, 'csv')
        members = form_members(box, product_id, requirements, profile, contents)
        assert len(requirements.expectation.required) == len(members) == 2
        for missing in members:
            _, assessed = qualify(box, requirements, tuple(member for member in members if member != missing))
            assert assessed.output('assessment').outcome == 'fail'


@pytest.mark.parametrize('omit_sheet', (False, True), ids=('all-required-sheets', 'missing-required-sheet'))
def test_real_escrow_rendering_is_checked_against_independent_required_sheets(tmp_path, omit_sheet):
    from xml.etree import ElementTree
    from zipfile import ZipFile
    from product_lifecycle_helpers import table_requirements
    with StrategyBox(providers={'filestore': LocalFileStore(tmp_path), 'http': FixtureHTTP()}) as box:
        product_id = 'cbr.escrow.history'
        content = domain_content(box, product_id)['content'].accepted_use('dataset')
        authored = box.products.definition(product_id).product_contract.profiles[0]
        # The finite ad hoc check isolates representation-sheet membership. The
        # unchanged built-in escrow product also requires all scientific metrics.
        original, _ = table_requirements(box, product_id='adhoc:integration.escrow-sheets')
        profile = replace(authored, profile_id='fixture.escrow-sheets', required_metrics=())
        declaration = replace(original.adhoc_contract, profiles=(profile,),
            member_rules=(replace(original.member_rules[0],
                key=replace(original.member_rules[0].key, scope=original.definition.product_id),
                representation_profile_id=profile.profile_id),),
            policy=replace(original.policy, required_profiles=(profile.profile_id,)))
        required = declaration.requirements(original.scope, box.snapshot.identity)
        metrics = authored.required_metrics[:-1] if omit_sheet else authored.required_metrics
        with box.invoke('operation.product.member', target=product_id, inputs={
                'dataset': box.evidence.bind(content), 'key': required.member_rules[0].key,
                'profile': profile, 'destination': 'required-sheets'},
                parameters={'format': 'xlsx', 'metrics': metrics}) as formed:
            assert formed.outcome == 'succeeded', formed.diagnostics
            binding = formed.output('member')
        assert binding.content == content
        encoded = box.evidence.value(binding.representation)
        with ZipFile(BytesIO(encoded.data)) as archive:
            document = ElementTree.fromstring(archive.read('xl/workbook.xml'))
        sheet_names = {node.attrib['name'] for node in document.iter() if node.tag.endswith('}sheet')}
        assert sheet_names == set(authored.required_sheets[:-1] if omit_sheet else authored.required_sheets)
        assembled, assessed = qualify(box, required, (binding,))
        assessment = assessed.output('assessment')
        assert assembled.output('candidate').coverage.status == 'complete'
        assert assessment.outcome == ('fail' if omit_sheet else 'pass'), assessment.findings
        with box.invoke('command.product.seal', inputs={
                'candidate': box.evidence.bind(assembled.accepted_use('candidate')),
                'assessment': box.evidence.bind(assessed.accepted_use('assessment'))}) as sealed:
            if omit_sheet:
                assert any(finding.code == 'product.artifact_binding_invalid' for finding in assessment.findings)
                assert sealed.outcome == 'failed' and 'edition' not in sealed.outputs
                assert not box.products.editions().records
            else:
                assert sealed.outcome == 'succeeded', sealed.diagnostics
                assert box.products.value(sealed.accepted_use('edition')).manifest.members == (binding,)
        assert box.products.current(required.slot).generation == 0


def test_two_formats_of_one_balance_cannot_replace_the_required_derived_scientific_role(tmp_path):
    with StrategyBox(providers={'filestore': LocalFileStore(tmp_path), 'http': FixtureHTTP()}) as box:
        target = 'minfin.nwf.overview'
        contents = domain_content(box, target)
        authored, csv = requirements_for(box, target, 'csv')
        json = replace(csv, profile_id='fixture.nwf.liquid.json', format='json',
            media_type='application/json',
            intended_use='interchange')
        product_id = 'adhoc:integration.nwf-scientific-roles'
        contract = replace(box.products.definition(target).product_contract,
            product_id=product_id, profiles=(csv, json),
            member_rules=tuple(replace(rule, key=replace(rule.key, scope=product_id),
                representation_profile_id=(csv if rule.role == 'source_balances' else json).profile_id)
                for rule in authored.member_rules),
            policy=replace(authored.policy, required_profiles=(csv.profile_id, json.profile_id)))
        scope = replace(authored.scope, product_id=product_id,
            coverage_scope=ScopeRef('product', product_id))
        required = contract.requirements(scope, box.snapshot.identity)
        source = contents['source_balances']
        liquid = contents['liquid_assets']
        assert type(source.output('dataset')).__semantic_type_id__ == 'data.source_dataset'
        assert type(liquid.output('dataset')).__semantic_type_id__ == 'data.derived_dataset'
        assert source.accepted_use('dataset') != liquid.accepted_use('dataset')
        balance_csv, = form_members(box, target, required, csv, {'source_balances': source})
        balance_json, = form_members(box, target, required, json, {'liquid_assets': source})
        assert balance_csv.content == balance_json.content
        assert balance_csv.key != balance_json.key
        assert balance_csv.artifact.byte_identity != balance_json.artifact.byte_identity
        assert balance_csv.artifact.profile_identity == csv.identity
        assert balance_json.artifact.profile_identity == json.identity
        assembled, assessed = qualify(box, required, (balance_csv, balance_json))
        candidate, assessment = assembled.output('candidate'), assessed.output('assessment')
        assert candidate.coverage.status == 'complete' and candidate.coverage.counts.satisfied == 2
        assert assessment.outcome == 'fail'
        assert [(finding.dimension, finding.code) for finding in assessment.findings
            if finding.dimension == 'member'] == [('member', 'product.member_unqualified')]
        assert not any(finding.code == 'product.artifact_binding_invalid' for finding in assessment.findings)
        with box.invoke('command.product.seal', inputs={
                'candidate': box.evidence.bind(assembled.accepted_use('candidate')),
                'assessment': box.evidence.bind(assessed.accepted_use('assessment'))}) as refused:
            assert refused.outcome == 'failed' and 'edition' not in refused.outputs
        assert not box.products.editions().records
        actual_liquid_json, = form_members(box, target, required, json, {'liquid_assets': liquid})
        assert actual_liquid_json.key == balance_json.key
        assert actual_liquid_json.artifact.profile_identity == balance_json.artifact.profile_identity
        assert actual_liquid_json.content == liquid.accepted_use('dataset')
        assembled, assessed = qualify(box, required, (balance_csv, actual_liquid_json))
        assert assembled.output('candidate').coverage.counts.satisfied == 2
        assert assessed.output('assessment').outcome == 'pass', assessed.output('assessment').findings
        with box.invoke('command.product.seal', inputs={
                'candidate': box.evidence.bind(assembled.accepted_use('candidate')),
                'assessment': box.evidence.bind(assessed.accepted_use('assessment'))}) as sealed:
            assert sealed.outcome == 'succeeded', sealed.diagnostics
            assert {member.content for member in sealed.output('edition').manifest.members} == {
                source.accepted_use('dataset'), liquid.accepted_use('dataset')}
        assert box.products.current(required.slot).generation == 0
