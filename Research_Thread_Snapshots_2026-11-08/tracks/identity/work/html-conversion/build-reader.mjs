import { readFileSync, writeFileSync } from 'node:fs';

const [inputPath, outputPath, cssInputPath, cssOutputPath] = process.argv.slice(2);
if (!inputPath || !outputPath) {
  throw new Error('Usage: node build-reader.mjs <tex4ht-html> <site-html>');
}

const generated = readFileSync(inputPath, 'utf8');
const bodyMatch = generated.match(/<body>([\s\S]*?)<\/body>/i);
if (!bodyMatch) throw new Error('TeX4ht output has no body element');

let manuscript = bodyMatch[1]
  .replace(/<h2 class='titleHead'>/g, "<h1 class='titleHead'>")
  .replace(/<\/h2>(?=\s*<div class='author'>)/g, '</h1>')
  .replace(/<h3 class='abstracttitle'>/g, "<h2 class='abstracttitle'>")
  .replace(/<\/h3>(?=\s*<!-- l\. 41 -->)/g, '</h2>')
  .replace(/<h3 class='(like)?sectionHead'/g, "<h2 class='$1sectionHead'")
  .replace(/<\/h3>/g, '</h2>')
  .replace(/<h4 class='(like)?subsectionHead'/g, "<h3 class='$1subsectionHead'")
  .replace(/<\/h4>/g, '</h3>')
  .replace(
    /alt='[^']*' src='main0x\.svg'/,
    "alt='Flow diagram: a physical state passes through an admitted endomorphism to the canonical recoverable quotient; if the induced permutation is hidden, a trusted replacement record and the final quotient value jointly recover the old quotient value.' src='/manuscripts-html/recoverable-memory/recovery-pipeline.svg'",
  );

const contents = [
  ['x1-10001', '1. Introduction'],
  ['x1-30002', '2. Three continuity contracts'],
  ['x1-70003', '3. Robust memory as a permutation quotient'],
  ['x1-130004', '4. Trusted replacement records'],
  ['x1-160005', '5. An exact cyclic family'],
  ['x1-180006', '6. Reports, narratives, and the scope of identity'],
  ['x1-210007', '7. Computational verification'],
  ['x1-220008', '8. Related work and contribution boundaries'],
  ['x1-280009', '9. Open questions'],
  ['x1-2900010', '10. Conclusion'],
  ['x1-30000', 'Data and reproducibility'],
  ['x1-31000', 'AI-assistance disclosure'],
  ['x1-32000', 'References'],
];
const contentsList = contents.map(([id, label]) => `<li><a href="#${id}">${label}</a></li>`).join('');

const page = `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Recoverable Memory Under Finite-State Endomorphic Replacement</title>
<meta name="description" content="A finite-state synthesis of recoverable registers, universal permutation quotients, and minimum trusted records for hidden endomorphic replacements.">
<link rel="canonical" href="https://www.b-theory.com/manuscripts-html/recoverable-memory/">
<link rel="stylesheet" href="/manuscripts-html/recoverable-memory/manuscript.css">
<link rel="stylesheet" href="/manuscripts-html/reader.css">
<style>
  main p { margin: 1em 0; }
  h1.titleHead { font-size: clamp(24px,4vw,38px); }
  .contents-list { columns: 2; column-gap: 30px; list-style: none; padding-left: 0; }
  .contents-list li { break-inside: avoid; margin: 8px 0; }
  .reader-note { font: 15px/1.6 Arial,sans-serif; padding: 16px; background: #eaf2ed; }
  .equation, .equation-star, .equation-label, figure { max-width: 100%; overflow-x: auto; }
  figure { margin: 1.5em 0; }
  figcaption { font-size: .92em; }
  @media(max-width:650px) { .contents-list { columns: 1; } }
</style></head><body>
<a href="#manuscript-content" class="skip-link">Skip to manuscript</a>
<header class="reader-header"><nav aria-label="Reading formats">
  <a href="/">B-Theory home</a>
  <a href="/papers/#recoverable-memory">Manuscript index</a>
  <a href="/recoverable-memory/">B-Theory and MIND context</a>
  <a href="/manuscripts/recoverable-memory-r1-2026-11-08.pdf" download>Download PDF</a>
  <a href="/reading-text/recoverable-memory/">Extracted text</a>
  <a href="/manuscripts-html/recoverable-memory/source.zip">LaTeX + text sources</a>
  <a href="/manuscripts-html/recoverable-memory/verification.zip">Verification material</a>
  <a href="/manuscripts-html/recoverable-memory/provenance.json">Provenance hashes</a>
</nav></header>
<main id="manuscript-content" tabindex="-1">
<aside class="reader-note"><strong>Research synthesis · 8 November 2026 · Site reading copy 1.</strong> Specialist-style semigroup and zero-error reviews and a hostile-referee pass were AI-assisted internal checks, not external peer review. Human priority review of the explicit single-idempotent component formula remains open. No criterion for personal identity or consciousness is asserted.</aside>
<nav aria-label="Manuscript sections"><h2>Contents</h2><ol class="contents-list">${contentsList}</ol></nav>
${manuscript}
</main>
<footer><p>Brian Theory · B-Theory Research Programme · <a href="mailto:Brian@B-Theory.com?subject=Recoverable%20Memory%20manuscript">Brian@B-Theory.com</a></p></footer>
</body></html>`;

writeFileSync(outputPath, `${page.replace(/[ \t]+$/gm, '').trimEnd()}\n`, 'utf8');

if (cssInputPath && cssOutputPath) {
  const css = readFileSync(cssInputPath, 'utf8');
  writeFileSync(cssOutputPath, `${css.replace(/[ \t]+$/gm, '').trim()}\n`, 'utf8');
}
