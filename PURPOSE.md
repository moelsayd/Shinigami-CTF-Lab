# Purpose

## What this platform is for

Shinigami Offensive Labs exists to turn "I watched a course" into "I can take a
machine apart on my own, offline, with the tools I will actually have".

It is a practice ground, not a course and not a scoring service. The learner is a
computer-science student with a phone (Termux) and a laptop, limited internet,
and no budget for cloud labs. Everything here runs on 127.0.0.1, needs no network
after setup, and teaches one technique at a time until the learner can chain
techniques without being told which one to use.

## What the learner gains, level by level

| Level | After finishing it the learner can... |
|---|---|
| Easy | enumerate a web service by hand and with a tool, spot exposed files, default credentials and basic injection, and follow a two-step chain to a flag |
| Medium | read a token, tamper with it, find an internal endpoint, reuse a credential, and turn a web foothold into a shell |
| Medium-Advanced | exploit logic and trust flaws (IDOR, mass assignment, role confusion), pivot between services, and work from a partial leak to a full compromise |
| Hard | work with ambiguity: decoys, inconsistent authorisation, async behaviour, deserialisation, and pick the right path without a task list telling them |
| Elite | exploit a flaw that only exists in code or in time - a GraphQL check that parses badly, a check-then-act race, a blind channel that needs a script - and explain the fix |
| Android / Blackbox exams | take an APK apart, and run a full blackbox engagement end to end |

The transferable skill is not any single vulnerability. It is: enumerate, form a
hypothesis, test it cheaply, keep the chain, and know when a finding is a decoy.

## What "solved" means

A lab is solved when the learner submits the flag that the **running service**
hands out. Flags are derived per install, so:

- reading the repository does not give the answer,
- the flag a friend posts online is useless,
- the only way to the flag is the intended weakness (or a better one).

Points are the lab's value minus 10% per hint taken, floored at 20%. The score is
a record of how independently the learner worked, not a competition.

## When a level is complete

A level is complete only when **every lab in it and its final exam are solved**.
The exam is the gate to the next level. Solving 17 of 18 labs is not finishing the
level - the exam is where the level's ideas have to work together.

The platform is complete when every level is complete.

## Non-goals

- Not a course: no lessons. Concepts belong in the learner's notes; this is where
  they get tested.
- Not a public service: nothing binds beyond 127.0.0.1, nothing is deployed.
- Not a flag hunt: the flag is a receipt. The writeup and the learner's own notes
  are the product.
- Not a simulation of a vulnerability it does not run. If a lab says padding
  oracle, there is a padding oracle.

## How the platform is judged

1. **Cold-box test**: after a level, can the learner do the same technique on a
   machine they have never seen, with no hints? That is the only real measure.
2. **Hint rate**: a level where most labs need hint 3 is mis-designed, not hard.
3. **Chain rate**: the exam is passed without hints, or the level is not done.
4. **Honesty**: every lab's advertised technique is implemented and has a solver
   in `tests/` that gets the flag from the running service.

## What the platform must never do

- ship a flag, a password or an answer in the repository,
- require internet, a cloud account or a paid tool,
- touch anything other than 127.0.0.1,
- present a magic string as a vulnerability.
