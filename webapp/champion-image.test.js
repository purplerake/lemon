import assert from 'node:assert/strict';
import test from 'node:test';
import {championReplacement} from './champion-image.js';

const base = 'https://ddragon.leagueoflegends.com/cdn/16.18.1/img/champion/';
test('known spelling, untrusted origin and non-champion slots never fetch', async t => {
    t.mock.method(globalThis, 'fetch', () => assert.fail('unexpected request'));
    assert.equal(await championReplacement(base+'FiddleSticks.png', 'FiddleSticks'), base+'Fiddlesticks.png');
    assert.equal(await championReplacement('https://example.com/icon.png', 'Oddcase'), null);
    assert.equal(await championReplacement(base+'unused.png', null), null);
});
test('one patch manifest serves concurrent recoveries and never retries an unchanged URL', async t => {
    const fetch = t.mock.method(globalThis, 'fetch', async () => ({ok: true, json: async () => ({
        data: {Oddcase: {id:'Oddcase', name:'Odd Case', image:{full:'Oddcase.png'}}},
    })}));
    const recover = () => championReplacement(base+'OddCase.png', 'Odd Case');
    assert.deepEqual(await Promise.all([recover(), recover()]), [base+'Oddcase.png', base+'Oddcase.png']);
    assert.equal(await championReplacement(base+'Oddcase.png', 'Odd Case'), null);
    assert.equal(fetch.mock.callCount(), 1);
});
