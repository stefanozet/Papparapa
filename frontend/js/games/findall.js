// Renderer for "findall" activities: tap every cell showing one of the cue
// pictures, in any order. The board is done when none is left.
import { tapBoard } from "../board.js";
import { sfx } from "../sound.js";
import { bindTaps, endTutorial, miss, pointingHand, win } from "../taps.js";
import { clear, el, wait } from "../ui.js";

function buildBoard(stage, activity) {
  clear(stage);
  const wrap = el("div", "activity choice");
  const cue = el("div", "stimulus big-cue");
  activity.cues.forEach((t) => cue.appendChild(el("span", "token", { textContent: t })));
  const { node, cells, setGlyph } = tapBoard(activity.size);
  activity.board.forEach((glyph, i) => setGlyph(i, glyph));
  wrap.append(cue, node);
  stage.appendChild(wrap);
  const wanted = cells.map((_, i) => i).filter((i) => activity.cues.includes(activity.board[i]));
  return { cells, wanted };
}

export function renderActivity(stage, activity, ctx) {
  const { cells, wanted } = buildBoard(stage, activity);
  const taps = [];
  let locked = false;

  const press = (i) => {
    if (locked || taps.includes(i)) return;
    if (!wanted.includes(i)) {
      locked = true;
      miss(cells[i], cells[wanted.find((w) => !taps.includes(w))], ctx, [...taps, i]);
      return;
    }
    taps.push(i);
    cells[i].classList.add("placed");
    if (taps.length < wanted.length) { sfx.match(); return; }
    locked = true;
    win(stage, cells[i], ctx, taps);
  };

  ctx.onCleanup(bindTaps(cells, press));
}

export async function renderTutorial(stage, activity, onDone) {
  const { cells, wanted } = buildBoard(stage, activity);
  const hand = pointingHand(stage);
  await wait(600);
  for (const i of wanted) {
    await hand.point(cells[i]);
    cells[i].classList.add("placed");
    await wait(400);
  }
  await endTutorial(stage, hand, onDone);
}
