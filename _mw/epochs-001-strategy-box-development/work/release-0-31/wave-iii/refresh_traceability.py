"""Refresh finite Wave III requirement mappings and captured evidence metadata.

This work artifact never converts a static test reference into an executed pass.
It does not run tests or change implementation files. Final qualification needs
an explicit frozen capture supplied by the release owner.
"""
from __future__ import annotations

import argparse
import ast
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET


BASELINE = 'fc1f26b3c170f75a1effdfd4bf9c3d948822b65a'
BASELINE_TREE = '2350733340de1da630cb18046819e1b0f69afddb'
BASELINE_SOURCE_TREE = '703cffc6abeb2c4d85be236875505dab9541cce4'
BASELINE_BUILD = 'stratbox:0.30.0:0bad7bf184189d348c49654cd678f28b70deea3d91b603b2f2cf160235c75cd5'
OWNER = Path(__file__).resolve().parent
REPOSITORY = OWNER.parents[4]


STAGES = {
    'E00': ('Baseline and implementation decision', [
        'Pin baseline commit, build, tree and execution environment.',
        'Capture complete action, binding, domain, portable-type and error inventories.',
        'Map every journal emitter, consumer and growing event field.',
        'Classify old rich state, source, assessment, authority and accepted-index fields.',
        'Review required atomic groups, independent prior outputs, reports and cancellation.',
        'Map schema epochs, profiles, checkpoints and incompatible recovery formats.',
        'Preserve baseline regression and original-limit stress evidence.',
        'Qualify one local SQLite and immutable-object durability protocol.',
        'Bind every implementation stage and acceptance check to code and execution evidence.',
    ], ['scripts/qualification_inventory.py', 'scripts/probe_wave_ii_limits.py', 'scripts/benchmark_wave_ii.py']),
    'E01': ('Canonical semantic contracts', [
        'Separate physical objects, accepted occurrences, commitments, evidence and explicit links.',
        'Keep deterministic versioned identities and exact source, origin and attempt scopes.',
        'Declare atomic groups, portable availability and accepted/reported dispositions.',
        'Use typed exact authority queries and direct dependency bindings.',
        'Declare compact event, producer epoch, page and horizon contracts.',
        'Register explicit portable types, safe errors and pre-encoding validation.',
        'Exercise a complete RAM-to-retained-output route through the ordinary SDK.',
    ], ['src/stratbox/shared/data/state_evidence.py', 'src/stratbox/shared/data/processing/state.py',
        'src/stratbox/shared/data/codecs', 'src/stratbox/core/execution/acceptance']),
    'E02': ('Immutable evidence and atomic ledger', [
        'Provide bounded memory and persistent evidence-owner contracts.',
        'Stage, seal, verify and publish immutable objects with deduplication.',
        'Chunk and resolve large typed proofs under finite traversal budgets.',
        'Use one fenced SQLite writer and atomic canonical rows, facts and roots.',
        'Reserve commitment capacity and protect stage leases and roots.',
        'Read exact accepted occurrences, authority and representation availability.',
        'Compose the owner set through memory StrategyBox and OperatingProfile.',
    ], ['src/stratbox/core/storage/evidence', 'src/stratbox/core/observability/journal/sqlite.py',
        'src/stratbox/core/runtime/profiles/local.py']),
    'E03': ('Atomic acceptance and compact events', [
        'Build immutable accepted records and shared proof references.',
        'Commit required output groups and forwarding scopes through one receipt.',
        'Establish cancellation, ambiguity and failure-drain boundaries outside the coordinator lock.',
        'Replace the former journal format with exact SQLite-ledger pages.',
        'Externalize every growing aggregate, obligation and event detail.',
        'Migrate notifications, observers, diagnostics and certified cursors.',
        'Measure transaction costs and retain full durability before acknowledgement.',
        'Migrate every caller and remove retired production acceptance emitters.',
    ], ['src/stratbox/core/execution/acceptance', 'src/stratbox/core/observability/facts.py',
        'src/stratbox/core/observability/journal', 'src/stratbox/core/notifications']),
    'E04': ('Normalized Source State', [
        'Store one accepted result and distinct compact source links.',
        'Resolve committed manifests through the recorded producer epoch.',
        'Apply rows, quotas, current pointers and checkpoints atomically.',
        'Bound exact current/history/result/link reads and preserve their horizon.',
        'Archive or retire normalized groups and rebuild from verified seeds.',
        'Migrate processing assessment, actions and SDK consumers.',
        'Measure 15,000 observations and 50/4,000 source uses under fixed row/fact budgets.',
    ], ['src/stratbox/core/storage/source_state', 'src/stratbox/core/observability/projections/source_state.py',
        'src/stratbox/core/processing/assessment.py', 'scripts/probe_source_state.py']),
    'E05': ('Lineage, exact authority and public reads', [
        'Preserve every processing basis, source use, certificate, component and selection field.',
        'Index canonical direct and reverse dependencies without multiplying transitive closure.',
        'Require exact typed authority for acquisition, source-use and certificate checks.',
        'Bind retained representations to exact accepted occurrences and provider scopes.',
        'Expose bounded result, evidence, state and dependency machine views.',
        'Preserve historical revisions, neutral vintages and scientific proof graphs.',
    ], ['src/stratbox/core/execution/acceptance/index.py', 'src/stratbox/core/materials',
        'src/stratbox/sdk/state.py', 'src/stratbox/sdk/machine_evidence.py']),
    'E06': ('Retention, admission and recovery', [
        'Protect all live run, journal, observation, dependency, effect, notification and export roots.',
        'Bound collection and retirement with exact preconditions and interruption recovery.',
        'Coordinate archives, consumers, verified seeds and history floors before pruning.',
        'Reserve service, commitment and future-projection capacity; account for backlog and settlement.',
        'Compose one coherent profile writer with readiness, usage and maintenance reports.',
        'Verify full and externally dependent recovery packages independently.',
        'Keep external effects and notifications monotonic through crashes, suffixes and transfer.',
        'Reject incompatible old profiles and packages before mutation.',
    ], ['src/stratbox/core/storage/evidence/reservations.py',
        'src/stratbox/core/observability/journal/reservations.py', 'src/stratbox/core/runtime/maintenance.py',
        'src/stratbox/core/runtime/profiles', 'src/stratbox/core/recovery']),
    'E07': ('Complete repository cutover', [
        'Review all baseline action, method, port, binding and domain dispositions.',
        'Compile every composite and prepared route with selected target/error contracts.',
        'Execute representative CBR, Rosstat, FNS, Minfin, Frank RG and SORS routes.',
        'Migrate SDK, examples, scripts, provider guides and packaging.',
        'Remove retired production classes, payloads, readers and aliases.',
        'Preserve useful regression semantics and review every replacement test.',
        'Publish self-contained current documentation with accurate scope limits.',
    ], ['src/stratbox/actions', 'src/stratbox/domains', 'examples', 'scripts', 'docs/current-how']),
    'E08': ('Frozen qualification and release decision', [
        'Capture complete architecture, ownership and semantic contract comparison.',
        'Run the full regression suite and explicit crash/fault/negative vectors.',
        'Repeat identical offline fixtures with original budgets and raw resource measurements.',
        'Complete actual 15,000/100,000/1,000,000-observation, 4,000-use and 10,000-member workloads.',
        'Verify recovery, archive/prune/seed and monotonic external obligations.',
        'Build and install wheel and sdist in clean environments and execute public entry points.',
        'Tie every requirement and invariant to actual evidence from the frozen tree.',
        'Recheck the final version, documentation and executable tree after all required fixes.',
    ], ['scripts/qualification_wave_iii.py', 'scripts/qualification_wave_iii_structures.py',
        'scripts/benchmark_state_evidence.py', 'scripts/local_release_check.py']),
}


# ID | stages | invariants | expected property | exact test function names
CHECKS = '''
Q01|E01,E02|I01,I02,I03|Portable objects keep schema, canonical bytes and scientific equality across repeated and separate-process reconstruction.|test_every_standard_portable_type_preserves_constructor_semantics_and_exact_identity,test_prepared_product_renders_in_fresh_process_without_source_parser
Q02|E01,E02|I02,I03|Equal physical content is shared while accepted occurrences and source uses remain distinct.|test_equal_large_proof_sets_share_storage_across_distinct_occurrences,test_forwarded_equal_content_keeps_each_producers_accepted_use_identity,test_multiport_acceptance_encodes_one_shared_payload_with_distinct_accepted_uses,test_runtime_multiport_shared_proofs_encode_and_hash_once_per_physical_body
Q03|E01,E05|I03|Equal values with different qualifications never share ambiguous detached authority.|test_equal_content_does_not_transfer_authority_between_accepted_occurrences,test_semantic_reuse_distinguishes_qualified_and_unqualified_equal_payloads,test_same_proof_bytes_never_transfer_authority_and_exact_retry_stays_idempotent
Q04|E02,E03|I11|An object or commitment identity collision refuses changed content and preserves the original.|test_every_output_is_committed_or_absent_and_idempotence_checks_exact_content,test_fact_resolvers_reject_forged_envelopes_and_corrupted_objects,test_lookup_signature_collision_cannot_rebind_different_immutable_leaves,test_cached_proof_publication_never_repairs_unexpected_external_damage
Q05|E02|I04,I13|Incomplete staging or abort creates no durable acceptance and retains accurate cleanup obligations.|test_process_exit_preserves_atomic_acceptance_and_reclaimable_staging,test_killed_private_staging_owner_is_reclaimable_but_live_owner_is_pinned,test_aborted_group_leaves_no_claim_and_collected_proofs_republish_without_reencoding
Q06|E02|I04,I12|A process exit after publication but before ledger commitment leaves no acceptance and only reclaimable orphans.|test_process_exit_preserves_atomic_acceptance_and_reclaimable_staging
Q07|E02,E06|I21|Oversized objects, decoded values and chunks fail under a finite budget with reservation cleanup.|test_small_values_use_raw_canonical_bytes_and_the_exact_logical_limit,test_decoded_limit_is_checked_before_large_payload_chunks_are_read,test_structural_and_storage_failures_are_not_silently_session_only,test_owner_memo_budgets_fall_back_without_losing_proof_content,test_verification_metadata_and_entry_budgets_remain_finite
Q08|E02,E06|I05|Missing or corrupt manifest children refuse reads, replay and recovery without qualified reliance.|test_missing_child_and_aggregate_read_budget_fail_closed,test_repacked_package_with_missing_canonical_proof_fails_before_destination_creation,test_partial_collection_does_not_hide_damage_in_a_surviving_sibling,test_unexpected_payload_damage_is_not_hidden_by_repreparation,test_query_reverifies_witness_bytes_after_an_earlier_success,test_group_read_cache_rechecks_stamps_between_yields
Q09|E01,E02|I09,I21|Unknown schemas, types, counts, digests, cycles and excessive depth refuse before unsafe mutation or traversal.|test_identity_and_portable_traversal_stop_cycles_and_excessive_depth,test_malformed_proof_bindings_are_rejected,test_compressed_streams_require_exact_size_digest_and_terminal_boundary,test_query_refuses_nonmapping_canonical_envelopes_with_typed_failure,test_indexed_proof_path_checks_branch_geometry_and_logical_budget
Q10|E01,E05|I18|Public evidence views never expose forbidden credentials, paths, cause locals or arbitrary runtime bodies.|test_transport_credentials_cannot_be_nested_inside_persisted_value_payloads,test_safe_cause_chain_does_not_publish_exception_messages_or_locals,test_source_view_keeps_horizon_counts_and_bounded_display_without_raw_reference_paths
Q11|E01,E07|I25|Nulls, IEEE values, exact decimals, dates, indexes and SORS proof tiers preserve their scientific contract.|test_exact_streaming_and_canonical_trees_keep_float_bits_and_scientific_types,test_snapshot_preserves_open_bounds_exact_scalars_and_nullable_dtypes,test_snapshot_arrays_preserve_endianness_shape_extended_precision_and_ieee_bits
Q12|E01,E02|I06,I22|Native session outputs remain explicitly nonportable and release runtime ownership without invented body retention.|test_unsupported_dataframe_cells_and_unregistered_runtime_types_are_session_only,test_result_machine_view_preserves_closed_metadata_without_opening_runtime_bodies,test_reused_child_survives_previous_owner_release_during_seal,test_session_only_reported_member_keeps_canonical_sibling_and_capacity_cut_exact,test_missing_canonical_identity_never_becomes_a_session_only_projection_escape,test_session_only_result_is_memoized_without_a_storage_root
Q13|E02,E03|I04,I13|Every required output, fact and root of a successful multiport group commits together.|test_durable_multiport_group_has_no_prefix_and_cancel_cannot_revoke_reserved_commit,test_every_output_is_committed_or_absent_and_idempotence_checks_exact_content
Q14|E03|I15|Failure of a required later member or manifest creates no accepted prefix or runtime authority.|test_atomic_acceptance_refusal_leaves_no_member_prefix_or_runtime_authority
Q15|E03|I15|A prior independent commitment survives failure of a later group with its original scope.|test_a_prior_independent_commit_survives_failure_of_a_later_group,test_failed_members_report_keeps_its_earlier_accepted_stage_readable
Q16|E03|I04,I15|Partial, required and optional ports preserve the exact accepted set, obligations and failure references.|test_partial_completion_retains_only_ports_that_admit_partial,test_coherent_outputs_wait_together_and_reject_together,test_partial_completion_keeps_its_findings_with_the_declared_output
Q17|E03,E04|I06|Failed or cancelled diagnostic outputs remain visible without acquiring data or source authority.|test_failed_validator_report_never_grants_certificate_or_stage_authority,test_reported_and_diagnostic_ports_cannot_create_reusable_scientific_state
Q18|E03|I04,I22|Cancellation before the reserved boundary commits no private member and releases temporary ownership.|test_cancellation_before_reservation_exposes_no_private_member,test_cancelled_map_retains_completed_stage_members_and_releases_every_owner
Q19|E03|I04,I15|Cancellation after reservation preserves committed truth and prevents subsequent dependent work.|test_cancellation_after_reservation_keeps_the_complete_commit_and_stops_dependants
Q20|E02,E03|I04,I14|A failure before transaction COMMIT rolls back canonical members, authority, roots and fact together.|test_every_output_is_committed_or_absent_and_idempotence_checks_exact_content,test_suffix_failure_inside_install_rolls_back_authority_and_horizon
Q21|E02,E03|I11,I14|Ambiguous commitment or lost acknowledgement resolves by exact idempotent commitment identity.|test_lost_commit_response_is_resolved_without_reexecution_or_duplicate_fact
Q22|E02,E06|I13|Immediate process death after durable commitment reopens the exact accepted group without re-execution.|test_process_exit_preserves_atomic_acceptance_and_reclaimable_staging
Q23|E03|I18,I25|Fifteen independent HTTP failures preserve fifteen causal diagnostic occurrences and locations.|test_fifteen_independent_failures_keep_fifteen_occurrences_and_locations
Q24|E03,E06|I14|A journal failure after a confirmed external save preserves effect certainty, primary cause and reconciliation.|test_journal_failure_does_not_replace_a_confirmed_external_effect_with_unknown,test_lost_save_acknowledgement_reconciles_after_restart_without_resend
Q25|E03|I17|Hung, failed or full optional observers preserve coordinator progress and committed success.|test_blocked_optional_callback_does_not_block_work_close_or_spawn_replacements,test_optional_queue_admission_failure_cannot_revoke_a_committed_group
Q26|E02,E03,E06|I04,I11|Parallel commitment candidates preserve sequential durable acknowledgements and isolate candidate failure.|test_parallel_candidates_never_acknowledge_a_failed_prefix,test_every_output_is_committed_or_absent_and_idempotence_checks_exact_content
Q27|E03,E08|I07,I21|Actual 10,000-member Map, Repeat and Dispatch workloads retain compact events and exact bounded membership.|test_map_captures_each_staged_result_once_and_keeps_earlier_members_readable,test_repeat_captures_next_staged_state_before_its_child_owner_is_released,test_repeat_preserves_each_scalar_predecessor_as_a_direct_dependency,test_map_preserves_distinct_equal_declared_occurrences_and_excludes_decoy,test_map_container_ordinal_records_exact_parent_and_equal_sibling_paths,test_nested_map_selects_exact_forwarded_equal_container_before_member_projection,test_map_of_collected_equal_outputs_keeps_exact_membership,test_acquisition_dispatch_forwards_the_exact_accepted_request_expression,test_material_dispatch_binds_forwarded_data_without_promoting_selector_authority
Q28|E03,E04|I10|Filtered journal reads certify their scan range and cannot grant unsafe global acknowledgement.|test_filtered_pages_certify_scanned_positions_even_without_selected_events,test_filtered_pages_and_partial_pages_never_claim_global_coverage,test_consumer_rejects_gaps_other_streams_and_changed_fact_content
Q29|E04,E08|I08|A 15,000-observation result with 50 source uses has one result and 50 links with shared proof.|test_many_sources_have_one_bounded_result_and_distinct_links,test_candidate_charge_covers_actual_unique_rows_without_repeating_proof
Q30|E04,E08|I07,I08|A 4,000-use result retains one compact event, one bounded result and 4,000 exact links.|test_candidate_charge_covers_actual_unique_rows_without_repeating_proof,test_large_proof_remains_one_record_and_small_event
Q31|E04|I03,I08|Repeated coordinates keep distinct roles, qualifications, provenance and repeated-use positions.|test_family_only_and_duplicate_coordinate_uses_keep_distinct_provenance
Q32|E04,E06|I10,I11|Exact replay and a projection-commit/ack crash preserve counts and recover the cursor handshake.|test_lost_acknowledgement_replays_idempotently,test_projection_charge_release_waits_for_durable_ack_and_recovers_lost_ack
Q33|E04|I09,I10|Gaps, wrong streams, missing prefixes and filtered pages refuse before cursor advancement.|test_filtered_pages_and_partial_pages_never_claim_global_coverage,test_sqlite_survives_restart_and_readonly_backup_after_journal_pruning
Q34|E04|I09|Invalid recorded producer epochs or malformed proof bindings refuse the complete projection transaction.|test_invalid_recorded_authority_keeps_durable_cursor_and_ack_unchanged,test_loose_legacy_accepted_event_is_refused_before_projection
Q35|E04,E06|I10,I21|A quota refusal within a 4,000-link group leaves no partial rows or cursor and names the exact dimension.|test_projection_capacity_failure_keeps_every_row_cursor_and_ack_unchanged,test_source_state_count_and_byte_limits_are_distinct
Q36|E04|I19,I25|Current folding preserves material revisions, bases, selections, destinations and output roles.|test_current_folding_keeps_distinct_basis_material_selection_and_roles,test_ambiguous_same_cut_current_targets_refuse_the_whole_group
Q37|E04|I19|Late observations and equal timestamps use exact committed order without erasing historical revisions.|test_current_order_uses_observed_time_and_comparison_scope,test_observation_cannot_claim_a_different_committed_ordering_sequence
Q38|E04,E05|I16|Pagination across projection or retirement mutations uses a fixed cut or an explicit expired cursor.|test_cursor_binds_query_and_expires_on_projection_mutation,test_direct_and_reverse_edges_remain_indexed_and_cursor_bound,test_old_dependency_cursor_charges_newer_excluded_rows_to_its_scan_budget,test_dependency_byte_limit_keeps_the_unreturned_edge_for_continuation
Q39|E04|I03,I16|Wildcard and exact-empty issue/asset selection remain distinct without accidental expansion.|test_wildcard_and_exact_empty_issue_asset_queries_never_expand_each_other,test_fixed_source_check_obeys_empty_selection_without_network_work
Q40|E04|I06,I10|A projection behind the requested cut reports insufficient evidence and cannot justify a false skip.|test_unknown_effect_and_lagging_projection_precede_more_processing,test_required_cut_can_be_complete_while_tail_is_later
Q41|E04,E05|I03|A retained representation of equal content cannot qualify a different accepted occurrence.|test_equal_content_cannot_authorize_a_different_logical_result,test_exact_representation_relation_cannot_be_redirected_to_equal_content
Q42|E01,E05|I03,I09|Certificates bind exact components, streams, producers and subjects rather than a hash alone.|test_component_view_never_grants_its_parent_typed_authority,test_equal_children_from_different_parents_are_ambiguous_even_with_durable_positive,test_projection_provider_cannot_promote_an_external_inherited_certificate,test_repeat_equal_payloads_select_only_the_immediate_accepted_predecessor,test_equal_plain_graph_members_keep_distinct_paths_without_parent_typed_authority,test_graph_member_path_cannot_project_through_an_opaque_typed_leaf,test_sequence_projection_accepts_only_an_existing_canonical_ordinal,test_exact_witness_rejects_corrupted_index_bindings,test_cold_positive_queries_do_not_hydrate_rich_proofs_or_recompute_all_authority
Q43|E05,E07|I03,I25|HTTP 304 reuse requires exact accepted acquisition evidence and matching retained scope; mismatch stays explicit.|test_streamed_receive_conditional_304_and_new_validators_survive_restart,test_retained_bytes_do_not_authorize_caller_constructed_http_validators,test_access_scope_or_vary_change_prevents_conditional_reuse
Q44|E04|I01,I10|Memory and SQLite replay produce equivalent normalized results, links and folds at the same cut.|test_memory_and_sqlite_match_exact_normalized_pages_at_one_canonical_cut,test_observation_revisions_and_shared_evidence_are_compact
Q45|E04,E06|I05,I10|Verified seed plus suffix restores exact state; a pruned missing seed cannot become complete empty history.|test_sqlite_survives_restart_and_readonly_backup_after_journal_pruning,test_canonical_retirement_suffix_removes_current_and_archived_results_after_seed
Q46|E02,E06|I12|Retiring one of two occurrences sharing proof preserves the other's required proof closure.|test_read_lease_protects_objects_through_explicit_retirement,test_historical_group_preserves_external_dependencies_until_its_roots_retire
Q47|E02,E06|I12,I22|Open results and readers protect exact accepted evidence during maintenance until release.|test_open_result_retains_exact_canonical_authority_until_release,test_read_lease_protects_objects_through_explicit_retirement,test_reused_child_survives_previous_owner_release_during_seal
Q48|E02,E06|I12,I13|Pending sealed candidates remain protected from collection by their preparation lease.|test_preparation_lease_deduplicates_equal_payload_roots,test_killed_private_staging_owner_is_reclaimable_but_live_owner_is_pinned,test_independent_prepared_leases_protect_until_the_last_consumer_releases,test_singleflight_staging_keeps_exact_entry_alive_outside_the_values_lock
Q49|E02,E06|I12|Objects orphaned by process death can be reclaimed without deleting committed roots.|test_process_exit_preserves_atomic_acceptance_and_reclaimable_staging
Q50|E02,E06|I12,I21|An incomplete bounded mark or unavailable root owner blocks unsafe sweep.|test_gc_obeys_mark_scan_budget_and_rejects_changed_orphan_bytes,test_missing_child_and_aggregate_read_budget_fail_closed
Q51|E02,E06|I11,I12|Interruption before or after physical retirement deletion reopens idempotently with exact accounting.|test_process_exit_during_sweep_recovers_exact_usage_and_preserves_live_roots,test_gc_obeys_mark_scan_budget_and_rejects_changed_orphan_bytes
Q52|E04,E06|I05,I12|Missing or corrupt archived history is visible and never reported as successfully retained coverage.|test_cold_coverage_gap_is_not_reported_as_an_empty_page,test_archive_capacity_failure_rolls_back_entire_maintenance_batch
Q53|E03,E06|I10,I12|Journal pruning waits for source and notification consumers or an explicit qualified checkpoint handoff.|test_memory_backpressure_requires_every_registered_consumer_and_keeps_sequence,test_notification_subscription_protects_unread_prefix_without_a_host_alias
Q54|E05,E06|I05,I19|Historical fact pruning retains canonical accepted proof and explicitly declares derived history loss.|test_active_result_remains_verifiable_after_its_commit_fact_is_pruned,test_declared_history_retirement_bounds_derived_rows_without_revoking_ledger
Q55|E06|I14,I21|Tight budgets stop new work while previously reserved unknown-effect settlement remains available.|test_unknown_claim_reserves_settlement_growth_before_external_action,test_profile_reconciliation_can_release_full_unknown_reservation,test_existing_effect_uses_finite_settlement_pool_when_ordinary_journal_is_full,test_settlement_capability_is_bound_and_cannot_be_changed_by_resealing,test_declared_settlement_command_cannot_create_a_claim_even_with_capacity
Q56|E02,E06|I21|Competing runs atomically reserve shared service, commitment and projection capacity without oversubscription.|test_two_runs_cannot_execute_against_the_same_last_accepted_slot,test_shared_physical_work_reserves_each_consumers_separate_commitment,test_candidate_charge_covers_actual_unique_rows_without_repeating_proof,test_projection_charge_release_waits_for_durable_ack_and_recovers_lost_ack,test_foreign_projection_ack_cannot_release_the_bound_owners_backlog,test_repeat_reserves_its_next_direct_edge_before_executing_another_pass
Q57|E06|I21|WAL, temporary space, physical disk pressure and projection backlog produce bounded typed admission outcomes.|test_same_volume_space_is_counted_once_and_wal_is_reported_separately,test_projection_backpressure_releases_after_durable_catchup,test_journal_failure_preserves_primary_size_limit_in_emergency_diagnostics
Q58|E06|I05,I20|Export, independent verification and fresh-destination restore preserve exact owner cuts and dependencies.|test_v3_readonly_verifier_keeps_exact_package_and_declares_dependency_guarantee,test_restore_preserves_exact_post_cut_tail_and_replays_projection
Q59|E06|I05,I20|Missing files, forged checkpoints and foreign scopes fail verification before writer creation.|test_repacked_package_with_missing_canonical_proof_fails_before_destination_creation,test_coherently_repacked_projection_cannot_invent_a_canonical_value_binding,test_real_accepted_id_cannot_rebind_its_exact_source_coordinate
Q60|E06|I20|Interrupted restore and competing writers retain a durable transfer fence and destination marker.|test_one_package_cannot_transfer_the_same_journal_namespace_to_two_live_owners,test_interrupted_transfer_resumes_only_the_same_destination
Q61|E06|I14,I20|A saved checkpoint plus available later effect suffix restores monotonically without replaying the effect.|test_restore_imports_post_cut_retained_effect_authority_and_usable_bytes,test_restore_keeps_post_cut_acknowledgement_without_replaying_transport
Q62|E06|I14,I20|Unavailable later evidence fences recovery instead of treating absence as permission to repeat.|test_restore_rejects_unrecoverable_original_suffix_before_writer_transfer,test_missing_post_cut_notification_queue_blocks_transfer_despite_retained_effect_receipt
Q63|E06|I14,I20|Delivered notifications with lost acknowledgement remain unknown and use lookup-only reconciliation.|test_uncertain_post_cut_delivery_retains_pending_intent_and_uses_lookup_only,test_notification_without_positive_acknowledgement_cannot_confirm_delivery
Q64|E01,E06|I24|Old profile, recovery and plan epochs reject before mutation and preserve original obligations.|test_epoch_one_profile_rejection_preserves_old_obligations_byte_for_byte,test_v2_package_cannot_be_promoted_by_the_new_restore_reader,test_unmarked_sqlite_is_rejected_before_writes_or_sidecars
Q65|E07|I25|RAM, staged and retained Excel, CSV, JSON, DBF, document and archive routes preserve science and distinguish carriers.|test_real_sdk_decode_agrees_for_ram_staged_and_confirmed_retention,test_compact_carrier_replay_preserves_the_same_qualified_material_basis
Q66|E07|I03,I19,I25|CBR escrow and corporate histories preserve observations, coverage, source attribution and revision evidence.|test_history_uses_the_same_rows_as_independent_source_commands,test_history_uses_authoritative_per_issue_certificates_and_rejects_altered_rows,test_missing_calendar_issue_stays_partial_after_validating_actual_source_parts
Q67|E07|I25|Banking forms, including 102, preserve explicit flow/period meaning and missingness without new impact rules.|test_retained_income_observations_keep_explicit_interval_through_model_calculation,test_source_flow_is_not_inferred_by_renaming_point_dates,test_selected_feed_form_retains_parent_authority_through_unpack_and_decode
Q68|E07|I03,I25|DBF-to-CSV sidecars and archives preserve bytes, encoding, deleted records, exact members and source lineage.|test_dbf_export_operation_retains_csv_and_complete_preservation_evidence,test_sdk_staged_dbf_export_is_composable_with_csv_and_archive_commands,test_selected_form_export_publishes_each_csv_with_full_evidence
Q69|E07,E08|I07,I08,I25|A Rosstat KEP2 route with at least 14,620 observations publishes fully with compact events and restart-readable evidence.|test_source_dataset_acceptance_precedes_notification_and_unknown_delivery_never_reparses
Q70|E07|I19,I25|FNS and Minfin multihistory routes preserve exact outputs, bases, normalized state and repeat processing.|test_domain_multi_issue_acceptance_projection_cold_restart_and_repeat_are_exact,test_source_dataset_roundtrip_preserves_native_fields_exact_values_and_evidence,test_fiscal_dataset_portable_roundtrip_retains_exact_values_periods_and_provenance
Q71|E07|I03,I14,I25|Frank RG archive routes preserve membership, conditional changes and explicit unknown/partial outcomes.|test_standard_refresh_lists_selects_reads_and_interprets_delivered_original,test_archive_publish_streams_selected_members_and_requires_named_delivery,test_identification_and_exact_changes_do_not_overwrite_known_provenance
Q72|E07|I25|Offline SORS proof fixtures preserve exact semantics; optional real inputs are either executed or explicitly absent.|test_independent_actions_reach_same_inherited_fixed_point_without_mutating_input,test_narrow_projection_keeps_ten_sources_and_both_auxiliary_cubes,test_missing_solver_keeps_full_nonaccepted_problem_and_blocks_product
Q73|E03,E07|I02,I03,I25|Sequential and parallel physical reuse preserve scientific output and distinct logical uses without double counting.|test_physical_material_binding_shares_neutral_context_and_keeps_logical_evidence,test_same_confirmed_carrier_keeps_source_neutral_decode_sharing,test_distinct_logical_producers_with_equal_qualification_still_share,test_shared_physical_output_reuses_encoding_and_acquires_each_logical_lease,test_shared_physical_work_reuses_proofs_across_separate_consumer_commits,test_release_and_reseal_do_not_reuse_an_old_generation_memo,test_payload_memo_is_bound_to_its_journal_owner_and_realm,test_nested_mutable_assessment_is_replanned_and_detached_between_commits,test_nonempty_shared_authority_vectors_encode_once_across_ports_and_consumers,test_group_hydration_shares_verified_decode_only_within_one_call,test_group_read_cache_never_shares_mutable_assessment_state_between_yields
Q74|E05,E07|I19|New source revisions or method versions preserve old accepted vintages and their dependency graph.|test_retained_selected_history_round_trip_reconstructs_exact_vintage,test_sdk_resolve_select_encode_retain_restore_merge_and_revisit,test_second_validation_rule_adds_witness_without_changing_candidates,test_repeat_chosen_seed_excludes_equal_decoy_and_protects_dependencies_after_reopen,test_map_of_collected_equal_outputs_keeps_exact_membership,test_nested_map_selects_exact_forwarded_equal_container_before_member_projection,test_dependency_page_uses_ordered_index_and_never_hydrates_high_fanout_proof
Q75|E07,E08|I23,I25|All 105 baseline actions and 1,012 bindings have reviewed method, port, error, provider and recipe dispositions.|test_static_catalog_covers_every_source_and_resolves_narrow_actions,test_functional_core_has_no_forbidden_implementation_boundaries
Q76|E05|I16,I18|Huge-proof SDK and machine views preserve references, counts, truncation, cursors and horizons without rich traversal.|test_acceptance_summary_page_never_expands_shared_large_proofs,test_continuation_seeks_leaf_without_reading_skipped_records,test_machine_page_byte_truncation_retains_identity_and_explicit_resumption,test_dependency_view_requires_known_page_origin_before_claiming_complete,test_definition_and_prepared_views_preserve_explicit_settlement_capability,test_notification_selection_reads_no_shared_proof_and_preserves_inherited_selectors,test_notification_member_pages_preserve_every_exact_occurrence_and_cursor,test_notification_budget_is_shared_across_groups_and_refusal_is_atomic,test_fresh_consumers_and_commit_reuse_verified_bodies_but_public_reads_verify,test_dependency_page_uses_ordered_index_and_never_hydrates_high_fanout_proof,test_old_dependency_cursor_charges_newer_excluded_rows_to_its_scan_budget,test_dependency_byte_limit_keeps_the_unreturned_edge_for_continuation,test_cold_positive_queries_do_not_hydrate_rich_proofs_or_recompute_all_authority,test_indexed_proof_path_checks_branch_geometry_and_logical_budget
Q77|E07,E08|I23,I24|Examples, wheel, sdist, imports and release checks execute exclusively against target contracts.|test_functional_core_has_no_forbidden_implementation_boundaries
Q78|E07,E08|I25|Every baseline regression test is preserved or has an explicit semantic disposition and executed replacement.|test_only_exact_node_ids_and_parameter_variants_match_and_missing_gate_blocks,test_skipped_or_missing_required_test_is_never_implicitly_passed
'''


INVARIANTS = {
    'I01': 'One canonical owner per semantic object; derived indexes never create authority.',
    'I02': 'Physical, content, logical, execution, proof and computation identities stay distinct.',
    'I03': 'Equal content never grants another occurrence\'s qualification.',
    'I04': 'Acceptance requires durable completion of the whole mandatory group and evidence.',
    'I05': 'Required evidence stays available within the declared retention guarantee; damage is explicit.',
    'I06': 'Acceptance, retained payload, usability, currentness and confirmed effects are separate.',
    'I07': 'Journal facts remain compact while observations, source links and aggregate membership grow.',
    'I08': 'Storage grows with unique objects and explicit links without rich per-coordinate duplication.',
    'I09': 'Replay uses recorded producer meaning and explicitly rejects unsupported epochs.',
    'I10': 'Projection and cursor advance transactionally; acknowledgement follows durability.',
    'I11': 'Exact repeated occurrence operations are idempotent; conflicting content never overwrites.',
    'I12': 'Deletion requires complete roots and absence of relevant leases, pins and obligations.',
    'I13': 'Every published reference is prepared, verified and protected before fact commitment.',
    'I14': 'Journal failure preserves physical effect truth; unknown never authorizes repetition.',
    'I15': 'Prior independent success survives later failure; accidental atomic-group prefixes do not qualify.',
    'I16': 'Public reads bound items, bytes and scanning and expose horizon and incompleteness.',
    'I17': 'Observers and consumers neither hold critical coordinator work nor decide domain outcomes.',
    'I18': 'Disclosure omits secrets, authorization headers, cause locals and arbitrary objects.',
    'I19': 'New revisions or method versions never rewrite historical evidence truth.',
    'I20': 'One profile writer and explicit recovery fencing prevent duplicate effect ownership.',
    'I21': 'Every resource has finite admission and independent settlement capacity.',
    'I22': 'Runtime result ownership remains explicit; close does not erase retained canonical proof.',
    'I23': 'Static actions and scientific methods remain independent of backend/executor details.',
    'I24': 'Incompatible profiles reject before mutation; legacy compatibility is outside the target.',
    'I25': 'Benchmarks preserve scientific meaning, original bytes and existing strict guarantees.',
}


PERFORMANCE = {
    'P-G1': 'Compact growing facts target at most 4 KiB and remain below the 16 KiB hard maximum.',
    'P-G2': 'Preserve comparable baseline limits, including original 1 MiB journal and 4 KiB source-row stress; report matched stricter captures separately.',
    'P-G3': 'Exactly one accepted result and N distinct source links for the specified source fixture.',
    'P-G4': 'Compact metadata growth is proportional to explicit links rather than links times full proof.',
    'P-G5': 'Measure encode/hash work; avoid a repeated full scientific proof pass per coordinate or consumer.',
    'P-G6': 'Actually complete the 10,000-member Map within declared finite plan and storage envelopes.',
    'P-G7': 'Protected dependency closure remains available through archive, pruning and restart.',
    'P-G8': 'Tight-budget negative cases reject atomically while reserved settlement remains possible.',
    'P-G9': '4,000-use and huge-proof reads bound returned items, bytes, scanning and decoding.',
    'P-G10': 'Scientific values, identities, coverage, source uses and qualifications match the admitted contract.',
}


SCRIPT_REQUIREMENTS = {
    'Q27': ['scripts/qualification_wave_iii_structures.py --family map --members 10000',
            'scripts/qualification_wave_iii_structures.py --family repeat --members 10000',
            'scripts/qualification_wave_iii_structures.py --family dispatch --members 10000'],
    'Q29': ['scripts/qualification_wave_iii.py: sources_50', 'scripts/benchmark_state_evidence.py: W03 uses=50'],
    'Q30': ['scripts/qualification_wave_iii.py: sources_4000', 'scripts/benchmark_state_evidence.py: W03 uses=4000'],
    'Q35': ['scripts/probe_source_state.py: 4000-use projection quota rollback'],
    'Q55': ['scripts/probe_persistent_profile.py: repeated maintenance and reconciliation'],
    'Q65': ['tests/core_target/test_carrier_format_matrix.py: all declared format parameter variants'],
    'Q69': ['tests/domains_target/rosstat/test_runtime.py: 14620-observation full publication and restart'],
    'Q72': ['Full-suite optional real-input skip inventory; no optional-real pass inferred from offline fixtures'],
    'Q75': ['scripts/qualification_inventory.py: full baseline/target comparison and prepared routes'],
    'Q77': ['scripts/check_readme_links.py', 'scripts/check_internal_imports.py',
            'scripts/check_release_integrity.py', 'scripts/local_release_check.py',
            'scripts/installed_examples_smoke.py: all 18 exact offline scopes against wheel and sdist installations'],
    'Q78': ['Full target regression JUnit on final executable tree', 'test-dispositions.json: every baseline function'],
}


REVIEW_NOTES = {
    'Q26': 'The parallel fixture observes SQLite through another connection before COMMIT, then checks failed-candidate rollback and durable callback order.',
    'Q27': 'Small structural regressions alone do not close this requirement; all actual 10000-member captures are required. Literal-initial Repeat must retain all 9999 direct predecessor edges, not only the correct final scalar.',
    'Q29': 'The 15000 count is scientific observation rows, not source-observation index entries.',
    'Q30': 'Full 4000-source fixture is a positive completion requirement; a typed refusal is insufficient.',
    'Q35': 'The small unit quota case is supplemented by the explicit 4000-link fault probe.',
    'Q39': 'Both memory and SQLite variants compare wildcard, exact-empty and exact-named issue/asset selections.',
    'Q44': 'All mapped tests execute both memory and persistent parameter variants; compare the same logical cut.',
    'Q51': 'The process-exit fixture interrupts immediately before and after physical unlink and reopens to verify surviving authority and exact object accounting.',
    'Q56': 'Service and pending-projection reservation integration was the final implementation gap found during trace review; execute competing-run vectors after integration.',
    'Q69': 'The fixture must assert at least14620 scientific observations and full product/restart behavior.',
    'Q76': 'Compact notification selection uses a whole-preparation byte/member budget and never hydrates shared proof bodies; exact point authority must also avoid full-vector hydration.',
    'Q77': 'The installed catalog records 17 successful actual example routes plus SORS source-admission refusal and successful strict kernel/crosswalk/product scopes. No complete real-source SORS entrance is inferred.',
    'Q75': 'Counts are a cross-check; per-item disposition and selected contract comparison remain mandatory.',
    'Q78': 'Retaining a function name does not establish semantic preservation or an executed pass; retain both full-tree and reviewed changed-test evidence.',
}


REPLACEMENTS = {
    'test_full_journal_fails_boundedly_and_does_not_leak_a_worker_reservation': ('test_insufficient_journal_minimum_rejects_before_run_publication', 'A journal too small for the known terminal-service minimum now rejects before run publication. The replacement asserts no run, fact, physical execution, scheduler allocation, working value or residual reservation.'),
    'test_real_journal_limit_reports_exact_bytes_or_a_bounded_preflight_lower_bound': ('test_real_journal_limit_reports_the_exact_compact_event_size', 'The bounded event is measured after rich metadata moves to immutable evidence.'),
    'test_failed_floor_checkpoint_never_authorizes_physical_deletion': ('test_failed_floor_transaction_never_authorizes_physical_deletion', 'The SQLite floor and fact deletion share a transaction.'),
    'test_pruned_checkpoint_precedes_delete_and_cleanup_resumes_after_unlink_failure': ('test_pruning_commits_the_floor_and_deletes_only_a_bounded_prefix', 'Indexed SQLite pruning replaces segment unlink/checkpoint sequencing; failures retain the original prefix.'),
    'test_cancellation_during_output_append_cannot_publish_later_output_or_authority': ('test_cancellation_before_reservation_exposes_no_private_member,test_cancellation_after_reservation_keeps_the_complete_commit_and_stops_dependants', 'Cancellation is interpreted at the explicit atomic-group reservation boundary.'),
    'test_durable_first_output_remains_qualified_history_after_later_logical_interruption': ('test_durable_multiport_group_has_no_prefix_and_cancel_cannot_revoke_reserved_commit,test_a_prior_independent_commit_survives_failure_of_a_later_group', 'An accidental output prefix is removed; prior independently committed groups retain their authority.'),
    'test_failure_between_output_facts_keeps_history_without_candidate_authority': ('test_atomic_acceptance_refusal_leaves_no_member_prefix_or_runtime_authority', 'Required multiport publication has one atomic durable fact.'),
    'test_unversioned_durable_evidence_changes_cannot_reuse_a_semantic_answer': ('test_mutable_projection_claims_cannot_change_canonical_authority_or_reuse_basis', 'The canonical ledger is the sole authority; mutable derived claims cannot change it.'),
    'test_acceptance_uses_the_same_available_bound_certificate_provider': ('test_projection_provider_cannot_promote_an_external_inherited_certificate', 'Certificate qualification uses an exact canonical query, not projection-provider boolean claims.'),
    'test_ambient_proof_binding_uses_only_a_ready_selected_provider': ('test_source_projection_readiness_cannot_grant_hash_only_authority', 'Source readiness never grants detached hash-only authority.'),
    'test_epoch_absence_keeps_frozen_historical_meaning_without_current_catalog': ('test_loose_legacy_accepted_event_is_refused_before_projection,test_renamed_action_and_forwarded_output_replay_from_durable_journal', 'The incompatible old epoch explicitly rejects; supported recorded producer meaning stays independent of the current catalog.'),
    'test_acquisition_authority_survives_without_a_declared_source': ('test_source_free_accepted_use_is_indexed_once_and_exactly_lookupable,test_recorded_acquisition_policy_survives_a_renamed_evidence_port', 'Canonical evidence authority remains available independently of source indexing.'),
    'test_authority_accepts_only_validator_certificates_and_trusted_source_uses': ('test_authority_remains_in_canonical_ledger_and_never_comes_from_projection', 'The exact authority ledger owns validator and trusted-source qualifications.'),
    'test_current_acquisition_evidence_is_separate_from_immutable_receipt': ('test_observation_revisions_and_shared_evidence_are_compact,test_streamed_receive_conditional_304_and_new_validators_survive_restart', 'Compact independent observation proof and exact retained 304 evidence replace embedded acquisition proof.'),
    'test_current_view_keeps_retained_equivalent_when_later_attempt_is_ephemeral': ('test_later_ephemeral_result_keeps_its_own_exact_identity,test_equal_content_cannot_authorize_a_different_logical_result', 'Content equality cannot transfer an earlier accepted occurrence\'s retained representation to a later ephemeral occurrence.'),
    'test_filtered_pages_and_partial_read_pages_cannot_claim_global_coverage': ('test_filtered_pages_and_partial_pages_never_claim_global_coverage', 'The normalized page retains certified coverage and explicit incompleteness.'),
    'test_observation_revisions_survive_failure_and_output_duplicates': ('test_observation_revisions_and_shared_evidence_are_compact', 'Independent observation identity preserves revisions while multiple output ports share compact proof.'),
    'test_only_primary_stage_ports_are_indexed_and_sidecar_roles_remain_distinct': ('test_reported_and_diagnostic_ports_cannot_create_reusable_scientific_state,test_current_folding_keeps_distinct_basis_material_selection_and_roles', 'Every accepted occurrence has its own result; role-aware folds preserve sidecars while diagnostics create no reusable state.'),
    'test_projection_capacity_failure_keeps_cursor_and_ack_unchanged': ('test_projection_capacity_failure_keeps_every_row_cursor_and_ack_unchanged', 'Normalized rows, links, counters, checkpoint and acknowledgement roll back together.'),
    'test_retained_encoded_dataset_is_a_semantic_restart_entrance': ('test_retained_encoded_dataset_is_an_exact_semantic_restart_entrance', 'The restart entrance now targets an exact accepted occurrence through an explicit representation relation.'),
    'test_sqlite_survives_restart_and_backup_after_journal_pruning': ('test_sqlite_survives_restart_and_readonly_backup_after_journal_pruning', 'Normalized SQLite backup/reopen retains the qualified seed and source cut.'),
    'test_archive_capacity_failure_rolls_back_the_entire_maintenance_batch': ('test_archive_capacity_failure_rolls_back_entire_maintenance_batch', 'Whole normalized groups remain transactionally archived or unchanged.'),
    'test_declared_history_retirement_bounds_all_polling_evidence': ('test_declared_history_retirement_bounds_derived_rows_without_revoking_ledger', 'Derived retention is separate from canonical evidence-root retirement.'),
    'test_explicit_authority_pin_survives_retirement_and_cold_history_is_retirable': ('test_explicit_accepted_pin_survives_retirement_and_cold_history_is_retirable,test_read_lease_protects_objects_through_explicit_retirement', 'Exact accepted pins and canonical proof leases replace projection-owned authority pins.'),
    'test_reported_or_diagnostic_ports_cannot_create_reusable_scientific_state': ('test_reported_and_diagnostic_ports_cannot_create_reusable_scientific_state', 'The target event interpreter keeps the original no-authority guarantee.'),
    'test_segmented_history_cursor_and_intents_survive_restart': ('test_sqlite_history_cursor_and_intents_survive_restart', 'The same restart/dedup semantics now use the indexed SQLite journal.'),
    'test_missing_segment_is_not_silently_treated_as_complete_history': ('test_missing_row_is_not_silently_treated_as_complete_history', 'Missing durable sequence rows refuse coverage in the indexed journal.'),
    'test_segmented_pages_have_exact_cursor_without_allocating_history': ('test_indexed_pages_have_exact_cursor_without_allocating_history', 'Indexed bounded pages preserve the cursor guarantee without segment scans.'),
}


# Retained names whose assertion bodies changed are also explicit dispositions.
# Changes to an unchanged body's surrounding fixtures are identified separately.
MIGRATIONS = {
    'tests/sdk_target/test_persistent_profile_and_recovery.py::test_profile_rejects_acknowledgement_ahead_of_durable_projection': 'The bound-owner acknowledgement now refuses a cursor ahead of its durable source cut before changing the shared consumer. The test asserts this earlier refusal and unchanged cursor, then deliberately corrupts the persisted cursor through SQL to retain the original independent reopen-integrity rejection.',
    'test_output_readiness.py': 'The same rejected scope must publish no canonical acceptance.committed group.',
    'test_partial_and_effect_admission.py': 'Unknown completion must publish no canonical accepted group; effect and output assertions remain.',
    'test_component_acceptance.py': 'Use accepted_metadata and the exact authority/payload preparation constructor ports; component qualification assertions remain.',
    'test_component_capacity_diagnostics.py': 'Capacity refusal must leave no canonical accepted group and release runtime value owners.',
    'test_diagnostic_outputs.py': 'Assert accepted/report separation through grouped events and exact ledger authority; normalized state remains empty for failed diagnostics.',
    'test_diagnostic_registration.py': 'Read compact diagnostic IDs directly and resolve rich details explicitly; occurrence identity and causality assertions remain.',
    'test_effect_evidence.py': 'Use a neutral observed fixture event for transport evidence; conflicting receipts still cannot authorize delivery or repetition.',
    'test_execution_origin_review.py': 'An early independent accepted scope is located through its atomic commitment event.',
    'test_execution_obligations.py': 'Concurrent journal pressure now refuses before consuming an admitted command\'s real reservation. The in-flight confirmed effect, atomic accepted output and both protected terminal facts therefore succeed; the test retains addressable effect truth after result close and verifies that all reservation counters return to zero.',
    'test_journal_diagnostic_failure.py': 'Inject failure on canonical commitment while retaining the primary storage diagnostic and known external effect.',
    'test_journal_retention.py': 'Exercise bounded indexed SQLite pages, archival cuts, gaps, writer ownership and transactional floor deletion instead of segment geometry.',
    'test_logical_acceptance.py': 'Exact canonical accepted references replace detached historical qualification; atomic-group changes have separate reviewed replacement nodes. The direct-retirement fixture first advances the newly registered default source consumer, preserving the unread-consumer barrier before exact runtime invalidation.',
    'test_logical_output_facts.py': 'Inspect immutable group members for exact logical use and parent scope instead of individual rich output facts.',
    'test_notification_actions.py': 'Bind subscriptions to canonical group membership and the actual journal owner; preserve delivery, scope and dedup assertions.',
    'test_notification_consumption.py': 'Consume exact member references through compact commitment pages while preserving atomic cursor/outbox behavior.',
    'test_output_obligations_and_generations.py': 'Locate obligation outcomes through compact group facts and resolved detail references.',
    'test_recovery_adversarial.py': 'Verify the v3 SQLite-ledger/object/source seed owner set and retained suffix with the same external-effect fencing guarantees.',
    'test_recovery_export_limits.py': 'Apply bounded SQLite snapshot and object package export limits; keep original owners usable after refusal.',
    'test_reuse_qualification_views.py': 'Canonical authority remains independent of mutable or unavailable source projections.',
    'test_selective_operations.py': 'Carry the exact accepted acquisition reference across restart for qualified HTTP 304 reuse.',
    'test_service.py': 'Commit required outputs through the canonical grouped event while preserving service lifecycle outcomes; shared-work fixtures await the observed waiting_shared state instead of elapsed time and retain the exact one-physical-call assertion.',
    'test_scheduling.py': 'A full journal rejects through evidence.capacity_exhausted during terminal-service reservation, before run publication; existing retained facts and scheduler state remain unchanged.',
    'test_source_state_authority.py': 'Replay recorded epoch-two authority from immutable records; retain renaming, malformed producer and typed refusal assertions. A legacy output.accepted claim is refused at append; an independently supplied legacy page is also refused by projection with no checkpoint.',
    'test_source_state_projection.py': 'Exercise normalized result/link rows, exact identity and transactional replay rather than rich duplicated rows.',
    'test_source_state_retention.py': 'Count normalized hot/cold rows and retain protected result/link groups under the same finite polling contract.',
    'test_source_state_retention_dependencies.py': 'Protect exact accepted groups and independently retained canonical proof; source retention preserves history floors and quota rollback.',
    'test_stage_facts.py': 'Resolve grouped output metadata and recorded typed stages without placing large evidence in fact payloads.',
    'test_storage_schema_cutover.py': 'Reject old SQLite/directory owner markers and unindexed WAL before mutation under storage epoch two.',
    'test_structural_value_ownership.py': 'Locate accepted structural children in grouped manifests while preserving staged-value lifetime and completed-member ownership.',
    'test_value_lifecycle.py': 'Assert closed runtime ownership and compact canonical acceptance metadata independently.',
    'tests/domains_target/rosstat/test_runtime.py': 'Expand the Rosstat offline scientific fixture to 14620 rows and retain full product, exact acceptance, notification and restart checks.',
    'test_journal_delivery.py': 'Use SQLite and canonical group selectors with the actual journal resolver; unknown deliveries still require reconciliation.',
    'test_product_coverage.py': 'Use unique result summaries, assessment_complete and separate matching source links; explicit partial acceptance remains required.',
    'test_selected_cbr_forms.py': 'Replace boolean projection authority with exact AcceptedUseRef and source-coordinate AuthorityQuery assertions.',
    'test_selective_collector_example.py': 'Use the SQLite journal backend; repeated 200/304 and retained archive behavior remains the asserted contract.',
    'test_selective_form_exports_example.py': 'Use the SQLite journal backend; CSV, sidecar and archive preservation assertions remain.',
    'test_selective_restart_state.py': 'Read normalized results and separate source keys, compare the compact basis fingerprint and retain explicit physical availability.',
    'test_observability_bounds.py': 'Test indexed row counts, bounded scan/page requests and corrupt sequence gaps in SQLite instead of segment files.',
    'test_persistent_profile_and_recovery.py': 'Bind notification preflight to its actual journal and check writer fencing through the SQLite owner.',
    'test_operation_evidence.py': 'Match exact immutable output members and AcceptedUseRef while preserving source-specific physical work distinctions.',
    'test_journal_value_codec.py': 'Use a neutral immutable fact fixture; exact portable JournalPage/Checkpoint roundtrip assertions remain.',
}


def test_inventory(repository):
    by_name, by_path = {}, {}
    for path in sorted((repository / 'tests').rglob('test_*.py')):
        relative = path.relative_to(repository).as_posix()
        names = []
        def walk(node, parents=()):
            for child in ast.iter_child_nodes(node):
                if isinstance(child, ast.ClassDef):
                    walk(child, (*parents, child.name))
                elif isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    if child.name.startswith('test_'):
                        node_id = relative + '::' + '::'.join((*parents, child.name))
                        by_name.setdefault(child.name, []).append(node_id)
                        names.append(child.name)
                else:
                    walk(child, parents)
        walk(ast.parse(path.read_text()))
        by_path[relative] = set(names)
    return by_name, by_path


def resolve_tests(names, by_name):
    result = []
    for name in names.split(',') if names else ():
        found = by_name.get(name, ())
        if len(found) != 1:
            raise ValueError(f'Expected one exact test for {name}: {found}')
        result.extend(found)
    return result


def baseline_tests(repository, current, by_name):
    files = subprocess.check_output(['git', 'ls-tree', '-r', '--name-only', BASELINE, 'tests'],
        cwd=repository, text=True).splitlines()
    entries = []
    for path in files:
        if not path.endswith('.py'):
            continue
        original = subprocess.check_output(['git', 'show', BASELINE + ':' + path], cwd=repository, text=True)
        target_text = (repository / path).read_text() if (repository / path).exists() else ''
        def bodies(source):
            return {node.name: ast.dump(node, include_attributes=False) for node in ast.walk(ast.parse(source))
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith('test_')}
        original_bodies, target_bodies = bodies(original), bodies(target_text)
        names = sorted(original_bodies)
        for name in names:
            if name in current.get(path, ()):
                changed = original_bodies[name] != target_bodies[name]
                reason = MIGRATIONS.get(path + '::' + name,
                    MIGRATIONS.get(path, MIGRATIONS.get(Path(path).name))) if changed else None
                if changed and reason is None:
                    raise ValueError(f'Unclassified changed test body: {path}::{name}')
                entries.append({'baseline_node': path + '::' + name,
                    'disposition': 'preserved_name_updated_target_contract' if changed else 'preserved_test_body',
                    'target_nodes': [path + '::' + name], 'migration_reason': reason,
                    'baseline_test_ast_sha256': hashlib.sha256(original_bodies[name].encode()).hexdigest(),
                    'target_test_ast_sha256': hashlib.sha256(target_bodies[name].encode()).hexdigest(),
                    'module_context_changed': original != target_text,
                    'execution_status': 'requires_final_tree_run'})
                continue
            if name not in REPLACEMENTS:
                raise ValueError(f'Unreviewed removed baseline test: {path}::{name}')
            targets, reason = REPLACEMENTS[name]
            entries.append({'baseline_node': path + '::' + name,
                'disposition': 'reviewed_target_contract_replacement',
                'target_nodes': resolve_tests(targets, by_name), 'reason': reason,
                'execution_status': 'requires_final_tree_run'})
    return {'schema': 'stratbox.wave-iii-test-dispositions/1', 'baseline_commit': BASELINE,
        'counting_unit': 'AST test functions before pytest parameter expansion',
        'counts': {'baseline_functions': len(entries),
            'preserved_names': sum(e['disposition'].startswith('preserved_') for e in entries),
            'preserved_bodies': sum(e['disposition'] == 'preserved_test_body' for e in entries),
            'updated_contract_bodies': sum(e['disposition'] == 'preserved_name_updated_target_contract' for e in entries),
            'reviewed_replacements': sum(e['disposition'] == 'reviewed_target_contract_replacement' for e in entries)},
        'items': entries}


def junit_summary(path):
    root = ET.parse(path).getroot()
    cases = list(root.iter('testcase'))
    failures, errors, skips = [], [], []
    for case in cases:
        node = case.get('classname', '') + '::' + case.get('name', '')
        for tag, destination in [('failure', failures), ('error', errors), ('skipped', skips)]:
            item = case.find(tag)
            if item is not None:
                destination.append({'test': node, 'reason': item.get('message', '')})
    return {'tests': len(cases), 'passed': len(cases) - len(failures) - len(errors) - len(skips),
        'failed': len(failures), 'errors': len(errors), 'skipped': len(skips),
        'failures': failures, 'error_details': errors, 'skip_details': skips,
        'seconds': sum(float(suite.get('time', 0)) for suite in root.iter('testsuite'))}


def capture_evidence(directory):
    entries = []
    paths = list(directory.iterdir())
    for sample_directory in (*directory.glob('*-samples'), *directory.glob('freeze[0-9]*')):
        if sample_directory.is_dir():
            paths.extend(sample_directory.rglob('*'))
    for path in sorted(paths):
        if not path.is_file():
            continue
        relative = path.relative_to(directory)
        stage = 'baseline' if 'baseline' in path.name and 'disposition' not in path.name else 'development'
        if relative.parts[0].endswith('-samples') and 'baseline' in relative.parts[0]:
            stage = 'baseline'
        destination = OWNER / 'evidence' / stage / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        # Raw logs/XML are kept compressed, with hashes of both representations.
        original = path.read_bytes()
        payload = gzip.compress(original, mtime=0) if path.suffix in {'.log', '.xml'} else original
        if path.suffix in {'.log', '.xml'}:
            destination = destination.with_suffix(destination.suffix + '.gz')
        destination.write_bytes(payload)
        entry = {'name': relative.as_posix(), 'capture_class': stage,
            'path': destination.relative_to(OWNER).as_posix(), 'bytes': len(payload),
            'sha256': hashlib.sha256(payload).hexdigest(),
            'original_bytes': len(original), 'original_sha256': hashlib.sha256(original).hexdigest(),
            'qualification': 'baseline_provenance' if stage == 'baseline' else 'preliminary_not_final_frozen_qualification'}
        if path.suffix == '.xml':
            entry['junit'] = junit_summary(path)
        if path.suffix == '.json':
            parsed = json.loads(original)
            if isinstance(parsed, dict):
                entry['declared_identity'] = {key: parsed[key] for key in
                    ('schema', 'version', 'implementation_identity', 'status', 'qualification', 'source_trees_unchanged') if key in parsed}
        entries.append(entry)
    return entries


def write_json(name, value):
    (OWNER / name).write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evidence', type=Path, required=True)
    args = parser.parse_args()
    by_name, by_path = test_inventory(REPOSITORY)
    checks = []
    for line in CHECKS.strip().splitlines():
        identity, stages, invariants, meaning, tests = line.split('|')
        checks.append({'id': identity, 'requirement': meaning, 'stages': stages.split(','),
            'invariants': invariants.split(','), 'test_nodes': resolve_tests(tests, by_name),
            'script_cases': SCRIPT_REQUIREMENTS.get(identity, []),
            'execution_status': 'mapped_pending_final_frozen_execution',
            'review_note': REVIEW_NOTES.get(identity)})
    assert [item['id'] for item in checks] == [f'Q{n:02}' for n in range(1, 79)]
    stages = []
    for key, (title, steps, owners) in STAGES.items():
        for path in owners:
            assert (REPOSITORY / path).exists(), path
        stages.append({'id': key, 'title': title, 'owners': owners,
            'steps': [{'id': f'{key}.{index:02}', 'requirement': value,
                       'execution_status': 'requires_stage_evidence_review'} for index, value in enumerate(steps, 1)],
            'acceptance_checks': [item['id'] for item in checks if key in item['stages']],
            'gate': 'G' + key[1:], 'gate_status': 'open_until_final_evidence_review'})
    dispositions = baseline_tests(REPOSITORY, by_path, by_name)
    evidence = capture_evidence(args.evidence.resolve())
    manifest = {'schema': 'stratbox.wave-iii-qualification-trace/1',
        'updated_at': datetime.now(timezone.utc).isoformat(), 'status': 'qualification_open',
        'baseline': {'commit': BASELINE, 'tree': BASELINE_TREE,
            'source_subtree': BASELINE_SOURCE_TREE, 'build': BASELINE_BUILD,
            'initial_suite': {'passed': 2496, 'failed': 3, 'skipped': 7},
            'subprocess_correction': {'passed': 3, 'failed': 0,
                'reason': 'Editable-install subprocess path contamination; rerun with explicit baseline PYTHONPATH.'},
            'interpretation': 'The correction establishes those three baseline cases; it is not a second complete-suite run.'},
        'frozen_target': None,
        'evidence_policy': 'Static mappings and preliminary pass reports cannot close a final-tree qualification gate.',
        'stages': stages, 'checks': checks,
        'invariants': [{'id': key, 'meaning': meaning, 'checks': [c['id'] for c in checks if key in c['invariants']],
            'status': 'requires_final_review'} for key, meaning in INVARIANTS.items()],
        'performance_gates': [{'id': key, 'criterion': meaning, 'status': 'requires_final_measurement'}
            for key, meaning in PERFORMANCE.items()],
        'evidence': evidence}
    write_json('traceability.json', manifest)
    write_json('test-dispositions.json', dispositions)
    (OWNER / 'acceptance-matrix.md').write_text(
        '# Wave III acceptance matrix\n\n'
        'This matrix maps every mandatory check to current executable fixtures. '
        'Its status is **qualification open**: mapped tests and preliminary executions '
        'require final-tree execution evidence before an acceptance check closes. '
        'The machine-readable record in `traceability.json` also carries invariants, stages and supplementary script cases.\n\n'
        '| Check | Required property | Exact executable fixtures | Additional review |\n'
        '|---|---|---|---|\n' + '\n'.join(
            '| ' + item['id'] + ' | ' + item['requirement'] + ' | ' + '; '.join('`' + n + '`' for n in item['test_nodes'])
            + ' | ' + ('; '.join(item['script_cases']) + ('; ' if item['script_cases'] and item['review_note'] else '')
                + (item['review_note'] or 'Final-tree execution required.')) + ' |' for item in checks) + '\n')
    (OWNER / 'stage-gates.md').write_text(
        '# Wave III implementation and qualification gates\n\n'
        'The implementation route covers E00 through E08. Each substep retains '
        'an explicit requirement; stage closure requires executed evidence and '
        'review of the associated acceptance checks. All final gates remain '
        '**open** until a frozen capture is attached.\n\n' + '\n\n'.join(
            '## ' + stage['id'] + ' — ' + stage['title'] + '\n\n'
            + 'Owners: ' + ', '.join('`' + owner + '`' for owner in stage['owners']) + '.\n\n'
            + '| Step | Required result |\n|---|---|\n'
            + '\n'.join('| ' + step['id'] + ' | ' + step['requirement'] + ' |' for step in stage['steps'])
            + '\n\n' + stage['gate'] + ': final evidence review required. Acceptance checks: '
            + ', '.join(stage['acceptance_checks']) + '.' for stage in stages) + '\n')
    print(json.dumps({'status': manifest['status'], 'stages': len(stages),
        'substeps': sum(len(stage['steps']) for stage in stages), 'checks': len(checks),
        'invariants': len(INVARIANTS), 'evidence_files': len(evidence),
        'baseline_test_dispositions': dispositions['counts']}, indent=2))


if __name__ == '__main__':
    main()
