---
phase: 2
slug: world-navigation-scenarios
status: draft
nyquist_compliant: false
wave_0_complete: false
created: 2026-05-11
---

# Phase 2 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | pytest 9.0.3 |
| **Config file** | none (use defaults) |
| **Quick run command** | `pytest tests/ -x -q` |
| **Full suite command** | `pytest tests/ -v` |
| **Estimated runtime** | ~10 seconds |

---

## Sampling Rate

- **After every task commit:** Run `pytest tests/ -x -q`
- **After every plan wave:** Run `pytest tests/ -v`
- **Before `/gsd-verify-work`:** Full suite must be green
- **Max feedback latency:** 10 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|------------|-----------------|-----------|-------------------|-------------|--------|
| 2-01-01 | 01 | 1 | WRLD-01 | — | N/A | unit | `pytest tests/test_scenario_loader.py::test_load_utf8sig -x` | ❌ W0 | ⬜ pending |
| 2-01-02 | 01 | 1 | WRLD-02 | — | N/A | unit | `pytest tests/test_scenario_loader.py::test_scenario_fields -x` | ❌ W0 | ⬜ pending |
| 2-01-03 | 01 | 1 | WRLD-03 | — | N/A | unit | `pytest tests/test_scenario_loader.py::test_room_fields -x` | ❌ W0 | ⬜ pending |
| 2-01-04 | 01 | 1 | WRLD-07 | — | N/A | unit | `pytest tests/test_scenario_loader.py::test_exit_validation -x` | ❌ W0 | ⬜ pending |
| 2-02-01 | 02 | 1 | WRLD-04 | — | N/A | unit | `pytest tests/test_world_model.py::test_move -x` | ❌ W0 | ⬜ pending |
| 2-02-02 | 02 | 1 | WRLD-05 | — | N/A | unit | `pytest tests/test_world_model.py::test_look -x` | ❌ W0 | ⬜ pending |
| 2-02-03 | 02 | 1 | WRLD-06 | — | N/A | unit | `pytest tests/test_world_model.py::test_explore -x` | ❌ W0 | ⬜ pending |
| 2-03-01 | 03 | 1 | CMD-01 | — | N/A | unit | `pytest tests/test_command_parser.py::test_chinese_synonyms -x` | ❌ W0 | ⬜ pending |
| 2-03-02 | 03 | 1 | CMD-03 | — | N/A | unit | `pytest tests/test_command_parser.py::test_directions -x` | ❌ W0 | ⬜ pending |
| 2-03-03 | 03 | 1 | CMD-04 | — | N/A | unit | `pytest tests/test_command_parser.py::test_unknown_command -x` | ❌ W0 | ⬜ pending |
| 2-04-01 | 04 | 1 | SCEN-01 | — | N/A | integration | `pytest tests/test_scenario_loader.py::test_blackstone_loads -x` | ❌ W0 | ⬜ pending |
| 2-04-02 | 04 | 1 | SCEN-02 | — | N/A | integration | `pytest tests/test_scenario_loader.py::test_misty_forest_loads -x` | ❌ W0 | ⬜ pending |
| 2-04-03 | 04 | 1 | SCEN-03 | — | N/A | integration | `pytest tests/test_scenario_loader.py::test_wizard_tower_loads -x` | ❌ W0 | ⬜ pending |
| 2-05-01 | 05 | 1 | DATA-01 | — | N/A | unit | `pytest tests/test_data_files.py::test_monsters -x` | ❌ W0 | ⬜ pending |
| 2-05-02 | 05 | 1 | DATA-02 | — | N/A | unit | `pytest tests/test_data_files.py::test_items -x` | ❌ W0 | ⬜ pending |
| 2-05-03 | 05 | 1 | DATA-04 | — | N/A | unit | `pytest tests/test_data_files.py::test_spells -x` | ❌ W0 | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] `tests/test_scenario_loader.py` — stubs for WRLD-01, WRLD-02, WRLD-03, WRLD-07, SCEN-01..03
- [ ] `tests/test_world_model.py` — stubs for WRLD-04, WRLD-05, WRLD-06
- [ ] `tests/test_command_parser.py` — stubs for CMD-01, CMD-03, CMD-04
- [ ] `tests/test_data_files.py` — stubs for DATA-01..06
- [ ] `pytest` — install if not present

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| Chinese synonym recognition feels natural | CMD-01/CMD-03 | Subjective quality of Chinese input handling | Type various Chinese commands and verify correct parsing |
| Scenario narrative quality | SCEN-04 | Creative writing quality cannot be automated | Play through each scenario, verify narrative coherence |
| Error message clarity | CMD-04 | Chinese error message quality is subjective | Type invalid commands, verify helpful suggestions appear |

---

## Validation Sign-Off

- [ ] All tasks have `<automated>` verify or Wave 0 dependencies
- [ ] Sampling continuity: no 3 consecutive tasks without automated verify
- [ ] Wave 0 covers all MISSING references
- [ ] No watch-mode flags
- [ ] Feedback latency < 10s
- [ ] `nyquist_compliant: true` set in frontmatter

**Approval:** pending
