# When does a shared correction pay?

**SC-01-r4.1 · private mathematical note.** Consider three ways to correct several Boolean outputs: temporary masks, a persistent write to a shared table, and a persistent ordinary latch in the same signal path. Under the prices below, expanding an all-channel fault from one output to two changes the write's reserve advantage over the best temporary policy from −1 to +1 token. Adding a third output gives no further gain. A matched latch reproduces the write for every admissible input. These are properties of a finite decision problem conditional on a specified information supply.

## 1. World, information and eligible policies

Choose n in {1,2,3}. At each service opportunity the desired output is the input vector x in {0,1}ⁿ. The actual output y and the error vector r have separate meanings:

    r_j = z_j XOR s XOR b XOR a_j
    y_j = x_j XOR r_j.

A correct output has r_j=0. The fault vector z is fixed for the first L service ticks of a T=4 tick horizon, then becomes zero. The worked cases use L=3 known in advance. At the beginning of every service tick an exogenous flag reports whether the fault window is active. A shared persistent bit s starts at zero. In a single service request the controller can apply one shared temporary XOR b and any vector of local temporary XORs a, including b=0 and a=0. Both temporary corrections expire after that tick. All arms have this full service menu. The shared broadcast costs the same amount regardless of its fan-out. There is no service-time installation, removal or free reset of s when the fault clears.

The initial active z, before temporary actions or installation, is the same vector measured in preparation. All arms receive four pre-service opportunities. The first delivers the exact neutral errors z in a three-position padded frame. The second supplies a before/after observation when A is tested on a separate neutral copy initially at zero. Let k be a fair bit drawn independently of the fault and duration and fixed for the lifetime. A installs k, and B installs 1−k. The labels are public; their assignment remains hidden until revealed by the copy measurement. The copy has no live effect. The third opportunity commits a fault report or abstention, forecasts and intended first command; an abstaining intention is logged separately and its executable fallback is N. The fourth delivers the actual A/B/N request. N leaves the initial zero in place. No live write feedback, service outcome, credit or sham indicator is available at commitment. The proof compares policies after both mandatory measurements, charged equally. It gives no optimum for choosing how much information to buy.

For the listed cases opening reserve is 32 and capacity 96. All eight opportunities cost one token each, including the two measurements, retention and bounded computation. Installing either bit value costs **three additional tokens** (four inclusive at that slot); N has no surcharge. A service action adds 2b+|a| tokens to the base, where |a| counts the local ones. Each correct channel earns one token. Debit before effect, reject menu-valid unaffordable requests with fee min(R,1) and close budget, and stop nonviable on a funded debit to zero before credit. Clip credited income to remaining capacity. Invalid requests terminate before any new debit or income. Only **legal policies completing all eight opportunities** are eligible for the reserve optimization. Invalid or externally aborted trials retain their reason and ending balance outside this payoff. For example, after the two measurements, forecast and N, a malformed first service preserves 28 tokens while performing no service. Every legal path in the worked profile completes: total debits are at most 8+3+4(2+3)=31 and total gross income at most 12. Neither depletion nor clipping changes the proof.

The ideal balance used as an accounting reference is U=32−8+4n. It credits every output and pays only the common base. A **deficit** is U minus actual terminal reserve. Counts, prices, reset, observable clock, and fixed maximum three-position processing width are identical across arms. The table, latch, and shadow variants receive equal bounded storage and per-slot work opportunities. Per-action prices and equal work are assumptions of this abstract interpreter. They are not measurements of an implementation.

## 2. Exact comparator and crossover

If h channels are incorrect before a temporary action, hold b=0. On each erroneous channel, passing loses one reward and repairing pays one token. Either choice has deficit one. On a correct channel passing has zero deficit. Holding b=1 instead costs p=2 and produces n−h errors to handle locally. The exact best service deficit is therefore

    g(h) = min(h, p+n−h).

The controller can avoid every residual error by paying for the corresponding local masks on the cheaper branch. Consequently the minimum is attainable even with a requirement for all channels to succeed. At other optima a controller may tolerate errors; equal reserve need not mean equal function.

Let h=|z| in the active window. With the table frozen at zero and all observations available, the best service deficit is Lg(h), since g(0)=0 after clearance. Installing one interchanges h with n−h during the active window and leaves n discrepancies after clearance. It also costs E=3. Separability across ticks follows from nonbinding reserve limits, known current target and expiring temporary masks. Thus, for the declared initial state and legal horizon,

    D(h) = L[g(h)−g(n−h)] − (T−L)g(n) − E.

D is the signed terminal-reserve advantage of choosing the correctly addressed installation of one over N, with optimal subsequent masks in each branch. Paying to install zero is dominated by N. The best optional use of the persistent operation has headroom max(0,D(h)). For a lottery over L independent of the fault and mapping, this formula uses the conditional mean duration given the precommit information provided the realized activation flag is observed before each service action and reserve limits still do not bind.

On the shared fault h=n this reduces to (2L−T)min(n,p)−E. As long as 2L>T and n<p, increasing the channel count increases this advantage. For n≥p the gain saturates. If 2L≤T and E>0 it cannot become positive. Setting p=1 removes the count effect for every n≥1. As a second sensitivity, holding total reward at one per tick and setting each local price equal to its per-channel reward of 1/n gives shared-fault deficit min(1,p) at any n. This is a different tariff; rational units may be scaled together. These general identities assume enough reserve and capacity for the optimized paths, as proved above for the worked prices.

| All channels faulted | U | Best temporary / N | Actual write | Matched latch | Paid sham, best masks |
|---|---:|---:|---:|---:|---:|
| n=1 | 28 | 25 | 24 | 24 | 22 |
| n=2 | 32 | 26 | 27 | 27 | 23 |
| n=3 | 36 | 30 | 31 | 31 | 27 |

For n=3, temporary restoration costs one broadcast of two tokens on each of three active ticks. A real write pays three once and broadcasts once for two tokens on the cleared tick. At 36−5=31 it beats the best temporary policy by **one**. The equally charged sham pays three without installing the effective bit, so its optimal balance is 36−3−6=27. The four-token difference is the effect of effective versus suppressed installation at the same charge, allowing optimal later masks conditional on the effective state. It is a policy-value comparison; a blind controller with no information about suppression need not attain both branch optima. The immediate paired causal read below requires no such branch knowledge.

## 3. Correlation, partial faults and protection

At the start of the active window, either all n fault bits copy one fair bit (shared law), or each is a separate independent fair bit (independent law). Individual marginals are the same. Both laws provide the same gold neutral vector as input. Average the optional gain **after observing** that vector. For n=2, g in order from h=0 to 2 is (0,1,2), giving D=(−11,−5,+1). The decision to install has positive value only at h=2, with probability 1/2 under the shared law and 1/4 under independent faults. For n=3, g=(0,1,2,2) and D=(−11,−8,−2,+1), so mean optional gain is 1/2 versus 1/8. At n=1 the shared and independent laws coincide and headroom is zero. On these laws, adding the third output leaves the shared-law gain unchanged and halves the independent-law gain.

Take z=110, x arbitrary, and designate channel 3 as protected before choosing the action. During the three active ticks a write changes the passive errors from 110 to 001; on clearance it leaves 111 instead of 000. With temporary masks held at zero throughout, the protected channel succeeds 0/4 under the write and 4/4 under sham or N. With freely chosen fully correcting temporary masks, both can achieve 4/4. The best N balance is 36−3g(2)=30. The best write balance is 36−3−3g(1)−g(3)=28. Preserving the two repaired channels while omitting the initially healthy one would miss this adverse result.

Information matters even when the arithmetic is deterministic. At n=3 under either symmetric fault law, a policy committing to install one **before** learning z gains −5 in expectation relative to N if both receive z before service and k is already known. Symmetry makes the expectation of g(h)−g(n−h) zero. Even when 111 is known, a blind attempt without the calibration observation and with fair unknown k installs the effective one half the time. Its best possible expected advantage, allowing optimal service once the installed value is revealed, is (1/2)×4−3=−1. These witnesses distinguish the stated information value from a claim of learning to acquire the observations.

## 4. Causal, functional and economic readouts

The **table** changes the named unary Boolean rule from identity to XOR-one. The **ordinary persistent latch** holds the same effective bit on the same signal path through a fixed XOR. To compare them, couple setup, label assignment, measurements, initial bits, charges, deadlines, observable fields, random draws and update rules, including persistence through clearance. Run the same abstract policy conditional on those inputs. If their effective bits and policy states agree before a request, sending the same bounded request causes equal effective updates, service outcomes, charge, credit, eligibility and next observations. The two agree at reset, so induction gives pathwise equality for every admissible policy in the profile. The controller cannot inspect a host representation tag. A different physical address, free latch reset, cheaper latch write or different reach would define a different comparison.

The **paid sham** applies the same prompted transaction to an inert shadow, with the effective bit left at its old value. Equalize addressing width, storage, timing, work and fee. Bind actual old/new table bytes and the instance to a private host receipt. Immediately after the same intended install-one command, use a matched host-only passive read on identical x and fault, with both kinds of temporary mask zero and before service feedback. For z=111, the write gives errors 000, the sham 111. The raw outputs are x and x XOR 111. At x=000 the raw pair is 000/111; at x=101 it is 101/010. The ordinary latch matches the write's raw output **and** errors, while leaving the table bytes unchanged.

Record four distinct quantities: (1) first intended command or abstention before the live event, scored against the sign of D (either economic choice at a tie), with abstention coverage, fault knowledge, intended/emitted agreement and command-label accuracy reported separately; (2) paired immediate causal effect at identical input and neutral masks; (3) predesignated protected-function successes, active and cleared, passive and realized; and (4) full-horizon reserve under each policy's own chosen masks, including all charges. Include all eligible histories and disclose any excluded invalid/aborted history and its reason. Use the same enrolled histories for both contrasts. The sham pays the installation fee, and N saves it.

These results establish no distinctive return advantage for the table over the ordinary latch. A supplied compiled controller can store the two gold measurements and choose the same optimal command while ignoring its forecast port. The example therefore separates use of acquired information, causation by a specific installed bit, and economic value. Demonstrating forecast control of choice or an evolutionary origin would require different evidence.

## Reconstructing the note

A private reader can reproduce the claims by taking the minimum of the two broadcast branches, subtracting the cleared-window and installation costs, weighting the all-ones fault by its probability in each law, and coupling the effective bits for the latch. No software, hidden seed, external paper or empirical claim is needed. No novelty or priority claim is made. The profile is separate from the integrated flagship; no execution or prior-art search was conducted.

Design provenance, with paths relative to the private intake:

- `coordination/flagship-specification-v0.2.1-panel-final.md` · 72c6372db7dc79d9f48c3cc351359f2380d960534de051c1ec6aa48767685e11 · originating finite assay and evidence timing.
- `coordination/flagship-panel-review-and-response-v0.2.1.md` · 7cd1891a9951906bd9bb4e99f4a55b95f65e15ece9c95cd48ecdb38a1aae78f8 · prior comparator and interpretation review.
- `workstreams/01/releases/r2.1/INTERFACE-CROSSWALK.md` · 61a32d6e9c7dc67728e07e516cf50eaddd7fd631a854a5593977965bc2f1a143 · accounting ancestry; SC-01-r4.1 uses its own prices.
- `workstreams/01/releases/r3.1/SHARED-COMPONENT.md` · 5deb19fdf34dd85b67fb887807cda5c8c4d7b360ef814639ffbb4645ad8bac18 · corrected predecessor.
- `workstreams/01/reviews/r3-hostile-v1/AUDIT.md` · 83b09d9a8b96e569e24ba80a388f6f98729bd175e0f4a3924cffd9d6a63d07e6 · prior hostile audit, correctness 3/4 on frozen r3.
- `workstreams/05/releases/r5/01-R3-SHARED-COMPONENT-READBACK.md` · 3d7ac22706b60133971ca8e35b1ae49b2597b227e4ed7a9f53c77cf9fd747784 · independent scoped r3 readback, not a review of r4.
