# Strategy Box Engineering Workspace Passport

## Engineering Subject

Strategy Box — единый прикладной аналитический проект, состоящий из core и отдельных application/surface-реализаций.

Текущие implementation owners:

- `stratbox` — core-библиотека: доменная бизнес-логика, нейтральная инфраструктура, данные, модели и вычислительные операции;
- `stratbox-windows` — Windows application/surface Strategy Box;
- будущие platform surfaces получают собственных implementation owners только после их фактического появления.

Рабочее пространство `_mw/` является центральным Research/Work/provenance-контуром Strategy Box и физически размещено в репозитории `stratbox`. Размещение здесь материалов другого Strategy Box repository не переносит ownership его кода или текущей продуктовой семантики.

AppDock — отдельный внешний проект. Strategy Box может зависеть от его контрактов и среды исполнения, однако AppDock не входит в Engineering Subject этого workspace. Здесь исследуется только граница интеграции, когда она материальна для Strategy Box.

## Governing basis

- Human Commission: 2026-10-06 — минимально оформить инженерный workspace Strategy Box, сохранить исторические материалы и сформировать свежий baseline.
- Human Commission: 2026-10-09 — подготовить единый Knowledge Product и непрерывный агентный цикл, не начиная саму консолидацию.
- Scope clarification: 2026-10-06 — один общий `_mw` используется для Research и Work по `stratbox` и `stratbox-windows`; дублирование каталогов и исследований между репозиториями не требуется.
- Initial core baseline before workspace realization: `stratbox@72345991b2db272493e5d7c512c0f01ab32ca9b5`.
- For continuous Knowledge Work use the instructions, FOUNDATION and Examples edition bound in `epochs-001-strategy-box-development/consolidation-2/METHOD-ROUTER.md`. Retain this passport at `_mw/AGENTS.md`, this active epoch and the filename rules below. The program specializes publication naming, fixed control names and design addresses.
- `consolidation-2/` specializes the active epoch. This passport retains workspace responsibility. Resolve current Work at its STATE and evidence at the pinned input or its direct current owner.
- Core product boundary: root `README.md`, `docs/`, `pyproject.toml`, `src/stratbox/`, `tests/` and `scripts/`.
- Windows product boundary: current direct owners in repository `ForestTiger-GH/stratbox-windows`.

### Local specialization

По прямой Human Commission отдельный Work Architecture artifact сейчас не создаётся. Функция Engineering Work Architecture свёрнута в этот паспорт `_mw/AGENTS.md`, потому что отдельного жизненного цикла и отдельного потребителя для второго документа пока нет.

Отдельные `WORK_STATE.md`, `EPOCH.md`, `tasks/`, `results/`, `inbox/`, `outbox/` и другие поверхности также не материализуются заранее. Они появятся только при возникновении реальной ответственности, состояния или потребителя.

## Semantic owner map

| Роль | Текущий владелец / маршрут | Семантика |
| --- | --- | --- |
| Strategy Box core implementation | `stratbox/src/stratbox/` | текущая библиотечная реализация core |
| Core packaging and dependencies | `stratbox/pyproject.toml` | текущая упаковка и dependency contract core |
| Shared Strategy Box Knowledge Product | `stratbox/docs/` | Unified English publication through Low-Level Design under the current program |
| Historic core documents | `stratbox/docs_old/1.0/` and `stratbox/docs_old/2.0/` | Original archive and previous knowledge collection, respectively. Both preserve the original files. |
| Knowledge consolidation Work | `stratbox/_mw/epochs-001-strategy-box-development/consolidation-2/` | Current program, checkpoint, source accounting and verification |
| Earlier consolidation | `stratbox/_mw/epochs-001-strategy-box-development/consolidation/` | Preserved evidence and open questions for reassessment |
| Core verification | `stratbox/tests/`, `stratbox/scripts/` | проверки и evidence core |
| Windows surface implementation | `ForestTiger-GH/stratbox-windows` | текущая реализация Windows application/surface |
| Future Strategy Box surfaces | их собственные репозитории после материализации | platform-specific реализация |
| Strategy Box engineering workspace | `stratbox/_mw/` | общий Work/Research/provenance, отдельный от product runtime |
| Workspace passport and Work Architecture | `stratbox/_mw/AGENTS.md` | текущий маршрут, границы и архитектура Work-контура |
| Workspace human overview | `stratbox/_mw/README.md` | навигационная проекция |
| AppDock | внешний проект и его собственные owners | внешняя платформа; здесь владеем только Strategy Box-side integration questions |

Один общий workspace не превращает `stratbox` в монорепозиторий и не делает его владельцем Windows-кода. Текущая продуктовая истина всегда разрешается через прямой owner соответствующего компонента.

## Active Development Epoch

Ровно одна эпоха активна:

`_mw/epochs-001-strategy-box-development/`

**Purpose:** сформировать проверенную исходную картину Strategy Box как системы, сохранить прежние материалы с честной provenance-семантикой и подготовить дальнейшее согласованное развитие core и application surfaces.

**Current posture.** This epoch remains active. Recover the documentation program from `consolidation-2/STATE.md`. Preserve the limits of the archived publication, including outstanding independent semantic verification. Product authority and execution evidence remain separate.

Повторное глобальное переоформление этой же работы не создаёт новую эпоху. Новая эпоха нужна при новом самостоятельном глобальном исходе или после явного закрытия текущей.

## Research architecture

Активный Research-контур находится в:

`_mw/epochs-001-strategy-box-development/research/`

### 01-old-notes

`_mw/epochs-001-strategy-box-development/research/01-old-notes/`

Роль: сохранять исторические заметки, прежние описания, ранние исследования и другие входы Strategy Box, возникшие до текущего формального workspace.

Материал здесь является source/provenance или историческим контекстом. Он не становится текущей архитектурой, текущим поведением или Product Decision из-за размещения в этой ветке.

### 02-base-study

`_mw/epochs-001-strategy-box-development/research/02-base-study/`

Роль: свежее базовое исследование фактического состояния Strategy Box по его прямым implementation owners.

Текущий состав включает отдельные исследования:

- core `stratbox`;
- Windows surface `stratbox-windows`.

Для каждого объекта первичный baseline — его фактический текущий репозиторий: код, упаковка, документация, тесты и инженерные проверки. `01-old-notes` используется как дополнительный источник вопросов и гипотез, но не как автоматическая текущая истина.

Research Result остаётся Research Result до отдельного допустимого перехода в продуктовый код, документацию, Decision или иной текущий owner.

### 03-consolidation-research

`_mw/epochs-001-strategy-box-development/research/03-consolidation-research/`

Роль: консолидировать накопленный Research corpus перед отдельной сборкой поддерживаемого Knowledge.

Ветка сводит темы и выводы между исследованиями, разрешает дублирование и противоречия, выравнивает терминологию и уровни абстракции, сохраняет provenance, отделяет текущее фактическое состояние от целевых гипотез и фиксирует UNKNOWN/пробелы. Основной вход — `02-base-study`; `01-old-notes` остаётся историческим source/provenance.

Результаты этой ветки остаются Research Results / Research Syntheses. Они не являются Scientific Knowledge, Product Decision, Target WHAT или Target HOW и не меняют implementation owners. Последующий Knowledge assembly имеет отдельный контракт и admission boundary.

### 04-ai-raised-topics

`_mw/epochs-001-strategy-box-development/research/04-ai-raised-topics/`

This branch covers research questions proposed by AI and refined by the project owner.

### 05-data-processing-architecture

`_mw/epochs-001-strategy-box-development/research/05-data-processing-architecture/`

This branch develops the common Strategy Box data processing model: complete
domain operation surfaces, artifact roles, source updates, integration,
calculations, products, parallel execution, observability, optional notifications
and autonomous AI interaction through the desktop MCP boundary.
It is the research route for finalizing those boundaries and their terminology.
Its results remain research proposals; implementation and maintained Knowledge
retain their existing owners and admission boundaries.

### 06-consolidation-and-additional-research

`_mw/epochs-001-strategy-box-development/research/06-consolidation-and-additional-research/`

Use this branch to compare findings across earlier studies and investigate
gaps or conflicting evidence. Check claims about current behavior against
the relevant implementation. Findings remain research until separately
accepted as product decisions or incorporated into maintained documentation.

## Naming new Markdown documents

Use these filenames for new standalone documents in `_mw/`. Brackets mark
optional parts. Omit the brackets from the filename.

```text
<FAMILY>[-<ROLE>]-<NNN>[_<Sentence-case-title>].md
<ROLE>-<NNN>[_<Sentence-case-title>].md
```

- **Family** identifies the writing form. Use `RESE` for research, `ARTI` for
  an article and `ENDO` for an engineering document.
- **Role** describes a distinct purpose. Add it only when useful, for example
  `RESE-SYN` for a research synthesis. Use a role alone for an operational
  record without a document family. Write both codes in uppercase.
- **Number** follows a hyphen and has exactly three decimal digits. Within
  the owning directory or namespace, start each full code at `001` and
  increment it independently. For example, after `RESE-001`, the next study
  is `RESE-002` and the first synthesis is `RESE-SYN-001`. Never reuse a live identifier,
  even with a different title.
- **Title** is optional. Introduce it with one underscore. Use a short English
  title in sentence case, capitalize the first word and preserve proper names
  and acronyms. Separate words with hyphens only.

Common roles include `SRC` (source record), `SYN` (synthesis), `QST` (question),
`DEC` (decision), `TSK` (task), `PLN` (plan), `STA` (work state), `RSL` (result),
`VRF` (verification result), `RPT` (report), `CLS` (closure), `AIN` (actor input),
`MSG` (message) and `EVD` (evidence record).

| Example filename | Purpose |
| --- | --- |
| `RESE-001_Regional-data-coverage.md` | Study of regional coverage |
| `RESE-SYN-001_CBR-reporting-dates.md` | Synthesis of findings about reporting dates |
| `ARTI-001_Data-processing-stages.md` | Article on the processing stages |
| `ENDO-001_Parser-contract.md` | Engineering specification |
| `TSK-001.md` | Task with no title suffix |

Keep `README.md`, `AGENTS.md`, fixed navigation names such as `Index.md`,
and established conventions for specific records such as `STATE.md`.
Leave existing names and paths intact. Any separate migration must update
affected references and readers together. A filename conveys neither approval
nor authority to create a record or change the product.

## Work architecture

1. Текущие Product owners остаются вне `_mw/`; Work-история не дублирует их.
2. Общие и межрепозиторные Research/Work Strategy Box живут в одном центральном workspace.
3. Отдельный surface-репозиторий по умолчанию не получает дублирующий Research-контур только потому, что имеет собственный код.
4. Epoch-bound Research и будущие специализированные Work-артефакты живут внутри активной эпохи.
5. Физическая вложенность не задаёт Authority, приоритет или истинность.
6. Research-ветки именуются `NN-kebab-case`; числовой префикс даёт устойчивую навигацию, а не обязательную последовательность.
7. Новая поверхность создаётся только при реальном отличии ответственности, жизненного цикла, потребителя, доступа, failure/recovery или maintenance.
8. Исторический материал сохраняется; неизвестное наследие не удаляется ради чистоты.
9. Один класс текущего продукта имеет один основной текущий маршрут. Производные описания и Research не конкурируют с product owner.
10. AppDock-side продуктовые решения остаются в собственном проекте AppDock; здесь фиксируется только Strategy Box-side интеграционная семантика.
11. The documentation program maintains its specialized contract, state and evidence in `consolidation-2/`. Its controller is defined in `PROGRAM.md`.

## Authority and change boundaries

Human Commission определяет Work и может менять организационный контур.

Research может устанавливать evidence, гипотезы, выводы и рекомендации в пределах своего Result, но само по себе не:

- переписывает текущую реализацию core или surface;
- меняет публичные/внешние контракты;
- переносит ответственность между Strategy Box repositories;
- присваивает Strategy Box ownership внешним проектам;
- превращает старую заметку в текущую архитектуру;
- создаёт обязательный следующий Work.

Изменение продуктовой реализации выполняется отдельным явно порученным Work в репозитории фактического owner с релевантной проверкой.

## Interaction capabilities

- `may_emit_human_message: true`
- `may_block_waiting_for_human: false`

Файловые inbox/outbox каналы сейчас не требуются и поэтому не создаются.

## Cold recovery

Для нового агента или нового чата:

1. прочитать корневой `AGENTS.md` репозитория `stratbox`;
2. прочитать корневой `README.md`;
3. открыть этот `_mw/AGENTS.md`;
4. For Research open the exact branch README. For Knowledge consolidation open `consolidation-2/` in the active epoch. Read `STATE.md`, `PROGRAM.md`, `README.md` and `METHOD-ROUTER.md`, then resolve `BASELINE.md`, `ARCHITECTURE.md` and the required inputs for the next Work.
5. определить фактический product owner исследуемого компонента;
6. читать только необходимые текущие code/docs/tests owners этого компонента и нужные Research materials.

Если задача касается `stratbox-windows`, текущая реализация читается из его собственного репозитория. Если задача касается интеграционной границы с AppDock, AppDock используется как внешний источник контракта; его внутренняя продуктовая архитектура не становится частью Strategy Box workspace.

Для понимания текущего продукта не требуется читать всю `_mw/` или восстанавливать историю по старым заметкам.

## Failure and fallback

Если текущая роль разрешается в ноль, несколько конфликтующих current-path кандидатов, устаревший locator или несовместимые источники, не выбирай по имени файла или исторической близости.

Для Product-состояния возвращайся к прямому owner соответствующего компонента. Для Work/Research — к этому паспорту и точной активной ветке. Материальную неоднозначность поднимай как отдельную проблему вместо скрытого выбора.

## Re-evaluation triggers

Пересмотри этот паспорт и при необходимости повторно обоснуй архитектуру и размещение Work-контура, если:

- меняется Engineering Subject или граница core/application surface;
- материализуется новый Strategy Box surface с собственным owner;
- появляется новый самостоятельный глобальный outcome;
- текущая эпоха закрывается или заменяется;
- появляется самостоятельный Work State, Task/Result lifecycle, file-backed human interaction или иной новый owner;
- Research приводит к принятой новой Knowledge/Product topology;
- cold entry перестаёт однозначно разрешать владельцев и безопасный следующий маршрут;
- физическая структура начинает расходиться с описанной здесь семантикой.

## Unified documentation program

Use `_mw/epochs-001-strategy-box-development/consolidation-2/` for the next commissioned consolidation. Its fixed entry names are `README.md`, `STATE.md`, `PROGRAM.md`, `BASELINE.md`, `ARCHITECTURE.md` and `METHOD-ROUTER.md`. Keep external method bindings in that router. Use the existing document grammar for other new Work records. Keep one current checkpoint. The prior route is read-only, including its operating instructions, assurance records and historical source IDs.

A direct start or resume commission activates continuous documentation work in that directory and `docs/` only. Re-evaluate the entire available knowledge base. End at a verified Low-Level Design set across the six subjects. Earlier LCD instructions are historical. Neither CLD nor product development belongs to this program. Changing a documentation boundary does not relocate an implementation. Keep private details out of both published and working material.

## Owner rule: research-independent maintained Knowledge (2026-10-12)

The maintained `docs/` publication must be readable and navigable if the historical Research and Work archives are deleted as one action. **Never add Markdown hyperlinks or navigation requirements from `docs/` to `_mw/`, historical `research/` or `docs_old/`.** Publish all material scientific meaning, assumptions, counterexamples, competing interpretations, evidence limits and admitted Product Decisions directly into the appropriate maintained Knowledge article. Preserve exact original source hashes, line spans, Research→Science transfers and adversarial review records exclusively in Work; Work may point to Knowledge. Links to current version-pinned public implementation code and independent standards remain separate, optional evidence. The docs-only archive-amputation and no-backlink checks in GitHub Actions enforce the structural rule; independent semantic Research preservation remains a different, uncompleted proof requirement. The owner has classified the original DOCX carrier as LOST; its extracted text has lower evidential weight, and no raw-byte recovery should be attempted.
