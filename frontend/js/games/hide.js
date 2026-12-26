// Renderer for "hide" activities: the animals show for activity.peek_ms, then
// bushes cover the whole board and the child finds the asked ones.
import { tapBoard } from "../board.js";
import { sfx } from "../sound.js";
import { bindTaps, endTutorial, miss, pointingHand, win } from "../taps.js";
import { clear, el, wait } from "../ui.js";

const BUSH = "🌳";

function buildBoard(stage, activity) {
  clear(stage);
  const wrap = el("div", "activity choice");
  const cue = el("div", "copy-hand", { textContent: "👀" });
  const { node, cells, setGlyph } = tapBoard(activity.size);
  activity.board.forEach((glyph, i) => setGlyph(i, glyph));
  wrap.append(cue, node);
  stage.appendChild(wrap);

  const ask = (step) => { cue.textContent = activity.asked[step] || "✅"; };
  const cover = () => {
    cells.forEach((cell, i) => { setGlyph(i, BUSH); cell.classList.add("covered"); });
    ask(0);
  };
  const uncover = (i) => {
    setGlyph(i, activity.board[i]);
    cells[i].classList.remove("covered");
  };
  const found = (i, step) => {
    uncover(i);
    cells[i].classList.add("placed");
    ask(step + 1);
  };
  return { cells, cover, uncover, found };
}

export function renderActivity(stage, activity, ctx) {
  const { cells, cover, uncover, found } = buildBoard(stage, activity);
  const taps = [];
  let locked = true;                          // no taps while peeking
  let alive = true;

  const press = (i) => {
    if (locked || taps.includes(i)) return;
    const step = taps.length;
    const expected = activity.answer[step];
    taps.push(i);
    if (i !== expected) {
      locked = true;
      uncover(i);
      uncover(expected);
      miss(cells[i], cells[expected], ctx, taps);
      return;
    }
    found(i, step);
    if (taps.length < activity.answer.length) { sfx.match(); return; }
    locked = true;
    win(stage, cells[i], ctx, taps);
  };

  const unbind = bindTaps(cells, press);
  ctx.onCleanup(() => { alive = false; unbind(); });

  sfx.peek();
  wait(activity.peek_ms).then(() => {
    if (!alive) return;                       // the game timer fired mid-peek
    cover();
    locked = false;
  });
}

export async function renderTutorial(stage, activity, onDone) {
  const { cells, cover, found } = buildBoard(stage, activity);
  sfx.peek();
  await wait(activity.peek_ms);
  cover();
  const hand = pointingHand(stage);
  await wait(700);
  for (const [step, i] of activity.answer.entries()) {
    await hand.point(cells[i]);
    found(i, step);
    await wait(500);
  }
  await endTutorial(stage, hand, onDone);
}
