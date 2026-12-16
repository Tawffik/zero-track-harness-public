# The package stage - what a finding is handed over as

**What this is.** The last stage of the chain had no definition: a lane could reach "confirmed" and then meet a blank
page at the moment speed matters. This file defines the artefact that stage produces - the package - and nothing
else. It is short on purpose; a stage definition nobody reads is the same as no definition.

**Where it sits.** The programme `LIFECYCLE.md` files name six stages - inventory, object map, hypothesis, test with
control, verify, and a sixth that those files call *report*. The package is what that sixth stage produces, and it is
called a package here so that nobody confuses it with the submission: the submission is his, and it is written by a
person for a programme's triager. This file stops one step before that.

---

## 1. What must exist before anything is called confirmed

Five artefacts. If one is missing the finding is not confirmed, whatever the run said.

1. **The request.** The exact request that produced the behaviour: method, URL, headers that matter, body. As sent,
   not as reconstructed from memory.
2. **The response.** The exact response, including status, the headers that carry the claim, and the body.
3. **The control that behaved.** A request of the same shape against the same object, or the same request against a
   second object, whose response was *not* the claimed behaviour. This is what separates a defect from a page that
   always looks like that.
4. **The falsifier that did not fire.** The test that would have made the claim wrong, run, with its negative result
   kept. "I did not try the thing that would disprove it" is not a confirmation; it is a hypothesis with a request
   attached.
5. **The identity each request was made as.** Which account, which key, which session, and which tenant or owner it
   belonged to - for the proof and for the control. A cross-tenant claim whose two identities are not recorded is two
   requests, not a finding.

## 2. What the package carries beyond that

- **Reproduction from a clean session.** The steps from a fresh login or a fresh key, in order, with the command or
  the click that starts it. A reproduction that depends on state the run happened to hold is not a reproduction.
- **The affected object and who owns it.** The record, tenant, account, webhook, order, file - named by its identifier
  as the system names it, and the owner it belongs to. "The API" is not an object.
- **The impact in the programme's own vocabulary.** The classes the programme itself uses, quoted from its page, not
  a CVSS word or a house term. If the programme has no word for it, the package says so and describes the effect in
  the programme's language.
- **What the fix would have to change.** One or two sentences naming the missing check or the wrong comparison, with
  the evidence that it is missing - not a patch, and not a design.

## 3. The rule that matters most

**Every claim in the package traces to an artefact that is in the package.** Every sentence names the file behind it -
the request, the response, the control, the falsifier, the identity record. No sentence without a file behind it.

If a claim cannot be backed, it is written as an open question rather than a finding, in a section of its own, in the
same words a person would use to ask it. An open question costs a triager nothing; an unbacked sentence costs the
report its credibility and the estate its next report.

## 4. What the package deliberately does not do

- **It does not pick a severity.** Severity is read by the person submitting, against the programme's table, and a
  lane that guesses it puts a number in front of a triager that nobody can defend.
- **It does not write the submission prose.** No CVSS vector, no title in the programme's style, no "steps to
  reproduce" formatted for a portal. That prose is written by him, for a person, and it is his voice.
- **It does not talk to the programme.** No email, no form, no comment, no disclosure. He submits; we package.

## 5. Where the shape differs by target, and where it does not

The five artefacts and the tracing rule do not change. What changes is where the control and the identities come from,
and that difference should be written into the package's own header rather than averaged away:

- **A webhook or delivery surface (Hookdeck tonight).** The control is a second endpoint that received the same event
  and behaved, and the identities are the tenant and the key that owned each endpoint. Reproduction needs the event
  identifier and the delivery timestamps, because a delivery defect that cannot be replayed to the same event is a
  story about one delivery. Keep the receiver's own log as an artefact; it is the only record that the event arrived.
- **A multi-surface programme with account signup (iFood tomorrow).** The control is the same request made as the
  other account, and the identities are two sessions with the account records that show which tenant each belonged to.
  Reproduction starts from a clean session per account, because a claim about what one account can see is worthless if
  the session was warm. The programme's own classes and its "any domain not listed is out of scope" rule go in the
  impact section verbatim, since its triager reads in those terms.

## 6. The handover

A package is a directory, `programmes/<slug>/findings/<id>/PACKAGE/`, holding the artefacts numbered above and a
`PACKAGE.md` that is nothing but an index: one line per artefact, its file, and the claim it backs. If `PACKAGE.md`
carries a sentence that is not an index entry, that sentence is a claim and needs a file.

The stage is done when a reader who was not on the run can open the directory and check every sentence without asking
anyone a question. That is the same test as a cold reader's entry, applied to one finding.
