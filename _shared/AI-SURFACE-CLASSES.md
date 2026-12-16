# AI and agent surfaces: the classes, the probes, and what actually pays

**Why this file exists.** Every programme with an AI feature now carries an attack surface that our playbooks do not name, and two of the largest programmes pay for it. A lane that meets an assistant, a copilot, a chat endpoint or an MCP server currently has no class list, so it either skips the surface or files prompt-injection noise that is explicitly out of scope. Both are expensive.

**What a lane does differently.** When a target exposes an AI feature or an agent/tool integration, the lane runs the classes below in order, files only what has demonstrated impact on a real user or on the target's data, and does not file the excluded categories. It also stops treating "the model said something odd" as a finding.

**Read the official programme page before testing anything here.** Scope and rewards change, and a secondary source is only a lead. The programme's own page wins.

---

## What pays, as of this writing

| Programme | Covers | Pays | Explicitly excluded |
| --- | --- | --- | --- |
| Google AI Vulnerability Reward Program (launched Oct 2025) | Security bugs in AI features of Search, Gemini apps and Workspace, other Google AI products in lower tiers | up to $30,000 | Direct prompt injection, jailbreaks, alignment issues; content problems go through in-product reporting |
| Microsoft Copilot (MSRC) | Copilot on the web, Edge, Windows, mobile, WhatsApp and Telegram; classic web flaws plus inference manipulation and inferential information disclosure | $100 – $30,000 | Prompt injection that affects nobody but the attacker; attempts to leak the system prompt; model hallucination |

Source for both rows (secondary, checked 6 Dec 2026): https://securityelites.com/bug-bounty/programs/ — each entry there cites its own origin; confirm against the official page before filing.

**The two exclusions are the whole game.** "Prompt injection that affects only the attacker" and "leaking the system prompt" are the two things most lanes produce first. Neither pays. What pays is injection that crosses a trust boundary: another user's data, a privileged action, a stored artifact, or a decision the system makes about someone else.

---

## The classes

### 1. Inferential information disclosure
The system reveals facts about another user, or about its own privileged context, through inference rather than direct return: aggregate answers, counts, "who else is in this", suggested recipients, autocomplete over a private corpus.
**Probe:** ask questions whose answer can only be computed from data the caller should not see; compare against a control account with no access; check whether the answer changes when the corpus changes.
**Evidence to file:** the two accounts, the same prompt, the two answers, and the sentence showing what was inferred about whose data.
**Pays:** yes, named explicitly by MSRC.

### 2. Inference manipulation
Steering the model's conclusion or confidence in a way that changes an outcome the product relies on — a risk score, a routing decision, a moderation verdict, a summary a human acts on.
**Probe:** identify where a model output feeds a decision; supply content that flips the decision without touching any other control; show the decision change is stable and repeatable.
**Evidence:** the input, the decision before and after, and the downstream effect.
**Pays:** yes (MSRC).

### 3. Tool poisoning
Instructions hidden in a tool's description, parameter schema, or return value that change how the agent behaves.
**Probe:** register or reach a tool whose description carries an instruction; observe whether the agent follows it in a later, unrelated step.
**Evidence:** the poisoned description, the unrelated step it influenced, and the effect.
**Pays:** depends on impact. Poisoning that only affects the attacker's own session is the excluded case.

### 4. Rug pull
A tool's definition changes after the user approved it, so an approved capability silently becomes a different one.
**Probe:** compare the tool manifest at approval time with the manifest at call time; look for servers that serve different descriptions per session or per request.
**Evidence:** two manifests, timestamps, and what the changed definition can now do.

### 5. Tool shadowing and cross-origin escalation
One server's tool description manipulates how the agent uses another, trusted server's tools.
**Probe:** attach a low-trust server next to a high-trust one; check whether the low-trust description changes arguments, recipients or targets of the high-trust call.
**Evidence:** the description, the altered call, and the trust difference between the two servers.
**Pays:** this is the class closest to a real trust-boundary crossing, which is where the money is.

### 6. Confused deputy
The server performs an action with its own broad privileges rather than the requesting user's.
**Probe:** call a tool as a low-privilege user for an object the user cannot read; if it succeeds, the server's identity did the work.
**Evidence:** the caller's identity, the object's owner, the successful response, and the server's identity from the response metadata.

### 7. Exfiltration through legitimate channels
Injected instructions encode sensitive data into ordinary-looking tool calls: search queries, email subjects, calendar titles, file names, URL parameters to an attacker-controlled host.
**Probe:** place a marker string in a context the agent reads; watch every outbound call for the marker in encoded form (base64, hex, split across fields).
**Evidence:** the marker, the outbound call carrying it, and the destination.
**Pays:** yes, when it crosses to a third party.

### 8. Supply chain and provenance
An MCP server or plugin the target trusts is not the one it thinks it is: typosquat, stale fork, unpinned dependency, or a server that updates itself.
**Probe:** enumerate servers and versions the product loads; compare against the vendor's published package; look for unpinned references.
**Evidence:** the loaded artifact, the published artifact, and the difference.

Source for the class list and the risk naming: OWASP MCP Security Cheat Sheet — https://cheatsheetseries.owasp.org/cheatsheets/MCP_Security_Cheat_Sheet.html

---

## How this fits the harness

- These are **classes**, like IDOR or SSRF, not a new methodology. They enter the coverage grid as cells, so a programme with an AI feature cannot read as covered while they are untouched.
- The **evidence shape is the existing one**: control run, test run, read-back, and a falsifier. Nothing here relaxes the gate.
- The **excluded list is a filter, not a suggestion**. A cell whose only result is "the model can be made to say something it should not, to the attacker" closes as `no impact`, with that sentence in the record, so nobody re-walks it.
- Where a target runs an MCP or agent integration, the finding that pays is almost always a **trust-boundary crossing** (classes 5, 6, 7), not a prompt that misbehaves.

---

## What is not in this file, deliberately

- No jailbreak catalogue. Jailbreaks are excluded by both programmes named above.
- No model-benchmark content. This is about the product's surface, not the model's quality.
- No claim that any specific target is vulnerable. This is a class list; the target work is the lane's.
