# Dev Practices & Architecture — Idea Capture Session

**Date:** 2026-08-13
**Context:** Voice session (Robert driving, dictating). Goal: capture ideas about how we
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

Robert's proven method from earlier development days, to be revived as the standard:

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
- Distinction Robert drew:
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
  2. Robert (or other users) **approve** the mockup.
  3. Approved mockup is broken down into core functionalities + modules.
  4. That breakdown becomes the **prompt guide** — the definition of *what completed
     looks like*. You can always compare progress against what the mockup says the
     result should produce.
- **Handoff files:** findings, clarifications, errors get documented; any new agent
  session reads the next-build definition + handoffs and focuses only on its piece.
- **Guiding principle:** teamwork like large teams building jumbo jets — no individual
  holds the whole picture, but the structure in place lets the whole get built.

---

## Theme 4: The multilayered business (THE main focus)

> "The Dark Factory is what is going to be the foundation of who we are."

(Transcription note: rendered variously as "dog factory" / "dark factory" — going with
**Dark Factory**, consistent with lights-out manufacturing: a factory that runs
without humans on the floor. Standing instruction from Robert: when transcription is
ambiguous, go with what makes contextual sense, not literal sense.)

The business runs as a **multilayered environment**:

1. **Foundation layer — the Dark Factory**: does the programming/building.
2. **Admin layer**: QuickBooks, the ERP, timesheets, project & work order management,
   the quoting app — the financial/operational agents.
3. **Business management layer**: Ops Lens, Secret Registry, Launch Dashboard,
   Idea Inbox / changelog.
4. (Product layer: customer-facing apps like the snowplow app sit on top.)

### The escalation loop (key mechanism)

- An admin agent doing routine work (entering invoices, creating estimates, adding
  bills) hits a request that is **non-standard** — an estimate unlike anything before.
- Instead of improvising, it **calls the Dark Factory** to start a planning session
  on how to resolve it.
- Same for non-standard **human** requests: analyze first; if it's going to be
  something *common*, don't handle it as a one-off — have the Dark Factory figure it
  out and build the repeatable solution.
- Net effect: the business notices novelty, routes it to the factory, and the factory
  turns novelty into standard capability.

### Distributed, architectural not physical

- Black boxes / services are located **architecturally, not physically**: some run on
  the GX10, some on different cloud providers — **logically connected, not physically
  connected**.
- **Failure isolation is a hard requirement**: if one service fails, it must not take
  everything else down. (This is where contract tests + health checks matter.)

### Multi-model, multi-provider AI

- The Dark Factory must use **digital assistants from multiple providers**:
  Anthropic, OpenAI, Moonshot (Kimi K3), Grok, and **local AIs**.
- **Route by need / hierarchy**:
  - High-end models → thinking, analyzing, **planning agents**.
  - Cheaper/lighter models → mechanical work: refactoring, GUI work, workflow layout
    from explicit instructions.

---

## Answers to round-1 questions

1. **Multi-provider = yes, true multi-tenant** — multiple snow-plowing providers, and
   each provider has multiple drivers.
2. **Black boxes live distributed** — architectural placement, not physical (GX10 +
   cloud providers, logically connected). Contract tests are what make this safe.
3. **Dark Factory** confirmed (contextual reading).
4. **Snowplow app: web-based** — internet coverage is fine everywhere, easiest
   go-to-market, easiest versioning. (Also: not the current focus — the focus is the
   business foundation.)

---

## Analysis notes (Claude)

Industry names for what Robert described (useful for later reference/search):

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

## Analysis notes round 2 (Claude)

- Distributed services with logical (not physical) connection = **service-oriented
  architecture**. Failure isolation = **bulkheads / graceful degradation**. To make
  "architectural not physical" real, every black box needs the **same calling
  convention** (e.g., HTTPS + JSON + shared auth), and there needs to be a **service
  registry**: what services exist, their contract version, where each currently runs,
  and whether it's healthy. That registry is also where the "which modules does this
  serve" breadcrumbs live.
- **Distributed-systems tax warning:** every network hop adds latency and new failure
  modes. Keep the *number* of services modest — split by business capability
  (invoicing, messaging, routing), not by code size.
- The **escalation loop needs a front door**: the Idea Inbox is already almost
  exactly this — an intake queue for "something new came up." Agent-detected novelty
  and human ideas could flow into the same intake, get triaged, and become Dark
  Factory planning sessions. One pipeline instead of two.
- The escalation loop also needs **human approval gates**: an admin agent should not
  be able to autonomously commission the factory to build something with real cost.
  Mockup approval already exists in the pipeline; likely also need an earlier
  "should we even build this?" approval.
- Multi-model routing = **model gateway** pattern (one API in front of Anthropic /
  OpenAI / Moonshot / Grok / local models, e.g. LiteLLM-style), with a **model tier
  policy**: planner tier, builder tier, mechanical tier. The gateway itself is just
  another black box.

## Open questions — round 2 (awaiting answers)

1. **Approval gates:** when an admin agent escalates to the Dark Factory and the
   factory proposes building something, where/how does Robert approve? (Launch
   Dashboard? Phone notification? Only at mockup stage, or earlier at
   "build/don't-build"?)
2. **Idea Inbox as the factory's intake queue:** should agent-escalated novel
   requests and human ideas flow into the *same* Idea Inbox pipeline, triaged
   together?
3. **Current Dark Factory state:** what exists today on the GX10 vs. greenfield —
   is this session defining v1, or restructuring something already running?
4. **Standard calling convention:** agree that every black box is an HTTPS + JSON
   API with one shared auth scheme, no matter where it runs?

---

## Answers to round-2 questions + chunk 3 (transcription cleaned contextually)

1. **Approval/visualization — open problem, and a named workstream.** How approvals
   surface is still to be figured out. This is exactly why the Launch Dashboard
   exists (registry of all apps being built). Part of the Dark Factory build is a
   **live visualization layer**: not just what *has been* done, but what *is being
   done* right now.
2. **Idea Inbox = factory intake: approved.** Use it as the starting point and
   expand/build it out as needed. Both **humans and agents** enter ideas; entries are
   **color-coded by origin** so it's quickly visible what must move forward.
3. **Current state:** the Dark Factory *concept* is well established and mainly runs
   on **Robert's laptop** today — but the laptop turns on and off (especially when
   traveling) and **cannot be the brains of the operation**. It must move to the
   **GX10**, which is on 24/7.
   - Laptop can still run things locally and *spin off* work — but **long-running
     agent jobs get kicked off to the GX10, which manages them**.
   - **To figure out:** how the GX10 setup works — can it use the Claude
     *subscription* license, or does it connect via *API* directly?

### The department vision (long-range)

Use the Dark Factory to grow out **departments** of the business, each a set of
digital assistants + tooling:

- **Product development**: assistants that help draft and develop new products —
  access the **CAD/CAM program**, design parts, generate **DXF / cut patterns for the
  plasma cutter**, later drive **3D printers** for printed parts. Departments:
  CAD/CAM, drafting, development.
- Later: **shipping, marketing, production floor management, employee support,
  health & safety, human resources.**

The Dark Factory is the thing that *builds* each department as it's needed.

---

## Researched during session: GX10 auth — subscription vs. API

Verified against current Claude Code / Anthropic docs (2026-08):

- **Both work on a headless box, and can coexist.** Interactive Claude Code sessions
  on the GX10 can use the **subscription** login (`/login`, or `claude setup-token`
  for a long-lived OAuth token). Headless/automated runs use an **API key** via
  `ANTHROPIC_API_KEY`; when both are set, the API key wins for that process.
- **Billing change (June 2026):** headless/automation use no longer draws on the
  standard subscription allowance — it bills against a separate monthly agent-credit
  pool ($100–$200/mo on Max tiers) at API token rates, or directly against an API
  key pay-as-you-go.
- **Claude Agent SDK (custom-built agents, e.g. a factory orchestrator): API key
  only.** Subscription auth is not permitted for SDK-built agents.
- **Practical rule for the Dark Factory:** subscription = Robert's interactive
  sessions; **API key = the factory's 24/7 agents** (no weekly caps, predictable,
  scales to many parallel agents). Budget alerting on the API key becomes part of
  the Ops Lens / dashboard story.
- Docs: code.claude.com/docs/en/authentication, /headless, /agent-sdk/overview.

---

## Chunk 4: Team reality, GX10 workstreams, and what Claude found

### Team context

- Robert is effectively a **one-man development team** in a ~2.5-person business;
  Amber handles admin. This will be a lot to comprehend, but Robert wants to push
  himself. (Implication for the factory: it must be operable by one person —
  approvals, dashboards, and processes sized for a team of one plus agents.)

### Named workstreams (Robert)

1. **API-key budgeting** — figure out how API usage billing works and set up
   budgeting/monitoring for factory agents.
2. **Local models on the GX10** — determine which models can run locally to provide
   services, so money is spent wisely on high-end models while the majority of basic
   work runs on hardware already owned. Slower token rates are acceptable.
3. **GX10 optimization** — already being planned: firmware update + optimization to
   improve token throughput.
4. **Visualization floats to the FRONT of the to-do list.**

### Access audit — what this cloud session could and couldn't reach

Robert asked: can you see the Dark Factory work, or do you need the laptop?
Answer: **partially visible via GitHub; the process artifacts live on the laptop.**

- **22 GitHub repos** found under rhausner1975, including: Vision9-Control,
  Dev-Blueprint, Launch-Dashboard, Inbox-changelog-V9s, opslens, qbo-mcp-server-v9,
  qbo-gateway, v9-hmi-standard, v9-docs, v9-timesheet-app, vision9-quote-app,
  Snowplow-Tracking, Fabtech-Tracker, and more.
- **Vision9-Control's BUILDLOG.md is proof the factory process already works**:
  build brief → orchestrator (Claude) → Programmer subagent builds mockup →
  independent Checker verifies in fresh context → STOP-AND-SHOW gate → Robert
  approves → approved mockup becomes the Phase-2 spec → sliced build → independent
  check (31/31) → idea #822 closed + changelog #304 mirrored to GX10 + Launch
  Dashboard tile #10 created. That IS the Dark Factory pipeline, already run once,
  end to end.
- **BUT:** build briefs, handoffs, invariants live in `V9 Daily Ops\handoffs` on the
  **laptop only** — not in any repo. Cloud sessions can't see the factory's process
  memory. → Confirms Robert's point: the always-on GX10 (plus pushed repos) must
  hold the factory's brain, not the laptop.
- **ERP to-dos not reachable from cloud**: the zoho_connector is a local-only
  client on Robert's machines. Cloud sessions can't read/reprioritize TDs.
- **Idea Inbox ingest endpoint unreachable — CORRECTED DIAGNOSIS: the block is on
  the cloud-sandbox side, not the GX10.** Robert confirmed via Tailscale that the
  GX10 is online. Diagnostics from the sandbox: (a) the funnel DNS record resolves
  fine; (b) a control test against a known-good public server on port 10000 fails
  with the identical TLS reset; (c) the sandbox proxy's documentation states
  non-443 HTTPS ports are not supported at all; (d) port 443 to the ts.net host is
  separately denied by egress policy (HTTP 403). Conclusion: **cloud Claude
  sessions can never reach the ingest endpoint on port 10000 as currently
  deployed.** The visualization priority idea is recorded here instead and must be
  filed from a tailnet-connected session.
  - **Architectural implication (goes in the charter):** for services that cloud
    agents must reach, the ts.net funnel on port 10000 is the wrong front door.
    Robust fix: expose the ingest API on **standard port 443 under a vision9.biz
    hostname** (e.g. Cloudflare tunnel or similar) — normal HTTPS passes cloud
    sandbox proxies; odd ports and ts.net hosts don't.

### KEY FINDING — Dev-Blueprint is a prototype of the visualization/registry tool

The **Dev-Blueprint** repo (April 2026, built on Replit as "AppArchitect") already
implements much of what this session designed:

- Interactive **architecture flow diagrams** (nodes: page/component/api/database/
  service/auth/store/external/future) — i.e., a visual **black-box + module
  registry** with edges = dependencies.
- **Variable tracking**, sections/roadmap planning, multi-project support.
- **GitHub deep-scan import** — auto-detects architecture from a repo.
- **7-phase Master Prompt Export** — generates a build specification (overview,
  architecture, screen flows, DB schema, security, testing/definition-of-done,
  implementation order). This is the "prompt guide / what does completed look like"
  concept, already coded.
- **Delta export** for change-focused prompts.

Candidate move: revive Dev-Blueprint (or fold its concepts into the Launch
Dashboard) as the **registry + visualization + prompt-guide generator** of the Dark
Factory, adding the *live* layer (what agents are doing right now + approval queue).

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
