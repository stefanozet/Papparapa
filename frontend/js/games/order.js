// Renderer for "order" activities: the same object in several sizes, to be
// tapped in the order drawn by the row of slots on top (they grow or shrink
// from left to right, so the direction needs no words).
import { sfx } from "../sound.js";
import { bindTaps, pointingHand } from "../taps.js";
import { burstFrom, clear, el, popFeedback, wait } from "../ui.js";

function buildBoard(stage, activity) {
  clear(stage);
  const wrap = el("div", "activity choice");

  const row = el("div", "stimulus slots");
  const slots = activity.answer.map((i) => {
    const slot = el("div", "slot");
    slot.style.setProperty("--size", activity.items[i].size + "rem");
    row.appendChild(slot);
    return slot;
  });

  const opts = el("div", "options");
  const buttons = activity.items.map(({ glyph, size }, i) => {
    const btn = el("button", "option", { type: "button" });
    const face = el("span", "glyph", { textContent: glyph });
    face.style.fontSize = size + "rem";
    btn.append(el("span", "num", { textContent: String(i + 1) }), face);
    opts.appendChild(btn);
    return btn;
  });

  wrap.append(row, opts);
  stage.appendChild(wrap);

  /** Move item `i` from its button to the next empty slot. */
  const place = (i, step) => {
    slots[step].textContent = activity.items[i].glyph;
    slots[step].classList.add("filled");
    buttons[i].classList.add("used");
  };
  return { buttons, place };
}

export function renderActivity(stage, activity, ctx) {
  const { buttons, place } = buildBoard(stage, activity);
  const taps = [];
  let locked = false;

  const press = async (i) => {
    if (locked || taps.includes(i)) return;
    const expected = activity.answer[taps.length];
    taps.push(i);
    if (i !== expected) {
      locked = true;
      buttons[i].classList.add("wrong");
      buttons[expected].classList.add("hint");       // show what was next
      sfx.wrong();
      await wait(700);
      ctx.fail(taps);
      return;
    }
    place(i, taps.length - 1);
    if (taps.length < activity.answer.length) {
      sfx.pad(taps.length - 1);
      return;
    }
    locked = true;
    sfx.correct();
    burstFrom(buttons[i]);
    popFeedback(stage, "⭐");
    await wait(450);
    ctx.solved(taps);
  };

  ctx.onCleanup(bindTaps(buttons, press));
}

export async function renderTutorial(stage, activity, onDone) {
  const { buttons, place } = buildBoard(stage, activity);
  const hand = pointingHand(stage);
  await wait(500);
  for (const [step, i] of activity.answer.entries()) {
    await hand.point(buttons[i]);
    place(i, step);
    await wait(350);
  }
  hand.remove();
  sfx.correct();
  popFeedback(stage, "⭐");
  await wait(600);
  onDone();
}
