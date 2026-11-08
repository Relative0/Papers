Final iteration03. Start with report.txt, which consolidates all three turns.
video_script.txt is a reviewable script/storyboard, not a rendered video.

Verify saved rational certificates, standard library only:
  python -B outputs\iteration_03\exact_frontier.py --verify
Regenerate results (requires the already installed scipy):
  python -B outputs\iteration_03\exact_frontier.py

The exact code writes only its own results/certificates and checks earlier
folder hashes before regeneration. It uses no network, GPU or paid service.
The numerical optimizer proposes solutions; Fraction arithmetic proves the
saved primal/dual bounds. The report's analytic argument covers the continuum.

certificates.json:14 exact primal/dual checks, capacity and cost.
results.json: exact robust frontier examples and threshold.
prior_hashes.json: complete earlier-iteration file inventory and hashes.
ai_review.txt: independent adversarial AI review record.
verification.json: final certificate and preservation checks.

The objective is worst-current-mode expected sensing cost, uniform over the
unknown dependence interval. The robust prior-average optimum is not claimed.
Three requested iterations are complete. No fourth iteration has been started.
