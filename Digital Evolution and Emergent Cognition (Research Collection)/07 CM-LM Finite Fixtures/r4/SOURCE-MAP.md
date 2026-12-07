# Publisher source map and outside-critic readiness

**Workstream 07 · r4 source addendum · 2026-12-07 · private.** Read this page with the frozen [r3 technical note](../r3/NOTE.md). One source-audit iteration resolves r3’s outstanding publisher Git-to-file mapping for B02. The four finite mathematical claims and their ratings remain those of r3.

## B02 corresponds to publisher record EP

In `btheorystartups/B-Theory-Website`, the publisher release is commit `013c4a042d1ee64a2c4aadb0d9c59461a5a5feab`. The previously queried site commit is `1f358608ea6cbe974856f7ed34192a3ca985cd10`. The paths below are relative to `public/manuscripts-html/evolutionary-cm-lm-proof-pilot/`. I fetched the files by path at the named commits, decoded the returned bytes and recomputed their SHA-256 digests and Git blob IDs. [Release provenance](https://github.com/btheorystartups/B-Theory-Website/blob/013c4a042d1ee64a2c4aadb0d9c59461a5a5feab/public/manuscripts-html/evolutionary-cm-lm-proof-pilot/provenance.json) · [Site-commit provenance](https://github.com/btheorystartups/B-Theory-Website/blob/1f358608ea6cbe974856f7ed34192a3ca985cd10/public/manuscripts-html/evolutionary-cm-lm-proof-pilot/provenance.json)

| Path | Revision verified | Bytes | Git blob | Raw SHA-256 |
|---|---|---:|---|---|
| `provenance.json` | Both | 2,522 | `35ef5208c5f91d869582333b59975357e6b34262` | `07e025ef94f64547777f1651cc07d7e70df59b9964a19962bac1ebae817dce36` |
| `source/proof_pilot.tex` | Both | 23,345 | `82f367ad5eeb14f163ac82b56531cc8aede42a79` | `b50a6e6183085f4c603f092e6324849df412677e1996a587fdbd9d89d361d041` |
| `reading-copy-build/proof_pilot.tex` | Release | 23,244 | `a41ae099074a3cc76d07ba9a88a6fa51d953690f` | `b9ad89ee8f1a06c283beec8b653c6a4184d6e3aec2596464800c3fabd67fa6ef` |

The manifest identifies the historical November 4 proof pilot as EP. Its canonical TeX matches the website TeX and the member of the 10,503-byte source ZIP verified in earlier receipts (ZIP SHA-256 `4e86547806863642cb24f76cad2a6189be877804ce250620ea102606106a3b87`). The canonical and build digests each match the corresponding manifest field. [Release canonical TeX](https://github.com/btheorystartups/B-Theory-Website/blob/013c4a042d1ee64a2c4aadb0d9c59461a5a5feab/public/manuscripts-html/evolutionary-cm-lm-proof-pilot/source/proof_pilot.tex)

**Reproduction check.** First hash each raw file. To reproduce its Git object ID, take SHA-1 over ASCII `blob `, the decimal byte length, one NUL byte, then the raw bytes. For the text comparison only, replace CRLF with LF in both TeX files. Comparing the resulting lines yields one insertion after canonical line 12, with no deletions or substitutions. It agrees with the root’s independent check. The inserted lines are:

```tex
% Reading-copy typography only: flexible line breaking for prior-art URLs.
\setlength{\emergencystretch}{2em}
```

These checks identify the two publisher snapshots and the reading-copy transformation. The pre-publication draft history, attribution of older corrections and historical priority remain unestablished.

## Outside-critic decision

**Ready as a private handoff for an outside critic to assess the four r1 fixture claims.** The r3 note gives the observation channels, decoder, state-counting rules and draw coupling, plus short examples a critic can check by hand. Its bibliography distinguishes the B01 conventions for Correspondence Matrices and Logical Matrices, B02’s quotient and switching conditions, and the classical work on finite machines, aggregation and scoring. Four separate internal review contexts sharing a model family, including a hostile-but-fair reader, rechecked the corrected r3 bytes. All four scored correctness and private readiness 4/4 and novelty/significance 2/4. The value to a critic is the specificity and falsifiability of the controls.

The strongest boundary check is the extra word `ABA`. At fixed axis k=0 and zero terminal noise, the original fixture goes from 00 to 11 and misses target 01. The three-state reversible construction ends at R and records a hit. Agreement for `AB`, `BA` and `BB` cannot support an arbitrary-word claim. A second practical check is that one retained bit suffices for the gold first choice while four retained states are necessary for its full pre-query forecast packet.

I rehashed both r3 payloads, the release manifest and all 14 declared dependencies. Frozen SHA-256s are `7f88bdf3a607e8367bdb705fcc1d3e65f2c20f18aa371e2483eaff3b9a6d1698` (note), `1353c90d1f1699d8526dac874982002ed1f4058a1067c58b6ca882f207f0d28d` (review) and `50ae0c2a913868649848ee49e39a716fdf67a4edd747dd380614e16f57957a97` (manifest). The provenance correction calls for a byte-level recheck only, which is complete.

**Remaining gate.** The packet is held privately. Actual delivery to an outside reader requires separate sharing authorization. The existing containment, integrated G2 and G3 execution holds remain in force. The proofs concern supplied finite fixtures. Evidence that inherited variation produced lifetime learning, or that acquired forecasts caused an individual’s self-change, would require separate authorized work.
