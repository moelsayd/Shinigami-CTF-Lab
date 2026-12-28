# Level design

This is the pattern every level follows. `tools/audit_levels.py` checks a level
against it and exits non-zero when the level breaks it.

## Shape

- A level holds **18 to 21 labs**.
- Labs are numbered in play order inside the level.
- The **last lab is a comprehensive exam** over that level, and it is the gate to
  the next level.
- The two side levels (`Android-Exam`, `Blackbox-Reality-Exam`) are single exams
  by design and are not held to the 18-21 rule.

## One lab, one idea

- Each lab teaches **one idea**, and the idea is written in one line in the
  manifest (`skills`, first entry).
- **No two labs in a level teach the same idea.** A level that spends 7 of its 18
  labs on "find the file that was left exposed" has 12 labs, not 18.
- Ideas are drawn from a fixed vocabulary so repeats are visible:
  exposure, enumeration, credentials, injection, access-control, token,
  server-side (SSRF/pivot), client-side, mobile, race, file-handling,
  deserialisation, crypto.

## One lab, one scenario

- Every lab is a different organisation, a different service shape and a
  different entry point. "A portal with `robots.txt`" cannot be the scenario of
  five labs in the same level.
- A scenario states: who the target is, what the learner can see at the start,
  and what success looks like. It never states the path.
- Scenario text is what makes a lab memorable; the technique is what makes it
  useful. Both are required.

## Escalation inside a level

Three blocks of six labs:

| Block | Labs | Shape | Points |
|---|---|---|---|
| 1 | 1-6 | one step: see it, do it | base |
| 2 | 7-12 | two steps: a leak, then the use of it | x1.5 |
| 3 | 13-17 | ambiguous: a decoy, a dead end, no obvious entry | x2.5 |
| Exam | 18-21 | everything above, in one scenario | x3 or more |

Difficulty comes from **less guidance and longer chains**, not from hiding the
service or from a bigger hint.

## The final exam

An exam is not one more lab. It qualifies only if all of these hold:

1. **Reuses at least four ideas from its own level.** It introduces no new
   technique - that is what the next level is for.
2. **One coherent scenario** with at least three services, at least one of which
   is not directly reachable at the start.
3. **A chain of at least four steps**, where the output of one step is the input
   of the next (credential, token, key, hostname, path).
4. **A real end**: either a single flag behind the last step, or two halves that
   must be combined. No flag reachable from a single early step.
5. **At least one decoy** that looks like a finding and is not.
6. **No answer in the task list.** Tasks describe goals, never values. (An exam
   in the current repo prints its own flag in task 10; that is a defect.)
7. **Graded hints only**: three hints, each a nudge, never the payload.
8. **A solver** in `tests/` that walks the whole chain from a clean start and
   submits the flag. If the chain cannot be scripted end to end, it is not a
   chain.

Target effort: the exam should take 3-5 times a normal lab in the level.

## Rules every lab obeys

- a scenario paragraph, tasks that state goals, three graded hints, a writeup
- a per-install flag from the running service
- a health endpoint, automatic ports, clean start and stop
- a `solve.py` that proves it is solvable without reading the source
- stdlib-only Python; no internet, no Docker, no paid tool

## Completion

- Lab solved: its flag submitted.
- Level complete: **all labs and the exam** solved.
- Platform complete: every level complete.

## Acceptance checklist for a new lab

1. One idea, not in this level yet.
2. A scenario no other lab in the level uses.
3. The advertised weakness is actually implemented.
4. Three graded hints, no payload in the hints.
5. Per-install flag served by the running service.
6. `solve.py` gets the flag from a clean start.
7. `labctl doctor` clean, `tests/smoke.py` green for the level.
8. `tools/audit_levels.py` still passes for the level.
