"""Deterministic source/text packaging; never executes earlier assembly code."""
from pathlib import Path
import ast,json,re

HERE=Path(__file__).resolve().parent

def readable(tex):
    tree=ast.parse((HERE.parent/'round_04/revise_assembly.py').read_text(encoding='utf-8'))
    fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='readable')
    env={'re':re}
    exec(compile(ast.Module(body=[fn],type_ignores=[]),'pure-text-converter','exec'),env)
    text=env['readable'](tex)
    return text.replace('DELAY-SENSITIVE READOUT ROBUSTNESS IN A SWITCHED GRADED NETWORK',
                        'PARAMETER ROBUSTNESS AND AN OBSTRUCTION FOR PROTECTIVE SWITCHING').replace(
                        'Version 2, 4 November 2026','Supplementary iteration 2 / round 07, 4 November 2026')

def examples(result):
    lines=['ROUND 07 — CERTIFIED PARAMETER EXAMPLES',
           'Exact critical input: s0=beta/3, r0=phi_beta(s0), specified implicitly.',
           'K=2 periodic word: beta-alpha repeated. Margin includes the full path.',
           'Displayed decimal endpoints are rounded outward from exact rational bounds.',
           '', 'alpha       beta        h           G2 lower         G2 upper         freeze updates']
    for row in result['critical_periodic_examples']:
        box=row['G_2']
        lines.append(f"{row['alpha']:<12}{row['beta']:<12}{row['h']:<12}{box['lower_decimal']:<17}{box['upper_decimal']:<17}{row['updates_to_certified_freeze']}")
    lines += ['', 'The first two rows test the sufficient-range endpoint alpha=beta/2.',
              'At beta=1/10 the cubic critical-graph coefficient is positive.',
              'The final row tests nearly coincident modes. These finite examples',
              'are not estimates of a parameter-uniform asymptotic onset.', '',
              'CERTIFIED FAILURE',
              'alpha=1/100, beta=3/5, s0=1/5, exact r0=phi_beta(1/5).',
              '11/50<r0<6/25. Alternating alpha-beta has zero margin.',
              'After 15 pairs, a 112-bit upward orbit box satisfies the strict cap',
              's<11/20 with geometric pair-rise budget 2r/(1-(11/20)/(3/5)).',
              'Infinite-tail cap proof gives G_K=0 for every K>=2.',
              'The exact rational brackets, orbit box and cap slack are in certified_results.json.', '',
              'All stopping and classification decisions are rational. The asymptotic',
              'coefficients are proved analytically in parameter_note.tex, not fitted.',
              'No separate independent audit of these five positive numerical examples',
              'was commissioned; the independent reviewer certified the theorem source',
              'and derived/reproduced the negative example with separate 80-bit code.']
    return '\n'.join(lines)+'\n'

if __name__=='__main__':
    (HERE/'parameter_note.txt').write_text(readable((HERE/'parameter_note.tex').read_text(encoding='utf-8')),encoding='utf-8')
    result=json.loads((HERE/'certified_results.json').read_text(encoding='utf-8'))
    (HERE/'PARAMETER_EXAMPLES.txt').write_text(examples(result),encoding='utf-8')
    print('Written parameter_note.txt and PARAMETER_EXAMPLES.txt; reviewed source unchanged.')
