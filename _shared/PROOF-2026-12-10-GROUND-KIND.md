# ground_kind: the receipt
# before the field existed: 0 of 41 steps in this tree carried an evidence kind. After regenerating temu-2fa: 3 of 41.

# R3 exercised on the real profile, not on a fixture: a word outside the vocabulary
target-methodology: REFUSED - PLAN: step 'The arm: a ticket requested in one session, replayed from another' names ground_kind 'seen it myself' - the vocabulary is closed (response, record, published case, static reading), and a ground that is a mix is recorded at the weakest kind it names
Nothing was written.

# a mixed ground on step 1: response and static reading. The weaker kind must win.
`ground_kind:` static reading (weakest of: response, static reading)

# restored to static reading on all three steps, and regenerated
wrote programmes/temu-2fa/CLASS-FIT.md
steps printing ground_kind: static reading = 3

# the tree check, with the evidence lines above the unchanged summary line
evidence programmes/gitlab/PLAN.md: 0 of 7 step(s) rest on a static reading; 7 carry no ground_kind (response 0, record 0, published case 0, static reading 0)
evidence programmes/shopify/PLAN.md: 0 of 8 step(s) rest on a static reading; 8 carry no ground_kind (response 0, record 0, published case 0, static reading 0)
evidence programmes/superdrug/PLAN.md: 0 of 8 step(s) rest on a static reading; 8 carry no ground_kind (response 0, record 0, published case 0, static reading 0)
evidence programmes/swisscom/PLAN.md: 0 of 8 step(s) rest on a static reading; 8 carry no ground_kind (response 0, record 0, published case 0, static reading 0)
evidence programmes/temu-2fa/PLAN.md: 3 of 3 step(s) rest on a static reading; 0 carry no ground_kind (response 0, record 0, published case 0, static reading 3)
evidence programmes/temu/PLAN.md: 0 of 7 step(s) rest on a static reading; 7 carry no ground_kind (response 0, record 0, published case 0, static reading 0)
evidence total: 3 of 41 step(s) rest on a static reading; 38 carry no ground_kind
target-methodology: 0 open problem(s), 0 named debt line(s) under programmes/ (R1 kill+outcomes, R2 finding->response)

$ python3 scripts/target-methodology.py --repo . --prove
prove R3 (bad kind): refused - PLAN: step 'bad kind' names ground_kind 'measured-ish' - the vocabulary is closed (response, record, published case, static reading), and a ground that is a mix is recorded at the weakest kind it names
prove R3 (mix): recorded at the weakest kind - static reading of response, static reading
prove R3 (unstated): a step that does not say what its ground is counts as nothing
prove clean: a plan step with kill+outcomes and a finding with its response both pass

# backwards compatibility: a plan with no ground_kind is not refused, it is counted as unstated
# (the four other plans in this tree are exactly that: 38 of 41 steps unstated, no refusal)

## The runnable gate, added the same morning

Write side: the header line is computed from the steps, never typed. Check side: a plan that claims
`Runnable: yes` over a step with no `ground_kind` is a problem. A plan with no claim is printed, not failed.

$ python3 scripts/target-methodology.py --repo . --check
runnable: 2 of 6 plan(s) carry no Runnable claim - programmes/superdrug/PLAN.md, programmes/swisscom/PLAN.md
evidence programmes/gitlab/PLAN.md: runnable yes; 4 of 7 step(s) rest on a static reading; 0 carry no ground_kind (response 0, record 2, published case 1, static reading 4)
evidence programmes/shopify/PLAN.md: runnable yes; 0 of 8 step(s) rest on a static reading; 0 carry no ground_kind (response 0, record 8, published case 0, static reading 0)
evidence programmes/superdrug/PLAN.md: runnable unknown; 0 of 8 step(s) rest on a static reading; 8 carry no ground_kind (response 0, record 0, published case 0, static reading 0)
evidence programmes/swisscom/PLAN.md: runnable unknown; 0 of 8 step(s) rest on a static reading; 8 carry no ground_kind (response 0, record 0, published case 0, static reading 0)
evidence programmes/temu-2fa/PLAN.md: runnable yes; 3 of 3 step(s) rest on a static reading; 0 carry no ground_kind (response 0, record 0, published case 0, static reading 3)
evidence programmes/temu/PLAN.md: runnable yes; 1 of 7 step(s) rest on a static reading; 0 carry no ground_kind (response 0, record 6, published case 0, static reading 1)
evidence total: 8 of 41 step(s) rest on a static reading; 16 carry no ground_kind
target-methodology: 0 open problem(s), 0 named debt line(s) under programmes/ (R1 kill+outcomes, R2 finding->response)

# the zero case: every plan carries a claim
runnable: every plan in the tree carries a Runnable claim (1 plan(s))
evidence programmes/shopify/PLAN.md: runnable yes; 0 of 8 step(s) rest on a static reading; 0 carry no ground_kind (response 0, record 8, published case 0, static reading 0)

$ python3 scripts/target-methodology.py --repo . --prove
prove R3 (bad kind): refused - PLAN: step 'bad kind' names ground_kind 'measured-ish' - the vocabulary is closed (response, record, published case, static reading), and a ground that is a mix is recorded at the weakest kind it names
prove R3 (mix): recorded at the weakest kind - static reading of response, static reading
prove R3 (unstated): a step that does not say what its ground is counts as nothing
prove R3 (runnable gate): refused - programmes/x/PLAN.md: step 1 carries no `ground_kind:` line while the header claims Runnable: yes - R3
prove R3 (runnable gate): a step that names its kind passes under Runnable: yes
prove clean: a plan step with kill+outcomes and a finding with its response both pass
