# 10: Design lifecycle rules
Status: BUILT 2026-12-06, from the owner's question how the rules let documents drift out of step with reality.

## 1. Write-up

### What went wrong
Read from the repository on 2026-12-06, after the owner reported that everything was printed, assembled and tested:
- The rules covered how a design starts (design before code, a `DESIGNED` status line, a listing in the overview) and nothing after. No rule said when a design is marked built, superseded or retired, so nine superseded or duplicate VerticalBuddy designs and an early scale draft stayed in the tree and looked current.
- Rule 5 keeps status in the open items and the ledger, but design status lines held claims such as "nothing printed" and "not flashed", and the standards check scanned only for test counts, commit hashes and line numbers.
- "The design doc matches what was built" was in the definition of done, but only as prose at the moment a feature finished, so it never fired when a later result arrived.
- "Not printed" claims had no link to the open item that would settle them, so closing the item left the claims in the assembly guide, the BOM and the designs.
- Folder rules said where a file goes and never whether it should still exist. The layout move (design 09) carried every document across unchanged.

### Decisions
1. A design's first `Status:` word is `DESIGNED` (written, not fully built) or `BUILT`. There is no "superseded" state: a superseded or duplicate design is deleted in the commit that lands its replacement, and git history keeps it.
   The same applies to the flow: when a screen design is BUILT, its flowchart is replaced in the design by a link to the user guide, which holds the one current screen flow.
2. The status line carries no test claim. Results go in the ledger or an open item.
3. A claim that something is untested, unprinted or unverified lives in a "Not verified" list that names the open item which would settle it. When the owner reports a result, the open item, the ledger row and every document that carried the claim change in one commit (search for the claim).
4. The definition of done adds: every design the change touches has its status and claims re-read.
5. `scripts/check_standards.py` enforces decisions 1 and 2 (check 6). Decisions 3 and 4 are review rules, because a script cannot tell which sentence is the claim.

### Alternatives rejected
- A `SUPERSEDED` status that keeps old designs in the tree: the old files are exactly what looked current.
- Scanning every document for "not printed": those words are correct inside a Not verified list.

### Risks
The check sees only the status line, so a stale claim in a design's body or in a guide is still caught only by review.

## 5. Steps
1. Mark every design DESIGNED or BUILT, delete the superseded ones, and add the check.
2. Update the standards, the documentation guide, the template and the overview.

## 6. Risks and tests
| Risk | Mitigation |
|---|---|
| A design carries a test claim in its status line | `scripts/check_standards.py` check 6 fails the build |
| A guide keeps a claim after the owner reports a result | Review rule in the documentation guide: search for the claim |
