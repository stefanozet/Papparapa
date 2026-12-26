// Renderer for "sort" activities: objects come up one at a time and the child
// taps the basket each belongs to. Two example pictures on every basket tell
// what it holds.
import { sfx } from "../sound.js";
import { bindTaps, pointingHand } from "../taps.js";
import { burstFrom, clear, el, popFeedback, wait } from "../ui.js";

function buildBoard(stage, activity) {
  clear(stage);
  const wrap = el("div", "activity choice");

  const cue = el("div", "stimulus");
  const current = el("span", "token sort-item");
  cue.appendChild(current);
  // One dot per object: how many are left to sort.
  const dots = el("div", "sort-dots");
  activity.items.forEach(() => dots.appendChild(el("span")));

  const row = el("div", "options");
  const contents = [];
  const baskets = activity.baskets.map((examples, i) => {
    const btn = el("button", "option basket", { type: "button" });
    const inside = el("div", "basket-content");
    btn.append(
      el("span", "num", { textContent: String(i + 1) }),
      el("div", "basket-label", { textContent: examples.join("") }),
      el("div", "basket-face", { textContent: "🧺" }),
      inside
    );
    contents.push(inside);
    row.appendChild(btn);
    return btn;
  });

  wrap.append(cue, dots, row);
  stage.appendChild(wrap);

  const show = (step) => {
    current.textContent = activity.items[step] || "✅";
    current.classList.remove("enter");
    void current.offsetWidth;                          // restart the animation
    current.classList.add("enter");
  };
  const drop = (basket, step) => {
    contents[basket].appendChild(el("span", null, { textContent: activity.items[step] }));
    dots.children[step].classList.add("done");
    show(step + 1);
  };
  show(0);
  return { baskets, drop };
}

export function renderActivity(stage, activity, ctx) {
  const { baskets, drop } = buildBoard(stage, activity);
  const taps = [];
  let locked = false;

  const press = async (i) => {
    if (locked) return;
    const step = taps.length;
    const expected = activity.answer[step];
    taps.push(i);
    if (i !== expected) {
      locked = true;
      baskets[i].classList.add("wrong");
      baskets[expected].classList.add("hint");
      sfx.wrong();
      await wait(700);
      ctx.fail(taps);
      return;
    }
    drop(i, step);
    if (taps.length < activity.items.length) {
      sfx.match();
      return;
    }
    locked = true;
    sfx.correct();
    burstFrom(baskets[i]);
    popFeedback(stage, "⭐");
    await wait(450);
    ctx.solved(taps);
  };

  ctx.onCleanup(bindTaps(baskets, press));
}

export async function renderTutorial(stage, activity, onDone) {
  const { baskets, drop } = buildBoard(stage, activity);
  const hand = pointingHand(stage);
  await wait(700);
  for (const [step, i] of activity.answer.entries()) {
    await hand.point(baskets[i]);
    drop(i, step);
    await wait(600);
  }
  hand.remove();
  sfx.correct();
  popFeedback(stage, "⭐");
  await wait(600);
  onDone();
}
