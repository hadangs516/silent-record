# 무음기록 (Silent Record) — Devpost 제출문

- 대회: InnovateHER Hackathon: Girls Who Code (Devpost)
- 트랙: **Safety & Accessibility**
- 마감: 2026-12-13 23:59 PST (헤더 표기 5:00pm EST) = 2026-12-14 07:00~16:59 KST
- 라이브: https://hadangs516.github.io/silent-record/
- 코드: https://github.com/hadangs516/silent-record
- 라이선스: MIT

---

## Inspiration

Getting from "something happened on the way home" to "there is a report" usually requires speech. You have to tell someone — a friend, a teacher, a police officer — and you have to do it while the memory is still sharp and while saying it out loud is hardest. The people most practiced at not talking about it are the ones most often expected to report it.

I wanted to build the step before the talking: a way to leave a record of what happened, in about fifteen seconds, without explaining it to anyone.

## What it does

Silent Record (무음기록) turns an incident into a sealed record with four taps:

- **When** (defaults to now), **where** (as much as you remember — a street corner is enough), **what** (chips: followed, spoken to, filmed or filmed at, touched, blocked, other), and **whether anyone saw**. A single optional line if you want one. No account, no free text required, no "describe the incident in detail".
- Each entry is **sealed with SHA-256**, and the seal includes the previous entry's fingerprint. Change or delete an entry and every seal after it stops matching.
- **"사슬 검증" (verify chain)** recomputes every seal and tells you either "intact — 8 entries match their seals" or exactly which entry broke and why. Nobody has to trust the app's word for it; the check is arithmetic on values the reader can see.
- **"사실 기록서" (statement of record)** lays the entries out as a printable document — date, place, what happened, witness, seal — with the verification result and the head fingerprint at the bottom, so it can be printed to PDF and kept or handed over.
- **JSON export**, so the record is not trapped in one browser.
- **Delete everything** with a confirmation, because a record someone is not ready to keep must be removable in one place.

It works in aeroplane mode. There is no server, no analytics, no request of any kind: the page is one HTML file with no dependencies.

## Why the chain matters

A log that anyone can quietly edit proves nothing, and a log that only the app can vouch for asks the reader to trust the app. Chaining the seals means the record carries its own evidence: if the third entry was altered, entries four onward no longer verify, and the check names entry three. It is not a signature and not a substitute for evidence collection — it only answers "has this changed since it was written", which is the question a log has to answer before anything else.

## How I built it

Plain HTML, CSS and JavaScript — one file, about 30 KB, no framework, no build step, no third-party request.

- **SHA-256 implemented in the file** (~40 lines). The browser's `crypto.subtle` is only available in a secure context, and a record tool has to work from a home-screen icon or an offline file, so I wrote the digest rather than depend on it.
- **Canonical form** (`prev ␟ at ␟ place ␟ what ␟ witness ␟ note`) keeps the seal reproducible: same values, same digest, on any device.
- **Design constraints taken from the moment it is used**: 52 px minimum tap targets, no colour-only meaning, large-text toggle, keyboard reachable, contrast checked, and nothing on screen that demands an explanation. The entry is one screen with the save button at the bottom, because the person using it may be typing with cold hands in a stairwell.
- **Nothing leaves the device**: `localStorage` only. Export and print are local file operations.

## Verification

`tests/verify.py` drives a real browser and checks: two entries are stored and listed; the chain verifies; the first entry starts from the genesis hash; the second inherits the first seal; seals are 64 hex characters; **editing an entry's text breaks verification at exactly that entry**; removing the altered entry restores verification; the statement renders a row per entry with the verification result; JSON export contains the entries; chips toggle `aria-pressed`; saving without choosing what happened is refused and stores nothing; and everything survives a reload.

## Challenges

- **Sealing without a library.** Getting the padding and the 32-bit rotation right took longer than the UI, and the test that catches a mistake is not "it produces a hash" but "two different records never produce the same one, and the same record always produces the same one".
- **Deciding what not to ask.** My first draft had a long incident form: exact address, description, offender description, mood, duration. Every field made the tool more useful to an investigator and less usable to the person in the stairwell. What is left is four taps, and the line for anything else is optional.
- **Saying what the tool does not do.** It does not report, does not contact anyone, and does not keep the record if the browser data is cleared. Those limits are on the page, not in a FAQ.

## What I learned

- A verification feature is only worth having if a stranger can run it: "intact, 8 entries" is a claim, "entry 3 no longer matches its seal" is evidence.
- Privacy is a build decision. With no server, the strongest promise I can make is the one I cannot break — there is nowhere for the data to go.
- The hardest part of a safety tool is the second screen. The first one gets built; the one that has to work while someone is upset is the one that decides whether the tool is real.

## What's next

1. **Seal export to a neutral witness** — a printed line to photograph, or a copy pasted into a message to a friend, so the record's state is fixed outside the phone.
2. **Time anchoring** — a local hash of a public timestamp, so "when it was written" is not only the device's claim.
3. **A second person's view** — a companion sheet for a friend or teacher who receives the record, with what it does and does not prove.
4. **Korean/English parity** in the printed statement.

## What I used tools for

Built with an AI coding assistant (Claude, through the Pickle assistant) in a pair-programming loop, under my direction: I set the scope and the four-tap entry, chose the hash chain over a plain log, wrote and cut the entry fields, decided what the verification output must say, and reviewed every screen. The SHA-256 implementation, the UI and the browser test suite were written for this project; no template, library or third-party code is included.
