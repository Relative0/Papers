---
title: Parabolic Switching and Terminal Margins
description: A bounded mathematical model of how switching near a critical trajectory changes a terminal threshold margin.
order: 10.1
phase: Become
status: Focused research note
question: How does the timing of interventions affect the observable margin near a parabolic critical branch?
paperTitle: 'Terminal response and worst-case bounded-run switching near a parabolic critical branch'
paperStatus: Focused research note, 7 November 2026. Independent internal AI mathematical and hostile reviews found no unresolved substantive blocker after minor revisions. Human specialist review and historical priority assessment remain open.
paperContribution: Proves schedule-uniform terminal transfer for a structured planar switching class, a delayed-intervention margin law, and an exact bounded-run optimizer with a complete-tail asymptotic.
paperLocation: Start with Section 2 for the model and main theorem; Section 4 proves terminal transfer, Sections 5–6 establish the optimizer and complete tail, and Section 7 gives a boundary counterexample.
paperPdf: /manuscripts/parabolic-switching-r1-2026-11-07.pdf
paperExtractedText: true
paperReadingCopy: 1
paperSourceVersion: Reviewed round 03, 7 November 2026; final eight-page production source changes layout only and preserves the mathematical statements.
paperByline: No named author line in the reviewed source; AI assistance and internal review are disclosed in the manuscript.
paperScope: Exact critical starts and the specified two-mode class with quadratic flatness and terminal freezing; no noisy recurrence, approximate-critical theorem, general monotone-map universality, or cognitive claim.
paperSupplement: /manuscripts-html/parabolic-switching/verification.zip
paperSupplementLabel: Download review and verification records
---

## What the note studies

Consider a state with two changing coordinates and a threshold. The baseline mode contracts the first coordinate; an intervention omits that contraction. Both modes share the second-coordinate update and freeze the first coordinate after threshold crossing. The paper asks how an intervention schedule affects the eventual first-coordinate value and the smallest margin along the trajectory.

The main estimate compares that terminal value with the sum of contractions omitted before crossing, uniformly over schedules. From an exact critical start, it yields a delayed-intervention margin proportional to the delay raised to −5/2. With at most K−1 consecutive baseline updates, an interchange argument identifies the minimum-margin schedule, and a complete-tail bound gives the K−5/2 asymptotic with a zeta(5/2) factor.

## Contribution and limits

The prototype's local critical geometry has established antecedents. The note's claimed contribution is terminal transfer and constrained switching within its declared class. A leakage example shows why leading weighted local terms alone do not determine the terminal observable when the continuation changes.

The margin is a functional of an exact trajectory, not a proof of robustness to disturbances fed into the dynamics. The result does not cover arbitrary monotone maps, linear-loss models, approximate critical initialization, or cognition. Historical priority beyond the bounded literature review and the work's significance for a journal remain for human specialists to assess.

## Place in B-Theory

[Evolutionary Logic](/evolutionary-logic-2/) asks how continuous change relates to an observable logical description. This note supplies a narrow switching-and-margin model relevant to that question. It does not construct an observation procedure or prove that a system acquires a concept or predictive model; those tasks remain separate in [The MIND](/the-mind/) programme.

## Read and inspect

[Read the full note online with mathematics](/manuscripts-html/parabolic-switching/), [download the eight-page PDF](/manuscripts/parabolic-switching-r1-2026-11-07.pdf), [inspect the exact LaTeX source](/manuscripts-html/parabolic-switching/main.tex), or [download review and verification records](/manuscripts-html/parabolic-switching/verification.zip). [Extracted text](/reading-text/parabolic-switching/) is a prose aid with limited equation fidelity.

The final source and PDF passed compilation and page-by-page visual production checks. The reviews were AI-assisted and are not human peer review or external endorsement. The source has no named author line; none has been inferred for this reading copy.
