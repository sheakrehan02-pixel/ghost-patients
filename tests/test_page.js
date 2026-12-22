// node --test tests/test_page.js
const t = require('node:test'), a = require('node:assert'), G = require('../docs/check.js');
const near = (x, y, e = 1e-6) => a.ok(Math.abs(x - y) < e, `${x} is not ${y}`);
t('chi-square tail matches SciPy', () => { near(G.chiTail(3.841458820694124, 1), .05); near(G.chiTail(30, 16), 0.017983, 1e-4); near(G.chiTail(1, 4), 0.909796, 1e-5); });
t('reads quotes, semicolons, blank values and a byte-order mark', () => { const x = G.parse('\ufeffa;b\r\n"1;5";NA\r\n"say ""hi""";2\r\n'); a.equal(x.rows, 2); a.equal(x.columns[0].name, 'a'); a.equal(x.columns[0].cells[0], '1;5'); a.equal(x.columns[0].cells[1], 'say "hi"'); a.equal(x.columns[1].cells[0], null); });
const table = (n, row) => { const names = Object.keys(row(0)); return G.parse(names.join(',') + '\n' + Array.from({ length: n }, (_, i) => Object.values(row(i)).join(',')).join('\n')); };
const rnd = G.random(4), z = () => { let s = 0; for (let i = 0; i < 12; i++) s += rnd(); return s - 6; };
t('columns filled separately look generated', () => { const x = table(1500, () => ({ age: 20 + 60 * rnd(), bmi: 15 + 25 * rnd(), sys: 90 + 90 * rnd(), chol: 150 + 150 * rnd(), smoker: rnd() < .5 ? 1 : 0, sex: rnd() < .5 ? 'M' : 'F' })); a.equal(G.inspect(x).verdict, 'Looks generated'); });
t('a table with ties does not', () => { const x = table(1500, () => { const g = z(), s = g + z(); return { age: (50 + 12 * g).toFixed(0), bmi: (27 + 3 * s).toFixed(1), sys: (125 + 9 * s + 6 * z()).toFixed(0), chol: (200 + 20 * g + 25 * z()).toFixed(0), diabetes: s + z() > 2 ? 1 : 0 }; }); a.equal(G.inspect(x).verdict, 'No sign found'); });
t('small or narrow tables get no verdict', () => { a.equal(G.inspect(table(50, () => ({ a: z(), b: z() }))).verdict, 'Too few rows to tell'); a.equal(G.inspect(table(500, () => ({ a: z(), b: z() }))).verdict, 'Not enough columns to tell'); });
