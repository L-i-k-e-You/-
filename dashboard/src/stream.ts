export type Point = {
  seq: number;
  step: number;
  loss: number;
  val: number;
  rate: number;
  speed: number;
  vram: number;
};
export function series(broken: boolean, steps = 720) {
  const received = new Map<number, Point>();
  let max = 0;
  function accept(point: Point, revision = 2) {
    if (revision !== 2 || point.seq <= max) return;
    received.set(point.seq, point);
    max = point.seq;
  }
  for (let seq = 1; seq <= steps / 10; seq++) {
    if (broken && seq === 33) continue;
    const loss = +(
      1 +
      1.44 * Math.exp(-seq / 27) +
      0.07 * Math.sin(seq * 0.6) +
      0.04 * Math.sin(seq * 12)
    ).toFixed(3);
    const p = {
      seq,
      step: seq * 10,
      loss,
      val: +(loss + seq / 220).toFixed(3),
      rate: +(0.0001 * (1 - seq / 120)).toFixed(6),
      speed: 18 + Math.sin(seq),
      vram: seq >= 32 ? 11.1 : 9.3,
    };
    accept(p);
    if (broken) {
      accept({ ...p, loss: 99 });
      accept({ ...p, seq: seq - 1 });
      accept({ ...p, seq: seq + 1 }, 1);
    }
  }
  return Array.from({ length: max }, (_, i) => received.get(i + 1));
}
