import { readdirSync, readFileSync } from 'node:fs';
for (const file of readdirSync('src/domain')) {
  const text = readFileSync(`src/domain/${file}`, 'utf8');
  if (/from\s+['"](?!\.\/)[^'"]+['"]|\b(?:window|document|localStorage|indexedDB|Date|fetch)\b|Math\.random/.test(text)) throw Error(`Impure domain dependency: ${file}`);
}
console.log('Domain dependency boundaries passed.');
