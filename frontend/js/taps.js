// Shared helpers for the renderers answered with a series of taps (order,
// sort, copy): direct number keys and the tutorial's pointing hand.
import { sfx } from "./sound.js";
import { burstFrom, el, popFeedback, wait } from "./ui.js";

/**
 * Wire taps and number keys 1-9 to `press(i)`: no confirm needed, each press
 * plays immediately. Returns the function that detaches the key listener.
 */
export function bindTaps(buttons, press) {
  buttons.forEach((btn, i) => btn.addEventListener("click", () => press(i)));
  const onKey = (e) => {
    if (e.key < "1" || e.key > "9") return;
    const i = Number(e.key) - 1;
    if (i < buttons.length) { e.preventDefault(); press(i); }
  };
  window.addEventListener("keydown", onKey);
  return () => window.removeEventListener("keydown", onKey);
}

/** The tutorial hand: `await point(node)` moves it there and "taps". */
export function pointingHand(stage) {
  const hand = el("div", "hand", { textContent: "👆" });
  stage.appendChild(hand);
  return {
    async point(node) {
      const nr = node.getBoundingClientRect();
      const sr = stage.getBoundingClientRect();
      hand.style.left = nr.left - sr.left + nr.width / 2 - 12 + "px";
      hand.style.top = nr.top - sr.top + nr.height / 2 + "px";
      node.classList.add("hint");
      await wait(650);
      node.classList.remove("hint");
      sfx.tap();
    },
    remove() { hand.remove(); },
  };
}

/** Happy ending shared by the tap games: star, chime, then the next activity. */
export async function win(stage, node, ctx, answer) {
  sfx.correct();
  burstFrom(node);
  popFeedback(stage, "⭐");
  await wait(450);
  ctx.solved(answer);
}

/** Wrong tap: shake it, show the right one, close the activity. */
export async function miss(wrong, right, ctx, answer) {
  wrong.classList.add("wrong");
  if (right) right.classList.add("hint");
  sfx.wrong();
  await wait(700);
  ctx.fail(answer);
}

/** Last beat of a tutorial, once the hand has shown everything. */
export async function endTutorial(stage, hand, onDone) {
  hand.remove();
  sfx.correct();
  popFeedback(stage, "⭐");
  await wait(600);
  onDone();
}
