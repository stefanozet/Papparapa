// Shared helpers for the renderers answered with a series of taps (order,
// sort, copy): direct number keys and the tutorial's pointing hand.
import { sfx } from "./sound.js";
import { el, wait } from "./ui.js";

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
