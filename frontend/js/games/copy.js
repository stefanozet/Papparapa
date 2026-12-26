// Renderer for "copy" activities: a small model board on top, an empty board
// below. The objects are handed out one at a time and the child taps the cell
// where the model shows them.
import { showBoard, tapBoard } from "../board.js";
import { sfx } from "../sound.js";
import { bindTaps, pointingHand } from "../taps.js";
import { burstFrom, clear, el, popFeedback, wait } from "../ui.js";

function buildBoard(stage, activity) {
  clear(stage);
  const wrap = el("div", "activity choice");

  const model = showBoard(activity.size, activity.model).node;
  const inHand = el("div", "copy-hand");

  const { node: board, cells, setGlyph } = tapBoard(activity.size);

  wrap.append(model, inHand, board);
  stage.appendChild(wrap);

  const show = (step) => { inHand.textContent = activity.tokens[step] || "✅"; };
  const place = (cell, step) => {
    setGlyph(cell, activity.tokens[step]);
    cells[cell].classList.add("placed");
    show(step + 1);
  };
  show(0);
  return { cells, place };
}

/** Free cell where the model shows the object of this step. */
const targetOf = (activity, taps, step) =>
  activity.model.findIndex((g, i) => g === activity.tokens[step] && !taps.includes(i));

export function renderActivity(stage, activity, ctx) {
  const { cells, place } = buildBoard(stage, activity);
  const taps = [];
  let locked = false;

  const press = async (i) => {
    if (locked || taps.includes(i)) return;
    const step = taps.length;
    if (activity.model[i] !== activity.tokens[step]) {
      locked = true;
      cells[i].classList.add("wrong");
      cells[targetOf(activity, taps, step)].classList.add("hint");
      sfx.wrong();
      await wait(700);
      ctx.fail([...taps, i]);
      return;
    }
    taps.push(i);
    place(i, step);
    if (taps.length < activity.tokens.length) {
      sfx.match();
      return;
    }
    locked = true;
    sfx.correct();
    burstFrom(cells[i]);
    popFeedback(stage, "⭐");
    await wait(450);
    ctx.solved(taps);
  };

  ctx.onCleanup(bindTaps(cells, press));
}

export async function renderTutorial(stage, activity, onDone) {
  const { cells, place } = buildBoard(stage, activity);
  const hand = pointingHand(stage);
  const taps = [];
  await wait(700);
  for (let step = 0; step < activity.tokens.length; step++) {
    const cell = targetOf(activity, taps, step);
    await hand.point(cells[cell]);
    taps.push(cell);
    place(cell, step);
    await wait(500);
  }
  hand.remove();
  sfx.correct();
  popFeedback(stage, "⭐");
  await wait(600);
  onDone();
}
