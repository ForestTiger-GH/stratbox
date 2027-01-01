# Which Windows owners changed between the report and the guide?

Work 05 under DEC-249 at be88e93d5acf6bc85715089f2d58d9b76df580e1. The frame is the reachability of the historical desktop observations in SYN-244 and their consequences for the four current guides, especially a return after loss of observation. Consult coverage/SRC-266 for report lines. Use these commits of ForestTiger-GH/stratbox-windows.

- A 959e9c4ce1441124af5111c1e025041714e04d3b from the cited Windows links
- W 4348d8f3e23bd2c2787feda81d4edade282a8b6a from the existing guide
- V 152986be30a2e0afdf4ad2732f2b3705bcb81e36 from sources/SRC-007 and still the main tip on comparison

## 1. Two directions

Extract exact A blob paths in G025 167. All 79 occurrences reduce to 54 unique paths, rows 1–54. Twenty changed and 34 remain byte-identical. Reverse from the complete A to V comparison, six commits ahead, zero behind, 60 affected paths. Include every Python path in src/stratbox_windows and tests, plus appdock/manifest.json, pyproject.toml and scripts/check_release_integrity.py. All 54 changes in this class have rows, 33 modifications, 18 additions and three removals. **Only twenty are in both 54s.** The other six changes concern LICENSE, README.md, docs/appdock-integration.md, docs/architecture.md, docs/development.md and scripts/check_internal_imports.py. Keep those with release and documentation comparison. They cannot resolve the runtime branch by themselves.

Add six unchanged controls outside the link set, rows 57–59,61,64 and 94. Compare each selected path on both sides by returned object and contents, 167 present file instances at 94 names. Absence is taken from the directed change, never a failed read. Recheck 39 entries at W directly. All but 55 match V. The broader W to V delta in sources/SRC-007 also retains the package source. No assumption of identity across the whole installation.

## 2. Route by consumer

| Question and countercheck | Rows and consequence |
| --- | --- |
| Can a launch assertion still conflict with the package or context? | 1–3,8,10–14,19,32–34,52,55,56,64,75,87,91,94. Test each version at its own boundary. Keep release and machine compatibility beyond the declared floor out of the behavior verdict. |
| Can a remembered composite reach the old execution branch? | 4–5,20–21,27–29,47,53–54,58,63,65–70,73–78,80,86,92. Compare registry expansion with bypass of the handler route. Require the workspace gate actually reached. |
| What if a case fails while the last execution view still says starting? | 3–6,9,15,20–23,47,51,59–62,67,69–70,79,88–90,92. Trace both from worker exit and from the next startup predicate. Missing direct reader contrast in Desktop Current How 04/01 §§3–5 merits bounded study. |
| Are the retained views one record? | 6–7,9,16–19,22–26,30–32,35–51,57,59–62. Contrast unchanged stores and preferences with replaced case, output, display and persistence code. Compare previously studied notices, form and file paths before inferring new guarantees. |
| Does the historical account qualify the editor? | 3,71–72,81–85,87,93. The newer surface has its own owner in Desktop Current How 03/01. Reserve editor claims for the Forecast and Desktop comparison. The old runner observations cannot cover those paths. |

Positions are local to this comparison. The frame is saturated for identifying which return paths need comparison. The source-first pass exposed the new execution client and the editor outside the historical links. The reverse pass from the reader's last visible state added context decoding, the error owner and the controls for visible activity. These lead back to the same worker, stores, independent session and last-view consumers. Installation, timing, OS behavior, release support, real data and independent assurance remain unknown here. Reopen for any new entry, handler binding, status branch, history schema, reader or platform revision. This is discovery and content identity. It makes no claim to full semantic reading of code or to test execution.

## 3. Exact lookup

S/ abbreviates src/stratbox_windows/. Mentions count A links. A and V contain blob identities. For W, the dot indicates reliance on the separate comparison only.

| Row | Path | Mentions | A | V | W direct |
| --- | --- | --- | --- | --- | --- |
| 1 | `appdock/manifest.json` | 4 | 98004fb56cb6e19c3c88990fd51d6aa7724828c9 | fc50af102c464ed06ad6c6183aef6436bea667ca | = V |
| 2 | `S/adapters/appdock/entry.py` | 1 | 87e80cf4e8c30f4726419b30f41bfa43d0d7b5e9 | 87e80cf4e8c30f4726419b30f41bfa43d0d7b5e9 | = V |
| 3 | `S/runtime/bootstrap.py` | 1 | 689ab36f0f7c4ec7cc63047a5dbefd773d60fea2 | e80d5d55fcd5cfb978ee556189bad8c9498f65e3 | = V |
| 4 | `S/application/scenarios/runner.py` | 6 | 83b69bfb62c37591bcfa2a897ad6bbe920d2395f | 6ee17f6d892e441c59e57ab7a5e5231c8a113ccc | = V |
| 5 | `S/presentation/qt_desktop/scenario_coordinator.py` | 3 | 59676f41df8567e1bc7ca3ce1c0f137d6e31ae88 | 9b23e90a998b6e27a92a87ee639dbd5aa43f968a | = V |
| 6 | `S/application/history/persistence.py` | 3 | 95a48a89cc9c11e8a3adeedd7cb925d613c8692c | 8afd212a93a8172b64503119d8e471746d8c2f65 | = V |
| 7 | `S/application/background/store.py` | 2 | d431b461a39857ed032957f852a1c2e7ca3c7705 | d431b461a39857ed032957f852a1c2e7ca3c7705 | · |
| 8 | `tests/smoke/test_repository_contract.py` | 3 | 08179671caf2ae9051f0cf33c3f9ba51c7685890 | 6aa34251519947df7eb4343fbc26c8653164dc79 | = V |
| 9 | `S/application/artifacts/models.py` | 2 | aafbd68ec9ab5ac526e02879a0ac9b149edda1c6 | 09363a739fdc3754d163632477e1630524d615ea | = V |
| 10 | `tests/conftest.py` | 1 | 338a44652125fbc658bd098d16b776e7af0e02be | 5d5942fae403c56ebe781787e01e8dae98f3148d | = V |
| 11 | `tests/contracts/test_appdock_entry.py` | 1 | 506e8a3218aaab250694d0e4959a88e4e3fd3e0e | 506e8a3218aaab250694d0e4959a88e4e3fd3e0e | · |
| 12 | `tests/contracts/test_runtime_contracts.py` | 1 | 51bbdb1df2d21789b6ba916da8cdc88bb4ed9b9c | 51bbdb1df2d21789b6ba916da8cdc88bb4ed9b9c | = V |
| 13 | `tests/smoke/test_external_core_dependency.py` | 1 | 430b7e977b84cbec2d58e110c27f6947606e1fa6 | 3def61541ec0164e8d0d1a14bfdd789b72d4a5a6 | · |
| 14 | `tests/unit/test_paths.py` | 1 | 7bf20f0bc69ba83b238cde22c6a4bc2ef4e80ab5 | 7bf20f0bc69ba83b238cde22c6a4bc2ef4e80ab5 | · |
| 15 | `tests/unit/test_scenario_chat_projector.py` | 1 | 78cfd7a741f60c63a90fb960f71ed8463b92d401 | 5f837137042d653d71c7bd3dac16fb9c99145b57 | · |
| 16 | `tests/unit/test_workspace_explorer_service.py` | 1 | a377bf146bc1cd634411f25783487564b24ab5e3 | a377bf146bc1cd634411f25783487564b24ab5e3 | · |
| 17 | `tests/unit/test_workspace_registry.py` | 1 | 5e8570ae0f6e835428b710d75d179c0e727b4d9e | 5e8570ae0f6e835428b710d75d179c0e727b4d9e | · |
| 18 | `tests/unit/test_workspace_resolver.py` | 1 | 3e3ad43f42451ef9c6b58b525f1ba21c2e8dab59 | 3e3ad43f42451ef9c6b58b525f1ba21c2e8dab59 | · |
| 19 | `S/runtime/session_runtime.py` | 2 | 1611da43bc5c00b02db0b9143355e1c84e43251a | 1611da43bc5c00b02db0b9143355e1c84e43251a | = V |
| 20 | `S/application/operations/execution/runner.py` | 3 | a01bf8d2aa63c3812e7620f42bd1367431782bd8 | 2beea6cc2570c680aea6b70984f2a0631e618f4a | = V |
| 21 | `S/presentation/qt_desktop/workers.py` | 2 | 8265a49dc268c307d5b453f2da287ab587c9500c | 99cbc491798d15fa9e362339552fc65e7d2fa191 | = V |
| 22 | `S/application/artifacts/store.py` | 1 | 9c1c55d6356ece2b25ea3337258d873b3487ab7e | 9c1c55d6356ece2b25ea3337258d873b3487ab7e | · |
| 23 | `S/application/cases/models.py` | 2 | b8dbd4cc6e17c5e84d19d2193a00005d35daed81 | f68f8c07678b1778f7c2a83c2627cf1afdd9fb7e | = V |
| 24 | `S/application/events/models.py` | 1 | 52a56d74648f81e602d05259dc2ef26e59346185 | 52a56d74648f81e602d05259dc2ef26e59346185 | · |
| 25 | `S/application/events/store.py` | 1 | 448eccd2e4fc9c9bc951dac8aded168e01e15919 | 448eccd2e4fc9c9bc951dac8aded168e01e15919 | · |
| 26 | `S/application/logs/models.py` | 1 | 9aee215e6fb34a9c33e6c446c839da22e7d1409d | 9aee215e6fb34a9c33e6c446c839da22e7d1409d | · |
| 27 | `S/application/operations/execution/artifacts.py` | 1 | 5ca9b3b309eb41da9b27b38634d60188d33645a5 | 5ca9b3b309eb41da9b27b38634d60188d33645a5 | · |
| 28 | `S/application/operations/execution/requests.py` | 1 | a26184d1f8c503bc587db2de61aa44f9b1608b7c | b11cc69735b4cdb740b6878e584d7a770a0784ee | · |
| 29 | `S/application/operations/execution/result_mapper.py` | 1 | b181751a4dc473db90e5cd9acabc11e94711dfd2 | b181751a4dc473db90e5cd9acabc11e94711dfd2 | = V |
| 30 | `S/runtime/config.py` | 3 | 2cce3c1c0927455f88042b735ccb584c1d6270bb | 2cce3c1c0927455f88042b735ccb584c1d6270bb | = V |
| 31 | `S/runtime/user_preferences.py` | 1 | 41d3c41bd8ce46312c589b933520110d6a374b7b | 41d3c41bd8ce46312c589b933520110d6a374b7b | = V |
| 32 | `S/runtime/paths.py` | 1 | 843aabc6aa1a8bb40f1180ac6138573b64d9fe5c | 843aabc6aa1a8bb40f1180ac6138573b64d9fe5c | · |
| 33 | `S/runtime/context.py` | 1 | 913bc15ef9b3f61d46cae4995b5a2d2a4ef7ff29 | 746d097b3ce911dd0b5b0446bb946bea2157d9ac | · |
| 34 | `S/adapters/desktop_host/services.py` | 1 | 634c7fb82e361d41cf1c255f1032eba06f5f0323 | 634c7fb82e361d41cf1c255f1032eba06f5f0323 | · |
| 35 | `S/application/background/models.py` | 1 | 33e00590b301366cefa10f1ae8c8505b9d75fc8f | 33e00590b301366cefa10f1ae8c8505b9d75fc8f | · |
| 36 | `S/application/background/registry.py` | 1 | 88382904813f410ee25f37f37fd365731f890c9a | 88382904813f410ee25f37f37fd365731f890c9a | · |
| 37 | `S/application/assignments/models.py` | 1 | 8555abaa2a1ff0a38cfd99ba73a5625f2341273c | 8555abaa2a1ff0a38cfd99ba73a5625f2341273c | = V |
| 38 | `S/application/assignments/store.py` | 1 | c6049ec30e1ce2c807e3615722577ba47383ee3e | c6049ec30e1ce2c807e3615722577ba47383ee3e | · |
| 39 | `S/application/presence/models.py` | 1 | d7675c9d2b36007acd439a3cdeb5d95ae42a2494 | d7675c9d2b36007acd439a3cdeb5d95ae42a2494 | · |
| 40 | `S/application/presence/service.py` | 1 | f9dff0411e3f37c1ea56764a87399a9d3287ff35 | f9dff0411e3f37c1ea56764a87399a9d3287ff35 | = V |
| 41 | `S/presentation/qt_desktop/panels/participants_panel.py` | 1 | 46b8e4f2567c6be34e390b68b1209b89f44ca88a | 46b8e4f2567c6be34e390b68b1209b89f44ca88a | · |
| 42 | `S/application/logs/store.py` | 1 | ec2548884e9315135afbfed1e0045d7b470e0878 | ec2548884e9315135afbfed1e0045d7b470e0878 | · |
| 43 | `S/application/logs/tail.py` | 1 | d9b24fc915d1d1bdb2b234f662951129aedc649a | d9b24fc915d1d1bdb2b234f662951129aedc649a | = V |
| 44 | `S/presentation/qt_desktop/panels/logs_panel.py` | 1 | 6b72c8261a4868962f6fed7691b1ebe4e065f912 | 6b72c8261a4868962f6fed7691b1ebe4e065f912 | · |
| 45 | `S/runtime/logging.py` | 1 | f1bec8ee2c2b20a31daef5d1f3c44a871da31ff3 | f1bec8ee2c2b20a31daef5d1f3c44a871da31ff3 | · |
| 46 | `S/runtime/version.py` | 1 | 77f9134941b0ea700aba7e8547bc11868e3b168c | 77f9134941b0ea700aba7e8547bc11868e3b168c | = V |
| 47 | `S/presentation/qt_desktop/shell/main_window.py` | 1 | 978d3193397fd3d512bd1f4d3a7b842586539862 | 19328fdbc14e65798102a2ef01b944205f28aa1d | = V |
| 48 | `S/application/workspace/explorer_service.py` | 1 | fccd0e97c33bbe367abd458a5514e7e3542a79a6 | fccd0e97c33bbe367abd458a5514e7e3542a79a6 | · |
| 49 | `S/application/workspace/explorer_provider.py` | 1 | c1ef85981c5006e895846402a51429dabd4e789b | c1ef85981c5006e895846402a51429dabd4e789b | · |
| 50 | `S/application/workspace/resolver.py` | 1 | bc984cf4a4aa2f42b9c29cd367dda7fb82aec9a2 | bc984cf4a4aa2f42b9c29cd367dda7fb82aec9a2 | = V |
| 51 | `S/presentation/common/scenario_chat/projector.py` | 1 | 6cfe3b0dcdc6aac1afb718da45a64abd4f556e12 | 511181e6d62182078bcef497d99162071d897237 | = V |
| 52 | `S/__main__.py` | 1 | a09bb6ecb6976d1d2ce00b8050d791a3f2ef697a | 5ebc256e6443867993c8e81c32e953086c4141c9 | = V |
| 53 | `S/application/operations/catalog/registry.py` | 2 | 206355b37cf753ad28f043b43cdb4dd07f94862b | aa0049a48f69e007a437a27011ac1f63e4644974 | = V |
| 54 | `S/application/scenarios/registry.py` | 2 | d7d0f6c04b0d4cc50e676499721d5b5fb17e8ab8 | 7d715b939de4fa2360adb504fab3f95ebfce6a39 | = V |
| 55 | `pyproject.toml` | 0 | a9618a5c1f6db5cbd87f4266beadac82dc1a2d3a | d94ddbb70bc5784b399ce199888bb056f6da3df0 | 55a8a2b96c8a089d86780f312d899f9cede64df1 |
| 56 | `scripts/check_release_integrity.py` | 0 | 9e154b7ab90db8cb9485c2d5a9d724d1fea8fba7 | fdec47cffdbccb58901db6c5379c3ddafb933da3 | · |
| 57 | `S/presentation/qt_desktop/components/background_strip.py` | 0 | 57dbdca02e4a0cb5d5b2f3118d4dea2af09928fb | 57dbdca02e4a0cb5d5b2f3118d4dea2af09928fb | · |
| 58 | `S/application/scenarios/models.py` | 0 | 189bccba407caa24c1b243e41955dc22b7f44170 | 189bccba407caa24c1b243e41955dc22b7f44170 | = V |
| 59 | `S/presentation/qt_desktop/shell/center_panel.py` | 0 | 73fd1599018fa482f4cb6f0dfaa6746bfa9355af | 73fd1599018fa482f4cb6f0dfaa6746bfa9355af | = V |
| 60 | `S/application/scenarios/history_export.py` | 0 | c108248b741e00cc19e45bb7ff468318cf2b9c80 | c28c1d045b810199af66c7a03418084ba062cd2d | = V |
| 61 | `S/presentation/qt_desktop/scenario_chat/widgets.py` | 0 | 33c9d3eeba03e8398f0fdb66f3eaef2ddb3cc9c1 | 33c9d3eeba03e8398f0fdb66f3eaef2ddb3cc9c1 | · |
| 62 | `S/presentation/qt_desktop/shell/right_drawer.py` | 0 | 223ed452c2d92750862c203777421328b9efd3bc | 331d08362fc83dad5b6e5e95c797d647ab8bac5e | · |
| 63 | `S/application/operations/catalog/models.py` | 0 | 5bdad07c19a6a6fb86636109f8ccced1cf1bb2b0 | b77acfb32968ae7d07fe0845d26887aeecc561a1 | · |
| 64 | `S/runtime/errors.py` | 0 | afca5d65b088ca11f5f689f158be2b0f9da066ee | afca5d65b088ca11f5f689f158be2b0f9da066ee | · |
| 65 | `S/adapters/stratbox/__init__.py` | 0 | absent | 77721a7f2c5f3b77e153ebb58651e1fb8c46d163 | · |
| 66 | `S/adapters/stratbox/data.py` | 0 | absent | 0a4c77df5dcb08a8f5411a93e823fb6b53afd9bd | · |
| 67 | `S/adapters/stratbox/execution.py` | 0 | absent | ddcad869815f1cc0c8c4a9b8dcf8dd13a92f3360 | = V |
| 68 | `S/application/execution/__init__.py` | 0 | absent | ca305aabed51612e66166a4cd828c7317d1981f7 | · |
| 69 | `S/application/execution/models.py` | 0 | absent | 3aafba9cc1b20a58178324ade227b9ab945c6ec8 | = V |
| 70 | `S/application/execution/port.py` | 0 | absent | 0292652423a244a55e288d68b0122d4b7c21f9b0 | · |
| 71 | `S/application/forecasting/__init__.py` | 0 | absent | c010f81eed2508239b21907099998c4d2525bb64 | · |
| 72 | `S/application/forecasting/workspace.py` | 0 | absent | 65b9a42585ab493c7316f185363c91448b3d8dbe | · |
| 73 | `S/application/operations/execution/analytical.py` | 0 | absent | d3555c39659ea74a0bd192c3dbab56bd6073b186 | = V |
| 74 | `S/application/operations/handlers/cbr_file_collector.py` | 0 | 6a629ea3f4d2d58ecdd0188b67a00dffe4c10fbd | absent | · |
| 75 | `S/application/operations/handlers/diagnostics.py` | 0 | 8c124375ab9db081be8b114191560ccdd33e1103 | 95f887263e80177456363b6d4f9645f356e9e977 | = V |
| 76 | `S/application/operations/handlers/escrow.py` | 0 | ebbc2ca85a2e1dde0967e32ee06b81369b8ae0d2 | absent | · |
| 77 | `S/application/workspace/__init__.py` | 0 | bb04af64c7997efb89162ea3d547f96b096c6db3 | b497ef1ba331503d308b77ab681a545df93258d5 | · |
| 78 | `S/application/workspace/filestore.py` | 0 | 28997760e498656d0a46b6f17774d4d76a24566b | absent | · |
| 79 | `S/presentation/common/scenario_chat/execution.py` | 0 | absent | 785e4bacae4bcd79ccf6928ed28ef21235ef7499 | = V |
| 80 | `S/presentation/qt_desktop/components/scenario_composer.py` | 0 | bf65c3506a2b817175a1d2099c83b203085bf636 | 165b1524f20ca71516b5a6784657979d140e81c5 | · |
| 81 | `S/presentation/qt_desktop/forecasting/__init__.py` | 0 | absent | 4e6df4b9832a8ba5123714aef1c717f2a1201a9a | · |
| 82 | `S/presentation/qt_desktop/forecasting/note_editor.py` | 0 | absent | d9e5e4b7242c1a08e14277099a871235e0e93d08 | · |
| 83 | `S/presentation/qt_desktop/forecasting/panel.py` | 0 | absent | 60ecf1ccd5f7700bb37e489bea673422408720da | · |
| 84 | `S/presentation/qt_desktop/forecasting/paste_dialog.py` | 0 | absent | 4a8af5f391b41f48fe1d20ddd40d27af4996b260 | · |
| 85 | `S/presentation/qt_desktop/forecasting/table_model.py` | 0 | absent | 722dee86dc2aaf8704a0157e585f534748a0262b | · |
| 86 | `S/presentation/qt_desktop/forms/widgets.py` | 0 | e78abd2e94c494b65c674c346c008bb5c6bc2766 | cc28b0b20bb53083ab36ed0e5e5fa39e5b970091 | · |
| 87 | `S/presentation/qt_desktop/main.py` | 0 | 10325561d9785d9d57887eb71274d01b17969749 | a4cd7bcd49e4e892d1fa6cc7360f09b3fb24f7c9 | · |
| 88 | `S/presentation/qt_desktop/panels/artifacts_panel.py` | 0 | 944ae7f57d6582d69bbf4de56430f19bd395cfc2 | 9b289bfe5a57a5e9ada5a21f211ad211540f8881 | · |
| 89 | `S/presentation/qt_desktop/panels/case_panel.py` | 0 | 9c517db9294428c7af3da04491328d597b0e040b | b1d0be8c324c2c3b9f4040c0d8a57cd1cc2617f8 | = V |
| 90 | `S/presentation/qt_desktop/shell/top_bar.py` | 0 | 9f0ea4d827caab13038f12ffc67efc058fe1f3f6 | f3903bfcfaa0d58d92d501046772a0195f04619c | · |
| 91 | `tests/contracts/test_data_root.py` | 0 | absent | c6895af7899352a34876ca26f62b9012105eab6e | · |
| 92 | `tests/contracts/test_execution_client.py` | 0 | absent | 0933a1cb6f19ad16724ba10084af3e5de380dcde | = V |
| 93 | `tests/unit/test_forecasting_workspace.py` | 0 | absent | 5452d2563189930458a3439dbedfd05a4d3246d9 | · |
| 94 | `S/adapters/appdock/runtime_contracts.py` | 0 | f9379f7a03ad67e7ecce4a4c2c920c579ea99ec6 | f9379f7a03ad67e7ecce4a4c2c920c579ea99ec6 | = V |
