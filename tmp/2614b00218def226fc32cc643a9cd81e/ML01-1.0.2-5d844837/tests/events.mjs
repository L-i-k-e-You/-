import assert from 'node:assert/strict';
import { parser, classify } from '../dashboard/local/events.ts';
const events = [];
const parse = parser((s) => events.push(JSON.parse(s)));
for (const one of ': heartbeat\r\n\r\nid: 4\r\ndata: {"id":4,\r\ndata: "title":"提交"}\r\n\r\ndata: {"id":5}\n\n')
  parse(one);
assert.deepEqual(events, [{ id: 4, title: '提交' }, { id: 5 }]);
const s = { dataEpoch: 'abc', cursor: 4, revision: 3 };
for (const [dataEpoch, eventId, entityRevision, expect] of [
  ['abc', 5, 4, 'refresh'],
  ['abc', 10, 4, 'refresh'],
  ['abc', 4, 3, 'old'],
  ['abc', 6, 3, 'old'],
  ['abc', 9, 6, 'gap'],
  ['changed', 8, 7, 'reset'],
]) {
  assert.equal(classify(s, { dataEpoch, eventId, entityRevision }), expect);
}
console.log('M07 ok · SSE CRLF/LF fragments, multiline, old revision, noncontiguous IDs, gap, new epoch');
