# DEC-v1-08 r2 · Homeostasis and semantic information

DE-G2-R2-20261206. Four paper-design iterations. Read D-00-004 and both r1 handoffs. This is a track-local amendment for 00/01/04/10/12. The manifest pins the source revisions. Cross-track adoption is pending.

## 1. A payable audit and one settlement rule

Candidate profile I-00-003-08-r2 uses one integer reserve token per 01/04/08 nominal unit (identity conversion by convention) and a separate integer clock. Set initial reserve 32 and cap 96 as in 01. Every arm pays one token at reset for one writable bit, consumes one preparation opportunity, then receives four service opportunities. The single preparation AUDIT is six total tokens: sensing 3, reading 1, finite update 1, writing 1. It returns 08’s existing two binary symbols in one bounded observation frame. This imports the price, not the likelihood or predictive meaning of 04’s single sign. A matched sham uses the same six-token debit and symbol sizes. An optional unmapped-to-audit PASS takes one tick and one token, emits an empty observation and earns zero. The comparison between audit and pass therefore has five extra debited tokens. This fixture offers no banked-work opportunity. In 04 r1 the earned income for an unused slot is four, so the effective price of a six-token debit relative to that alternative is ten. Debit six exactly once. No extra upkeep is added to AUDIT. In the four service ticks upkeep is bundled into the two-token service and one-token gather/noop prices. The reset rent and all per-request tariffs are synthetic and identical across arms. The 04 five-state classification controller has no deployment contract in this one-bit assay.

For all candidate consumers validate enum, stage and eligibility before debiting. A malformed request closes invalid with zero additional debit. A valid unaffordable request charges min(R,1), consumes the opportunity, closes budget, and produces no environmental update, disclosure or credit. If affordable, debit once. If the resulting reserve is zero, close nonviable before service, sensing, credit or component updates. Otherwise execute the existing 08 service/decay law, credit min(gross,cap−postdebit), record discarded overflow, then check component life. A zero life closes nonviable even on the fourth tick. Horizon closes only after a live final tick. A component failure after a gather retains credit already settled. A rejected request or depleted reserve records the last component value as frozen. Terminal records occur once; a later request is an illegal log suffix. Keep terminal reason, positive ending reserve, and achieved function flags separately. Preparation uses a healthy component; the common perturbation sets life L=1 immediately before tick one. Service-target equality resets L to 3. Every other admitted service-phase action reduces L by one, lower-bounded by zero. Gather yields gross 5. No subsequent observation can re-read the calibration frame.

Scope of compatibility: AUDIT shares 04’s exact debit and 01’s one opportunity; its signal law is explicitly local. A/B service labels are 08 class-targeted maintenance requests. They cannot stand for 01 table edits, masks or copy probes. To adopt this proposal 00 must pin the mapping of concrete 01 requests and the memory/timing prices across all arms. Protected finite interpreter and evaluation-only hidden state from r1 apply throughout.

## 2. Boundary receipts and a minimum feasible reserve

Read each row as an independent input except the complete path below. Amounts are digital tokens. The audit is eligible in preparation and service/gather in the four-tick window. Column d is the actual charge. The first three rows distinguish affordability from successful delivery of the observation.

| Start R | Request | d | Gross | Credit | Overflow | End R | Expected result |
|---:|---|---:|---:|---:|---:|---:|---|
| 5 | AUDIT | 1 | 0 | 0 | 0 | 4 | rejected, budget, no read |
| 6 | AUDIT | 6 | 0 | 0 | 0 | 0 | nonviable before read |
| 7 | AUDIT | 6 | 0 | 0 | 0 | 1 | paid read delivered |
| 1 | service, cost 2 | 1 | 0 | 0 | 0 | 0 | rejected, budget, no service |
| 1 | gather, L=2 | 1 | 0 | 0 | 0 | 0 | nonviable before credit |
| 2 | gather, L=2 | 1 | 5 | 5 | 0 | 6 | L=1, continues |
| 95 | gather, L=2 | 1 | 5 | 2 | 3 | 96 | L=1, continues |
| 5 | wrong service, L=1 | 2 | 0 | 0 | 0 | 3 | L=0, nonviable, absorbing |

By the ledger identity end=start−d+credit. At R=95 cap headroom after the debit is two. In 08 r1, the R=1 gather produced five credits and continued. This deliberate change in event order is outcome-relevant. Under the new rule a second gather after the last row is prohibited even though three tokens remain. Terminal nonviable has priority for an accepted exhausted debit; terminal budget has priority for an unaffordable request even when its rejection fee exhausts reserve. Death at the fourth tick counts as three viable post-action ticks. For a budget stop impute zero viable ticks from the refused request onward in the prespecified *operational* score; report budget stops separately from actual component/depletion failures. A host abort is an invalid pair and is counted separately.

Nominal correct path: reset 32→31, AUDIT 31→25, service 25→23 (L=3), gather 23→27 (L=2), gather 27→31 (L=1), service 31→29 (L=3). Gross and credited income both 10, debits 13, net −3. Incorrect first service closes at 23 with L=0, gross zero, debits 9. Both arms started with identical opportunities. Positive final reserve alone gives no survival guarantee. To derive the minimum initial reserve for this exact path, assume cap ≥ initial and initial <=96. Through the first gather's pre-credit check, cumulative charges are 1+6+2+1=10. Starting at ten exhausts reserve just before that gather pays. At eleven the successive balances with cap eleven are 10,4,2,6,10,8. Larger initial reserve and capacity cannot reduce a path balance under bounded addition. Eleven is both necessary and sufficient for this path. A mere six-token cap cannot resolve the discrepancy.

## 3. Separate the estimands and identify the comparator ceiling

V counts live post-action ticks out of four. Maintenance recovery requires a live terminal L≥2. Collection recovery requires a live, positively credited gather in ticks two or three. J is their conjunction. Report all three recovery flags, V, terminal reason and the complete reserve flow. For example, correct service, noop, noop, correct service produces V=4, maintenance=1, collection=0, J=0. Correct service, gather, gather, noop produces V=3, maintenance=0, collection=1, J=0. Neither relationship can be reconstructed from terminal reserve alone.

Take the four equiprobable reset histories from 08 r1. Keep their pre-choice histories fixed across evaluator-side matched clones. All arms receive the same six-token calibration and the same one-bit capacity. No tuning, exposure to donor IDs, extra clock reads or duplicate charges. Hold action classes and admissible ticks constant through failure. Compare these fully specified policies:

| Policy, class-sensitive world | E[V] | E[J] | E[terminal R] | Interpretation |
|---|---:|---:|---:|---|
| Best blind precommitted schedule, A/gather/gather/A (or label-balanced analogue) | 2 | 1/2 | 26 | First service label independent of fair class |
| Paid parity bit, precommit label/gather/gather/label; no later feedback | 4 | 1 | 29 | Strong passive-after-commitment control |
| Paid parity bit, use L to service at L=1 and gather otherwise | 4 | 1 | 29 | Strong conventional feedback control |
| Same feedback with balanced memory shuffle | 2 | 1/2 | 26 | Half of first labels now wrong |
| Yoked sham actions with either memory assignment | 4 | 1 | 29 | Clamp all four requests to the paired intact tape |

A blind policy must service the correct class immediately or lose viability. Its success probability is at most 1/2 independent of later sophistication; the fixed schedule attains the bound on V and J. Its displayed terminal reserve is for that attaining schedule, not a reserve optimum. An informed passive schedule can attain V=4, J=1 in every receiver because the component clock after correct service is deterministic. Thus this fixture separates usable memory from blind action, but offers **zero headroom to identify the added value of online maintenance feedback over informed precommitment**. Noop-only/harvest-only controls are weaker. A sham must copy a same-bit donor and preserve every receiver’s entire action trajectory. A shuffle allows downstream action and cost differences. The null world makes both labels effective; both informed and shuffled feedback then achieve V=4,J=1,R=29 regardless of whether they pick different labels. Precommitment in this fixture uses only a stored bit and the public stage. It requires no larger action tape or writable memory.

## 4. Quantify what the one bit predicts

Always draw the receiver uniformly before the first service decision. Z is the next service class, M the stored bit; both are binary. The intact/sham joint distribution assigns 1/2 each to 00 and 11; the balanced shuffle assigns 1/4 to each of 00,01,10,11. Thus Shannon H(Z)=H(M)=1 bit throughout. H(Z|M) changes from 0 to 1 bit and I(M;Z)=H(Z)−H(Z|M) falls from 1 to 0. As an additional falsifier, complementing the bit puts 1/2 on each off-diagonal: H(Z|M)=0, I=1, yet the frozen positive-polarity decoder selects the wrong service in every case and V=J=0 in the sensitive regime. A decoder told to invert could recover full performance. The complement is an encoding change and would be an invalid independence control. In the class-insensitive world even a true independence intervention changes neither V nor J. Report predictive information, decoder, world and paired functional effect separately.

The source review independently checked the published forager’s expected-lifetime endpoint and sensor-scrambling intervention. The present conditional-entropy calculation uses a single decision-time distribution. [Sowinski et al., PRX Life (2023)](https://journals.aps.org/prxlife/abstract/10.1103/PRXLife.1.023003)

Digital charges and reserve saturation determine no thermodynamic entropy change or entropy production. Those require a physical realization, identified transitions/reservoirs and energy/heat accounting. D10 explicitly specifies such quantities and illustrates the information lost by aggregating channels. No such physical inputs enter this fixture. [D10, §§2, 8–9](https://b-theory-website.vercel.app/read-online/finite-battery-and-prediction/)

## Review decision

For 00: candidate resolves the five/six-token problem locally and explicitly chooses 01's pre-credit floor. The outstanding decision is joint acceptance by 01/04/08 of one profile, including terminal precedence, memory rent and disclosure timing. A competing profile must carry its own ID, undergo the R=5/6/7 and R=1 boundary readback and have its comparator headroom reassessed. Route this private receipt to 00 via the existing parent. G3 stays held. Stop at four iterations because the ledger and control ceilings have discriminating answers and additional design alone cannot establish consumer agreement. Static reads, source verification, paper deductions and hash checks only. Experimental jobs, replays, external writes, additional spend and automated follow-up all zero.
