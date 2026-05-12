---
phase: 3
slug: combat-system
status: draft
nyquist_compliant: false
wave_0_complete: false
created: 2026-05-12
---

# Phase 3 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | pytest 9.0.3 |
| **Config file** | none (pytest auto-discovery) |
| **Quick run command** | `python -m pytest tests/ -x -q` |
| **Full suite command** | `python -m pytest tests/ -v` |
| **Estimated runtime** | ~5 seconds |

---

## Sampling Rate

- **After every task commit:** Run `python -m pytest tests/ -x -q`
- **After every plan wave:** Run `python -m pytest tests/ -v`
- **Before `/gsd-verify-work`:** Full suite must be green
- **Max feedback latency:** 5 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|------------|-----------------|-----------|-------------------|-------------|--------|
| 03-01-01 | 01 | 1 | COMB-01 | — | N/A | integration | `python -m pytest tests/test_combat.py::test_player_attack -x` | ❌ W0 | ⬜ pending |
| 03-01-02 | 01 | 1 | COMB-02 | — | N/A | unit | `python -m pytest tests/test_combat.py::test_attack_resolution -x` | ❌ W0 | ⬜ pending |
| 03-01-03 | 01 | 1 | COMB-03 | — | N/A | unit | `python -m pytest tests/test_combat.py::test_damage_roll -x` | ❌ W0 | ⬜ pending |
| 03-01-04 | 01 | 1 | COMB-04 | — | N/A | integration | `python -m pytest tests/test_combat.py::test_enemy_turn -x` | ❌ W0 | ⬜ pending |
| 03-01-05 | 01 | 1 | COMB-05 | — | N/A | unit | `python -m pytest tests/test_combat.py::test_death_at_zero_hp -x` | ❌ W0 | ⬜ pending |
| 03-01-06 | 01 | 1 | COMB-06 | — | N/A | unit | `python -m pytest tests/test_combat.py::test_loot_resolution -x` | ❌ W0 | ⬜ pending |
| 03-01-07 | 01 | 1 | COMB-07 | — | N/A | manual | N/A — visual verification | N/A | ⬜ pending |
| 03-01-08 | 01 | 1 | COMB-08 | — | N/A | integration | `python -m pytest tests/test_combat.py::test_max_two_enemies -x` | ❌ W0 | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] `tests/test_combat.py` — stubs for COMB-01 through COMB-08
- [ ] `tests/test_equipment.py` — covers AC calculation, weapon selection, starting equipment

*If none: "Existing infrastructure covers all phase requirements."*

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| Combat feedback shows each roll, hit/miss, damage dealt, remaining HP | COMB-07 | Visual formatting verification — requires human judgment on readability | Enter combat, attack enemy, verify: (1) attack roll breakdown shown, (2) hit/miss clearly indicated, (3) damage breakdown shown, (4) both HP values displayed |

*If none: "All phase behaviors have automated verification."*

---

## Validation Sign-Off

- [ ] All tasks have `<automated>` verify or Wave 0 dependencies
- [ ] Sampling continuity: no 3 consecutive tasks without automated verify
- [ ] Wave 0 covers all MISSING references
- [ ] No watch-mode flags
- [ ] Feedback latency < 5s
- [ ] `nyquist_compliant: true` set in frontmatter

**Approval:** pending
