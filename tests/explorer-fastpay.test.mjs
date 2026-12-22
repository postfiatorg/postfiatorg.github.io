import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { runInNewContext } from 'node:vm';
import contracts from '../static/explorer/explorer-contracts.js';

const code = readFileSync(new URL('../static/explorer/explorer.js', import.meta.url), 'utf8');
const hash = 'ab'.repeat(48);
const account = 'pf' + 'd'.repeat(64);
const detail = '/fastpay/' + hash;
const order = {
  status: 'confirmed', height: 42, block_time_ms: 1609459200000,
  outputs: [{ amount: '8250000', asset: 'PFT', precision: 6, recipient: account }],
  memos: ['hidden data'], title: 'hidden data',
};

// Exercise the shipped hash router, submit listener and templates with a fake DOM and API.
async function render(path, responses) {
  const location = { hash: '#' + path };
  const root = { dataset: { api: '/api' }, querySelector: () => null };
  const requests = [];
  let submit;
  const elements = {
    ex: root, 'ex-nav': {},
    'ex-search': { addEventListener(type, listener) { if (type === 'submit') submit = listener; } },
  };
  runInNewContext(code, {
    location, URLSearchParams, window: { PFTExplorerContracts: contracts },
    document: { getElementById: id => elements[id], addEventListener() {} },
    scrollY: 0, scrollTo() {}, addEventListener() {}, setTimeout() {}, clearTimeout() {},
    async fetch(url) {
      const route = url.slice(4);
      requests.push(route);
      const data = responses[route];
      const ok = Boolean(data);
      return { status: ok ? 200 : 404, ok, json: async () => ({ ok, data }) };
    },
  });
  await new Promise(resolve => setImmediate(resolve));
  return {
    html: root.innerHTML, requests,
    async search(value) {
      await submit({ preventDefault() {}, target: { querySelector: () => ({ value }) } });
      return location.hash;
    },
  };
}

test('search keeps indexed transaction priority without retrying a missed order', async () => {
  const ui = await render('/missing', { ['/search?q=' + hash]: { route: '/tx/2-0' } });
  assert.equal(await ui.search(hash), '#/tx/2-0');
  assert.equal(await ui.search(hash.toUpperCase()), '#/tx/2-0');
  assert.equal(contracts.resolveDirectSearchRoute(hash.slice(1)), null);
  assert.equal(contracts.resolveDirectSearchRoute('nft:' + hash), '/nft/' + hash);
});

test('order detail links the recipient and block, labels confirmation time and omits raw data', async () => {
  const { html, requests } = await render(detail.toUpperCase(), { [detail]: order });
  assert.deepEqual(requests, [detail]);
  assert.match(html, /Confirmed/);
  assert.match(html, /8\.250000 PFT/);
  assert.ok(html.includes('href="#/account/' + account + '"'));
  assert.match(html, /href="#\/block\/42"/);
  assert.match(html, /2021-01-01 00:00:00 UTC/);
  assert.doesNotMatch(html, /hidden data/);
});

test('missing clock, missing order and malformed hash stay distinct', async () => {
  const { html } = await render(detail, { [detail]: { ...order, block_time_ms: null } });
  assert.match(html, /Unavailable in the block header/);
  const missing = await render(detail, {});
  assert.match(missing.html, /No confirmed FastPay order/);
  assert.deepEqual(missing.requests, [detail, '/tx/' + hash]);
  assert.deepEqual((await render('/fastpay/bad', {})).requests, []);
});

test('account separates exact main, FastPay and total PFT, including unavailable and zero', async () => {
  const path = '/account/' + account;
  const balance = async live => (await render(path, { [path]: { live, ops: [] } })).html;
  const html = await balance({ main_balance: '12500000', fastpay_balance: '32125000', total_balance: '44625000' });
  assert.match(html, /Main PFT.*12\.500000/);
  assert.match(html, /FastPay PFT.*32\.125000/);
  assert.match(html, /Total PFT.*44\.625000/);
  const partial = await balance({ balance: 12500000 });
  assert.match(partial, /Main PFT.*12\.500000/);
  assert.match(partial, /FastPay PFT.*Not available/);
  assert.match(partial, /Total PFT.*Not available/);
  const large = await balance({ fastpay_balance: '0', total_balance: '9007199254740993' });
  assert.match(large, /FastPay PFT.*0\.000000/);
  assert.match(large, /Total PFT.*9,007,199,254\.740993/);
});

test('ambiguous 96-hex links can still open a consensus operation', async () => {
  const op = { kind: 'payment', lens: 'payments', sentence: 'Consensus payment', asset_precision: {} };
  const { html } = await render(detail, { ['/tx/' + hash]: { op } });
  assert.match(html, /Consensus payment/);
  assert.doesNotMatch(html, /FastPay order/);
});

test('issued, indivisible and unknown assets never assume native units', async () => {
  const outputs = [{ amount: '123', asset: 'ABC', precision: 2 }, { amount: '9', asset: 'XYZ', precision: 0 }, { amount: '7' }];
  const { html } = await render(detail, { [detail]: { ...order, outputs } });
  assert.match(html, /1\.23 ABC/);
  assert.match(html, /9 XYZ/);
  assert.match(html, /7 atoms.*unknown asset/i);
  assert.doesNotMatch(html, / PFT/);
});

test('malformed trustline values cannot hide the main balance', async () => {
  const path = '/account/' + account;
  const lines = ['1.5', 2, 'NaN'].map((balance, i) => ({ balance, listed: true, asset_id: String(i), code: 'PFUSDC' }));
  const {html} = await render(path, { [path]: { live: { main_balance: '12500000', lines }, ops: [] } });
  assert.match(html, /Main PFT.*12\.500000/);
  assert.match(html, /PFUSDC across .*Not available/);
});
