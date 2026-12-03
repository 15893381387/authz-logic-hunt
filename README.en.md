# authz-logic-hunt

> A generative reasoning model for access-control and business-logic bugs. Not a checklist of endpoints — a way to derive where the bug must be.

[中文说明](README.md) · [Cases](references/45-cases-own.md) · [Checklist](assets/checklist-40min.md)

---

## Why another authz skill

Checklists expire. Every patch removes one line, and new systems bring new shapes not on any list.

This repo is built on three judgments:

1. **Authorization is a relation to be proven, not a claim to be trusted.** Each request answers: why you, on this object, for this action, in this context. If any of the four dimensions is not evaluated — or its value comes from the client — there is a bug.
2. **Only six missing dimensions show up** (identity not parsed / object not bound to owner / visibility decided by client / token issued before authorization / action not role-checked / state not consumed). After 17 real cases, the fast move on a new target is to identify which dimension is missing, not to walk 100 checklist items.
3. **Channels are not isomorphic.** The same object is usually guarded by different code on list / detail / export / download / print / preview / async. Test object × channel, not endpoint by endpoint.

## Layout

```text
SKILL.md              the model: layer check → object graph → missing dimension → falsification → escalation
references/00-model.md        the four-tuple, A1–A7 binding points, annotation protocol
references/05-principles.md   eight root causes: mechanism, code shape, why developers write it
references/10-matrix.md       object × channel matrix (7 read / 6 write)
references/20-logic.md        invariants, seven breaks, auth state machines
references/30-probes.md       probe catalog
references/40-cases-cn.md     public cases grouped by mechanism
references/45-cases-own.md    six dimensions × 12 sanitized cases
references/50-dead-ends.md    techniques that no longer pay off
references/60-scoring.md      ranking, four-cell falsification, evidence, severity
references/70-edu-playbook.md onboarding order for university / enterprise targets
references/80-tooling.md      single-variable tampering, protocol pitfalls, evidence layout
assets/checklist-40min.md     40-minute onboarding card
examples/                     three worked derivations (mechanism level, no real target)
```

## Usage as an Agent Skill

```bash
git clone https://github.com/15893381387/authz-logic-hunt.git ~/.claude/skills/authz-logic-hunt
```

No dependencies, no build step, no network calls. Claude Code discovers `~/.claude/skills/*/SKILL.md` automatically; for other agents (Codex, Cursor, custom harnesses) pass the repo path or copy it to `.agents/skills/authz-logic-hunt/`.

If you download a ZIP instead of cloning, rename the extracted folder to `authz-logic-hunt` so the directory matches the frontmatter name.

For human use: read `SKILL.md`, run the 40-minute SOP in §11, open a reference only when needed (progressive disclosure).

## Scope

Authorized testing only. No mass writes against production, no account-lockout brute force, no supply-chain or internal-network testing. Keep evidence minimal: ≤5 records, structure only.

## License

CC BY-NC 4.0 — free for learning and non-commercial research with attribution. See [LICENSE](LICENSE).
