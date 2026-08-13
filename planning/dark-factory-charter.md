# The Dark Factory — Foundation Charter (Draft v0.1)

**Owner:** Robert Hausner (Vision9)
**Drafted:** 2026-08-13, from the voice planning session
(`planning/2026-08-13-dev-practices-session.md` holds the raw capture).
**Status:** DRAFT — for Robert to tear apart. Nothing here is committed-to until he
says so.

---

## 1. Mission

> "The Dark Factory is what is going to be the foundation of who we are."

The Dark Factory is Vision9's autonomous software development capability: a
structured system of AI agents, processes, and registries that designs, builds,
verifies, and ships the software the business runs on — operable by one person.
Like lights-out manufacturing, the floor runs without humans on it; the human sets
direction and approves at gates.

**Why it matters:** Vision9 is a ~2.5-person business (Robert = the entire dev
team; Amber = admin). The factory is how a one-man team builds and maintains a
software ecosystem that would normally take a department.

---

## 2. The layered business model

| Layer | What it is | Components |
|---|---|---|
| **4. Products** | Customer-facing apps | Snowplow app (planned), HSTP, Solar tools |
| **3. Business management** | Running the business | Ops Lens, Secret Registry, Launch Dashboard, Idea Inbox/Changelog |
| **2. Admin** | Financial/operational work | QuickBooks (MCP/gateway), Zoho ERP, timesheets, work orders, quoting app |
| **1. Foundation — THE DARK FACTORY** | Builds and maintains everything above | Agent orchestration, registries, pipelines, GX10 runtime |

**The escalation loop (the engine of growth):** any agent (or human) hitting a
non-standard request doesn't improvise — it escalates to the factory. The factory
analyzes; if the novelty will recur, it plans and builds a permanent capability.
The business notices what it can't do and teaches itself to do it.

**Intake:** the Idea Inbox is the factory's single front door. Humans and agents
both file into it, color-coded by origin. Triage decides: one-off, build candidate,
or drop.

**Long-range:** the factory grows out *departments* one at a time — product
development first (CAD/CAM, drafting, DXF cut patterns to the plasma cutter, 3D
printing), later shipping, marketing, production floor management, employee
support, health & safety, HR.

---

## 3. Architecture rules (how we code)

These apply to everything the factory builds.

1. **Black boxes (contract-based services).** Every shared capability — database
   access, QuickBooks invoicing, Twilio SMS, Google Maps routing, file storage,
   payments, the AI model gateway itself — is a black box: defined required inputs,
   defined outputs, internals invisible to callers.
2. **One calling convention.** Every black box is an HTTPS + JSON API with a shared
   auth scheme, no matter where it physically runs. Location is architectural, not
   physical: GX10, cloud, anywhere — logically connected.
3. **Bidirectional dependency registry.** Each module declares the black boxes it
   calls (a manifest file living with its code); the registry derives which modules
   each black box serves. Change anything → the registry names the blast radius.
4. **Contract tests over memory.** Each black box ships automated tests asserting
   "these inputs → these outputs." Changing a service runs all its consumers'
   contract tests. Additive (backward-compatible) changes pass untouched; breaking
   changes bump the contract version and light up every affected module.
5. **Features are plugins around a core.** Apps are a small core plus standalone
   feature modules that interact only through the common service interface. To the
   user it's one app; to the factory each feature is independently buildable and
   replaceable.
6. **Features don't call features.** Cross-feature chains (service requested →
   notify operator → regenerate route) go through events: a feature announces,
   others subscribe. No tangles.
7. **Failure isolation.** One service failing must never take the rest down.
   Health checks on every service; callers degrade gracefully.
8. **Split by business capability, not code size.** Invoicing, messaging, routing —
   a modest number of meaningful services. Every network hop is a cost.

---

## 4. The factory process (proven, to be standardized)

The Vision9-Control v2.1 build (BUILDLOG.md in that repo, 2026-08-09) already ran
this pipeline end to end. Standardize it:

1. **Build brief** — written spec of the job, invariants, guardrails.
2. **Mockup first** — a specialist agent produces a mockup; an independent checker
   (fresh context, ignores the builder's claims) verifies it against the brief.
3. **STOP-AND-SHOW gate** — Robert approves; his edits amend the mockup; the
   approved mockup becomes the build specification ("what does completed look
   like"). No reliance on context memory — progress is always checkable against
   the mockup.
4. **Sliced build** — programmer agents build in slices; each slice committed.
5. **Independent check** — a fresh-context checker executes and verifies
   everything itself (the v2.1 build: 31/31).
6. **Append-only BUILDLOG** — auditable from outside the session.
7. **Close the loop** — idea marked done, changelog entry mirrored, Launch
   Dashboard tile updated, conventions doc copied into new repos.

**Agent coordination rules:**
- **File check-out registry** — agents claim files, visibly, and release on done.
- **Handoff files** — findings, clarifications, errors written down; any fresh
  agent reads the spec + handoffs and works only its slice.
- **Jumbo-jet principle** — no individual agent holds the whole picture; the
  structure lets the whole get built.

**Approval gates (two, deliberately):**
- Gate A — *build / don't build* (cheap, early, before real tokens are spent).
- Gate B — *mockup approval* (the spec gate, already proven).
How gates surface to Robert (dashboard queue, phone notification) = part of the
visualization workstream.

---

## 5. Runtime: where the factory lives

- **The GX10 is the brains.** On 24/7. Long-running agent jobs are kicked off to
  the GX10, which owns and manages them. The laptop (and phone) are control
  surfaces — they start things and disconnect; nothing critical dies when they
  sleep. The laptop may still run local work that *spins off* jobs to the GX10.
- **The factory's process memory moves out of the laptop.** Build briefs,
  handoffs, invariants currently in `V9 Daily Ops\handoffs` (laptop-only) must
  live where always-on sessions can reach them (repo(s) and/or the GX10).
- **Auth (verified against docs, Aug 2026):** Robert's interactive sessions ride
  the Claude subscription; autonomous/headless factory agents run on an API key
  (`ANTHROPIC_API_KEY`) — required for Agent-SDK-built orchestrators, no weekly
  caps, scales to parallel agents. Both coexist on the GX10. Headless use bills
  separately from the subscription allowance (agent-credit pool or
  pay-as-you-go) since June 2026.
- **Multi-model gateway.** One black box in front of Anthropic, OpenAI, Moonshot,
  Grok, and local models. **Tier policy:** high-end models for planning/thinking
  agents; cheap or **local GX10 models** for mechanical work (refactors, GUI
  layout from instructions). Slower local token rates are acceptable — the GX10 is
  already paid for.

---

## 6. Near-term workstreams (the actual to-do list)

Priority order per Robert (2026-08-13):

1. **Visualization — FRONT of the list.** Live factory floor view: what is *being*
   done (running agents, on what, since when), not just what *was* done; approval
   queue; app registry status. **Starting point exists:** the Dev-Blueprint repo
   ("AppArchitect", Apr 2026) already has architecture flow diagrams,
   dependency nodes/edges, GitHub deep-scan import, and 7-phase master-prompt
   export. Evaluate reviving it / merging into the Launch Dashboard.
2. **Migrate the factory to the GX10.** Move orchestration + process memory off
   the laptop; define how jobs are kicked off remotely; figure out session
   management (subscription for interactive, API key for autonomous).
3. **API budgeting.** Set up API-key billing, budget caps, and spend monitoring —
   surfaced in Ops Lens / the dashboard.
4. **Local models on the GX10.** Determine which models the GX10 can serve and
   wire them into the model gateway for the mechanical tier.
5. **GX10 optimization** (already planned): firmware update + throughput tuning.
6. Then: snowplow app v1 (web-based, multi-tenant from day one — providers with
   multiple drivers each) as the first product built fully *by* the factory
   process on the new foundation.

---

## 7. Open questions

- Approval surfacing: dashboard queue vs. push notification vs. both? (Feeds the
  visualization design.)
- Which repo becomes the factory's home (process docs, registries, conventions)?
  Candidates: a new `dark-factory` repo, or v9-docs.
- Contract-test tooling and manifest format (keep dead simple — one-person team).
- **Cloud-reachability rule (new, from 2026-08-13 diagnosis):** cloud Claude
  sandboxes cannot reach non-443 HTTPS ports (proxy limitation) and may block
  ts.net hosts even on 443. The GX10 was fine; the sandbox was the blocker. Any
  black box that cloud agents must call needs a **standard-443 endpoint on a
  vision9.biz hostname** (e.g. Cloudflare tunnel in front of the GX10). Applies
  first to the Idea Inbox ingest API — until then, ideas from cloud sessions get
  recorded in-repo and filed from a tailnet-connected session. The visualization
  priority idea still needs to be filed this way.
