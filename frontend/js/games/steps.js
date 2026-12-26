// Renderer for "steps" activities: a row of arrows moves the frog over the
// leaves; the child taps the leaf where each hop lands.
import { tapBoard } from "../board.js";
import { sfx } from "../sound.js";
import { bindTaps, endTutorial, miss, pointingHand, win } from "../taps.js";
import { clear, el, wait } from "../ui.js";

const FROG = "🐸";

function buildBoard(stage, activity) {
  clear(stage);
  const wrap = el("div", "activity choice");
  const row = el("div", "stimulus arrows");
  const arrows = activity.arrows.map((glyph) => {
    const arrow = el("span", "token", { textContent: glyph });
    row.appendChild(arrow);
    return arrow;
  });
  const { node, cells, setGlyph } = tapBoard(activity.size);
  node.classList.add("pond");
  wrap.append(row, node);
  stage.appendChild(wrap);

  let at = activity.start;
  setGlyph(at, FROG);
  const guide = (step) => {
    if (!activity.guided) return;
    arrows.forEach((a, i) => a.classList.toggle("now", i === step));
  };
  /** Hop `step` lands on `cell`. */
  const hop = (cell, step) => {
    setGlyph(at, "");
    cells[at].classList.add("visited");
    at = cell;
    setGlyph(at, FROG);
    guide(step + 1);
  };
  guide(0);
  return { cells, hop, position: () => at };
}

export function renderActivity(stage, activity, ctx) {
  const { cells, hop, position } = buildBoard(stage, activity);
  const taps = [];
  let locked = false;

  const press = (i) => {
    if (locked || i === position()) return;   // tapping the frog does nothing
    const step = taps.length;
    const expected = activity.answer[step];
    taps.push(i);
    if (i !== expected) {
      locked = true;
      miss(cells[i], cells[expected], ctx, taps);
      return;
    }
    hop(i, step);
    if (taps.length < activity.answer.length) { sfx.pad(step); return; }
    locked = true;
    win(stage, cells[i], ctx, taps);
  };

  ctx.onCleanup(bindTaps(cells, press));
}

export async function renderTutorial(stage, activity, onDone) {
  const { cells, hop } = buildBoard(stage, activity);
  const hand = pointingHand(stage);
  await wait(800);
  for (const [step, i] of activity.answer.entries()) {
    await hand.point(cells[i]);
    hop(i, step);
    await wait(600);
  }
  await endTutorial(stage, hand, onDone);
}
