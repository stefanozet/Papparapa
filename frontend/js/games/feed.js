// Renderer for "feed" activities: build a quantity instead of picking it.
// ➖ and ➕ change the food in the tray, 👍 serves it: one piece per animal.
//
// Input: tap the buttons, or keys 1-3; Space/Enter serves too.
import { sfx } from "../sound.js";
import { bindTaps, endTutorial, miss, pointingHand, win } from "../taps.js";
import { clear, el, wait } from "../ui.js";

const LESS = 0, MORE = 1, SERVE = 2;

function buildBoard(stage, activity) {
  clear(stage);
  const wrap = el("div", "activity choice");

  const animals = el("div", "stimulus feed-row");
  for (let i = 0; i < activity.count; i++) {
    animals.appendChild(el("span", "token", { textContent: activity.animal }));
  }
  const tray = el("div", "feed-row feed-tray");
  tray.style.setProperty("--columns", activity.columns);

  const row = el("div", "options feed-buttons");
  const buttons = ["➖", "➕", "👍"].map((glyph, i) => {
    const btn = el("button", "option", { type: "button" });
    btn.append(
      el("span", "num", { textContent: String(i + 1) }),
      el("span", "glyph", { textContent: glyph })
    );
    row.appendChild(btn);
    return btn;
  });

  wrap.append(animals, tray, row);
  stage.appendChild(wrap);

  let amount = 0;
  const add = () => {
    if (amount >= activity.max_food) return;
    amount += 1;
    tray.appendChild(el("span", "token", { textContent: activity.food }));
  };
  const remove = () => {
    if (!amount) return;
    amount -= 1;
    tray.lastChild.remove();
  };
  while (amount < activity.given) add();
  return { buttons, tray, add, remove, amount: () => amount };
}

export function renderActivity(stage, activity, ctx) {
  const { buttons, tray, add, remove, amount } = buildBoard(stage, activity);
  let locked = false;

  const press = (i) => {
    if (locked) return;
    if (i === LESS) { sfx.miss(); remove(); return; }
    if (i === MORE) { sfx.flip(); add(); return; }
    if (!amount()) return;                    // an empty tray can't be served
    locked = true;
    if (amount() === activity.count) win(stage, tray, ctx, amount());
    else miss(tray, buttons[amount() < activity.count ? MORE : LESS], ctx, amount());
  };

  const onKey = (e) => {
    if (e.key === "Enter" || e.key === " ") { e.preventDefault(); press(SERVE); }
  };
  window.addEventListener("keydown", onKey);
  const unbind = bindTaps(buttons, press);
  ctx.onCleanup(() => { unbind(); window.removeEventListener("keydown", onKey); });
}

export async function renderTutorial(stage, activity, onDone) {
  const { buttons, add } = buildBoard(stage, activity);
  const hand = pointingHand(stage);
  await wait(600);
  for (let i = 0; i < activity.count; i++) {
    await hand.point(buttons[MORE]);
    add();
    await wait(350);
  }
  await hand.point(buttons[SERVE]);
  await endTutorial(stage, hand, onDone);
}
