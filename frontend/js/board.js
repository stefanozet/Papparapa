// Square boards of cells, shared by the games played on a grid.
import { el } from "./ui.js";

function board(size, cls) {
  const node = el("div", cls);
  node.style.setProperty("--side", size);
  return node;
}

/** Tappable board with number badges; returns `{ node, cells, setGlyph }`. */
export function tapBoard(size) {
  const node = board(size, "copy-board");
  const cells = Array.from({ length: size * size }, (_, i) => {
    const btn = el("button", "copy-cell", { type: "button" });
    btn.append(el("span", "num", { textContent: String(i + 1) }), el("span", "glyph"));
    node.appendChild(btn);
    return btn;
  });
  const setGlyph = (i, glyph) => {
    cells[i].querySelector(".glyph").textContent = glyph || "";
  };
  return { node, cells, setGlyph };
}

/** Board to look at only; `glyphs` holds a picture or null per cell. */
export function showBoard(size, glyphs, cls = "model") {
  const node = board(size, `copy-board ${cls}`);
  const cells = glyphs.map((glyph) => {
    const cell = el("div", "copy-cell", { textContent: glyph || "" });
    node.appendChild(cell);
    return cell;
  });
  return { node, cells };
}
