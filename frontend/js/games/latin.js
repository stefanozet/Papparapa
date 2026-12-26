// Renderer for "latin" activities (picture sudoku): the empty cell to fill is
// highlighted and the child taps the picture its row and column still miss.
import { showBoard } from "../board.js";
import { sfx } from "../sound.js";
import { bindTaps, endTutorial, miss, pointingHand, win } from "../taps.js";
import { clear, el, wait } from "../ui.js";

function buildBoard(stage, activity) {
  clear(stage);
  const wrap = el("div", "activity choice");
  const { node, cells } = showBoard(activity.size, activity.board, "model latin");
  const row = el("div", "options");
  const buttons = activity.options.map((glyph, i) => {
    const btn = el("button", "option", { type: "button" });
    btn.append(
      el("span", "num", { textContent: String(i + 1) }),
      el("span", "glyph", { textContent: glyph })
    );
    row.appendChild(btn);
    return btn;
  });
  wrap.append(node, row);
  stage.appendChild(wrap);

  const focus = (step) => activity.holes.forEach((hole, i) => {
    cells[hole].classList.toggle("now", i === step);
    if (i >= step) cells[hole].textContent = i === step ? "❓" : "";
  });
  const fill = (option, step) => {
    const cell = cells[activity.holes[step]];
    cell.textContent = activity.options[option];
    cell.classList.add("placed");
    focus(step + 1);
  };
  focus(0);
  return { buttons, fill };
}

export function renderActivity(stage, activity, ctx) {
  const { buttons, fill } = buildBoard(stage, activity);
  const taps = [];
  let locked = false;

  const press = (i) => {
    if (locked) return;
    const step = taps.length;
    const expected = activity.answer[step];
    taps.push(i);
    if (i !== expected) {
      locked = true;
      miss(buttons[i], buttons[expected], ctx, taps);
      return;
    }
    fill(i, step);
    if (taps.length < activity.answer.length) { sfx.match(); return; }
    locked = true;
    win(stage, buttons[i], ctx, taps);
  };

  ctx.onCleanup(bindTaps(buttons, press));
}

export async function renderTutorial(stage, activity, onDone) {
  const { buttons, fill } = buildBoard(stage, activity);
  const hand = pointingHand(stage);
  await wait(900);
  for (const [step, i] of activity.answer.entries()) {
    await hand.point(buttons[i]);
    fill(i, step);
    await wait(500);
  }
  await endTutorial(stage, hand, onDone);
}
