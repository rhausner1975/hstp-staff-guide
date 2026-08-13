# Dev Practices & Architecture — Idea Capture Session

**Date:** 2026-08-13
**Context:** Voice session (Ryan driving, dictating). Goal: capture ideas about how we
code in the business — development workflow, code structure for future growth
(adding/changing modules), and preventing changes in one area from silently breaking
("overriding") other parts of the system.

Raw ideas are captured as they come; organized into themes as the session progresses.
Nothing here is final — this is an inbox for later refinement.

---

## The application ecosystem (current + planned)

Separate applications that at some point need to work together:

- Idea Inbox (the changelog)
- Ops Lens
- Secret Registry
- Development modules
- Launch Dashboard
- Employee section
- QuickBooks MCP
- **Planned: Snow plowing app** (feature-rich, see below)

Core concern: changing one thing must not break something else.

---

## Theme 1: The "Black Box" architecture

Ryan's proven method from earlier development days, to be revived as the standard:

- A **black box** is a piece of code that runs purely on defined **inputs** and
  produces defined **outputs**. Required inputs are enforced — missing inputs mean
  it doesn't run.
- Black boxes provide **services**: database lookups/writes, file writing, payment
  gateways, QuickBooks invoicing, Twilio SMS, Google Maps routing/scheduling, etc.
- Multiple modules can call the same black box.

### Bidirectional dependency registry (the "breadcrumbs")

- Each **black box keeps a list of which modules it serves**.
- Each **module keeps a list of which black boxes it calls**.
- Change a black box → the registry tells you exactly which modules are affected and
  must be re-checked.
- Change a module → check its black-box list to confirm the interactions still work.
- Distinction Ryan drew:
  - **Additive change** to a black box (extra functionality) → existing modules
    unaffected, no module rework needed.
  - **Behavioral change** to how a black box works → must go back to every module it
    serves and verify/adjust.

---

## Theme 2: Snow plowing app — core + feature architecture

- Build as a **core** with a **feature set around it**.
- Each feature *appears* to the user as part of one app, but is really a
  **standalone part** interacting with the rest through **one common interface**.
- The common interface is backed by service black boxes:
  - Database reads/writes
  - QuickBooks → create invoices
  - Twilio → outbound text messages
  - Google Maps → route planning & scheduling
- Planned features (v1 basic, then grow):
  - Clients view service history: when we plowed, what time, pictures, comments
  - Clients request future service
  - Service requests integrate with Google Maps + notifications to operators in the
    field, with **automatic route generation**
  - **Multi-provider** app (needs clarification — see open questions)
- Launch v1 with basic functionality; every later addition must not break what exists.
  The core-services + feature-module + registry structure is the mechanism for that.

---

## Theme 3: Agent-ready development (the agent factory)

Goal: the agent factory can independently run/build features without agents stepping
on each other's toes.

- **File check-out registry:** agents check out files they're working on, everyone
  else can see they're claimed, and they check back in when done.
- **Written coordination over context memory:** get away from one master prompt that
  runs an entire build. Never rely on context-window memory.
- **Mockup-first pipeline:**
  1. Specialist agents produce **mockups**.
  2. Ryan (or other users) **approve** the mockup.
  3. Approved mockup is broken down into core functionalities + modules.
  4. That breakdown becomes the **prompt guide** — the definition of *what completed
     looks like*. You can always compare progress against what the mockup says the
     result should produce.
- **Handoff files:** findings, clarifications, errors get documented; any new agent
  session reads the next-build definition + handoffs and focuses only on its piece.
- **Guiding principle:** teamwork like large teams building jumbo jets — no individual
  holds the whole picture, but the structure in place lets the whole get built.

---

## Analysis notes (Claude)

Industry names for what Ryan described (useful for later reference/search):

- Black boxes with enforced inputs/outputs = **contract-based services** /
  **hexagonal architecture (ports & adapters)**. The service layer wrapping
  QuickBooks/Twilio/Maps = **adapter layer** — swap a provider without touching
  features.
- Core + standalone features behind one interface = **modular monolith / plugin
  architecture**.
- Additive vs. behavioral change = **backward-compatible vs. breaking change**;
  handled formally with **contract versioning** (features pin the contract version
  they use).
- The registry idea can be strengthened: instead of only *lists* (which humans/agents
  forget to update), each module declares its dependencies in a **manifest file**,
  and each black box ships **contract tests** — automated checks each consumer runs
  against the service. Change a black box → run all consumers' contract tests →
  the "does this break anyone" question is answered by CI, not memory.
- Feature-to-feature chains (service request → operator notification → route
  regeneration) shouldn't call each other directly — that recreates the tangle.
  Consider an **event** mechanism: a feature announces "service requested," other
  features subscribe. Features stay standalone.
- Mockup → approved spec → module briefs = **spec-driven development**; the approved
  mockup as "definition of done" is a strong fit for agent workflows.

## Open questions (asked, awaiting answers)

1. **Multi-provider** — multiple snow-plowing *companies* using the app (true
   multi-tenant SaaS), or multiple *operators/crews* within Vision9? Changes the
   architecture significantly and is very hard to retrofit.
2. **Where do black boxes live?** One shared services layer used by ALL business
   apps (Ops Lens, snowplow app, etc. — the integration dream), or per-app copies?
   Shared = one place to fix things, but bigger blast radius per change.
3. "**Dog factory**" (voice transcription) — confirm this means the **agent
   factory**.
4. Snowplow app platform: native mobile, web app, or both? Existing stack
   preferences?

---

## Raw capture log

- Session opened.
- Chunk 1 (voice): ecosystem inventory; black-box method history; bidirectional
  dependency registry; snowplow app core+features vision; service black boxes
  (DB, QuickBooks, Twilio, Google Maps); multi-provider requirement; agent factory
  with file check-out registry; mockup-first pipeline; prompt guide as definition of
  done; handoff files; jumbo-jet teamwork principle. (Organized into themes above.)

---

## Action items / candidates for V9 Idea Inbox

- (holding until ideas firm up — likely: "Adopt black-box/contract service
  architecture standard", "Agent factory file check-out registry", "Mockup-first
  build pipeline")
