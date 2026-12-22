export function parser(apply: (data: string) => void) {
  let buf = '',
    fields: string[] = [];
  return (part: string) => {
    buf += part;
    let index;
    while ((index = buf.search(/[\r\n]/)) >= 0) {
      if (buf[index] === '\r' && index === buf.length - 1) break;
      const line = buf.slice(0, index);
      buf = buf.slice(index + (buf.slice(index, index + 2) === '\r\n' ? 2 : 1));
      if (!line) {
        if (fields.length) apply(fields.join('\n'));
        fields = [];
      } else if (line.startsWith('data:')) fields.push(line.slice(5).replace(/^ /, ''));
    }
    if (buf.length > 65536) throw Error('事件格式异常');
  };
}
export function classify(
  s: { dataEpoch: string; cursor: number; revision: number },
  e: { dataEpoch: string; eventId: number; entityRevision: number },
) {
  if (e.dataEpoch !== s.dataEpoch) return 'reset';
  if (e.eventId <= s.cursor || e.entityRevision <= s.revision) return 'old';
  return e.entityRevision === s.revision + 1 ? 'refresh' : 'gap';
}
