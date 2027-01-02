import re

import pytest

pytest.importorskip("playwright")

from panel.tests.util import serve_component, wait_until
from panel.ui import Column, Markdown
from playwright.sync_api import expect

from panel_tiles import TileGrid

pytestmark = pytest.mark.ui

# Records where each tile the user can see is drawn on every frame. Muuri
# moves tiles in its own animation frame callbacks, so the tiles are read in a
# ResizeObserver callback, which runs after those and right before the frame
# is painted. With `busy` set, the first frame that shows a tile blocks the
# main thread, as a large message arriving right after the grid renders does.
TRACK_TILES = """
(busy) => {
  window.tileFrames = []
  let blocked = false
  const tiles = (root, found = []) => {
    for (const el of root.querySelectorAll("*")) {
      if (el.classList.contains("muuri-grid-item")) { found.push(el) }
      if (el.shadowRoot) { tiles(el.shadowRoot, found) }
    }
    return found
  }
  const sample = () => {
    const shown = []
    for (const el of tiles(document)) {
      const rect = el.getBoundingClientRect()
      if (!rect.width || getComputedStyle(el).opacity === "0" || !el.checkVisibility()) { continue }
      shown.push({
        id: el.getAttribute("data-id"),
        x: rect.x,
        y: rect.y,
        animating: el.getAnimations().some(a => a.playState === "running"),
      })
    }
    if (shown.length) { window.tileFrames.push(shown) }
    if (busy && shown.length && !blocked) {
      blocked = true
      const end = performance.now() + busy
      while (performance.now() < end) {}
    }
  }
  const probe = document.createElement("div")
  probe.style.cssText = "position: fixed; top: 0; left: 0; height: 1px; width: 1px; visibility: hidden"
  new ResizeObserver(sample).observe(probe)
  const tick = () => {
    if (!probe.isConnected) { document.body?.append(probe) }
    probe.style.width = probe.style.width === "1px" ? "2px" : "1px"
    requestAnimationFrame(tick)
  }
  requestAnimationFrame(tick)
}
"""

FINAL_PLACES = """
() => window.tileFrames.length ? window.tileFrames[window.tileFrames.length - 1] : []
"""


def settle(page, count):
    """Waits until the last frames show `count` tiles, none of them moving."""
    places = [None]

    def settled():
        page.wait_for_timeout(200)
        last = page.evaluate(FINAL_PLACES)
        stable = len(last) == count and not any(t["animating"] for t in last) and last == places[0]
        places[0] = last
        return stable

    wait_until(settled, page)
    return {t["id"]: (t["x"], t["y"]) for t in places[0]}


def tiles_away_from(page, final):
    away = []
    for shown in page.evaluate("() => window.tileFrames"):
        for t in shown:
            x, y = final[t["id"]]
            if t["animating"] or abs(t["x"] - x) > 1 or abs(t["y"] - y) > 1:
                away.append(t)
    return away


def tiles(n):
    return [Markdown(f"Tile {i}", width=150, height=80) for i in range(n)]


@pytest.mark.parametrize("busy", [0, 1000])
def test_grid_places_tiles_without_sliding_on_first_render(page, busy):
    page.add_init_script(f"({TRACK_TILES})({busy})")
    grid = TileGrid(objects=tiles(4), local_save=False, width=400)
    serve_component(page, grid)

    final = settle(page, 4)

    assert len(set(final.values())) == 4
    assert tiles_away_from(page, final) == []


@pytest.mark.parametrize("busy", [0, 1000])
def test_grid_places_tiles_added_to_an_empty_grid_without_sliding(page, busy):
    grid = TileGrid(objects=[], local_save=False, width=400)
    serve_component(page, grid)
    expect(page.locator(".muuri-grid")).to_have_class(re.compile(r"\bmuuri\b"))
    page.evaluate(f"({TRACK_TILES})({busy})")

    grid.objects = tiles(4)
    final = settle(page, 4)

    assert len(set(final.values())) == 4
    assert tiles_away_from(page, final) == []


@pytest.mark.parametrize("busy", [0, 1000])
def test_grid_places_tiles_of_a_hidden_grid_without_sliding_when_shown(page, busy):
    grid = TileGrid(objects=tiles(4), local_save=False, width=400)
    parent = Column(grid, visible=False)
    serve_component(page, parent)
    items = page.locator(".muuri-grid-item")
    expect(items).to_have_count(4)
    wait_until(lambda: items.evaluate_all("(els) => els.map((el) => el.style.opacity)") == [""] * 4, page)
    page.evaluate(f"({TRACK_TILES})({busy})")

    parent.visible = True
    final = settle(page, 4)

    assert len(set(final.values())) == 4
    assert tiles_away_from(page, final) == []


def test_grid_animates_tiles_making_room_for_one_added_once_shown(page):
    grid = TileGrid(objects=tiles(3), local_save=False, width=400)
    serve_component(page, grid)
    page.evaluate(f"({TRACK_TILES})(0)")
    before = settle(page, 3)

    grid.insert(0, Markdown("Tile 3", width=150, height=80))
    final = settle(page, 4)

    moved = {t["id"] for t in tiles_away_from(page, final) if t["animating"]}
    assert moved == set(before)


def test_grid_animates_tiles_making_room_once_shown_through_layout(page):
    hidden = [{"index": i, "width": 30, "height": 80, "visible": False} for i in range(3)]
    grid = TileGrid(objects=tiles(3), layout=hidden, local_save=False, width=400)
    serve_component(page, grid)
    items = page.locator(".muuri-grid-item")
    expect(items).to_have_count(3)
    wait_until(lambda: items.evaluate_all("(els) => els.map((el) => el.style.opacity)") == [""] * 3, page)
    page.evaluate(f"({TRACK_TILES})(0)")

    grid.layout = [dict(spec, visible=True) for spec in hidden]
    before = settle(page, 3)
    grid.insert(0, Markdown("Tile 3", width=150, height=80))
    final = settle(page, 4)

    moved = {t["id"] for t in tiles_away_from(page, final) if t["animating"]}
    assert moved == set(before)
