const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const source = fs.readFileSync(path.join(__dirname, '../src/skelly_ai/static/app.js'), 'utf8');
const start = source.indexOf('async function refreshWifiNetworks(result) {');
const end = source.indexOf('\ndocument.querySelector(', start);
async function check(warning, accept, expectedPosts, expectedConfirms) {
  const calls = []; const confirmations = [];
  const context = {window: {confirm(message) { confirmations.push(message); return accept; }},
    request: async (url, options) => {
      calls.push([url, options]);
      return options ? {message: 'Scan scheduled'} : {rescan_warning: warning};
    }};
  vm.createContext(context);
  vm.runInContext(source.slice(start, end), context);
  const result = {textContent: 'Previous status'};
  await context.refreshWifiNetworks(result);
  assert.equal(calls.filter(([,o]) => o?.method === 'POST').length, expectedPosts);
  assert.equal(confirmations.length, expectedConfirms);
  if (!expectedPosts) assert.equal(result.textContent, 'Previous status');
}
(async () => {
  await check('Pi 3 hotspot warning', false, 0, 1);
  await check('Pi 3 hotspot warning', true, 1, 1);
  await check(null, false, 1, 0);
  console.log('PASS: Pi 3 cancel/confirm and Pi 4 no-warning scan flows');
})().catch(error => {console.error(error); process.exitCode = 1;});
