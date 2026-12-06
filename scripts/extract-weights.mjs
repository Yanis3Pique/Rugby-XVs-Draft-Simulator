import { readFileSync, appendFileSync } from 'node:fs';
const text = readFileSync('ATTRIBUTE_SYSTEM.md','utf8');
for (const line of text.split('\n')) {
 if (!/^\| (XV-|VII-)/.test(line)) continue;
 const [model,...tiers] = line.split('|').slice(1,5).map(s=>s.trim());
 const w = {};
 tiers.forEach((tier,i)=> { const ids=tier.split(',').map(s=>s.trim()); ids.forEach(id=>w[id]=[.6,.3,.1][i]/ids.length); });
 appendFileSync('src/domain/ratings.ts',`weights[${JSON.stringify(model)}] = ${JSON.stringify(w)};\n`);
}
