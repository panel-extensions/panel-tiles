import pytest

pytest.importorskip("playwright")

from panel import Column
from panel.pane import Markdown
from panel.tests.util import serve_component, wait_until
from playwright.sync_api import expect

from panel_tiles import TileGrid

pytestmark = pytest.mark.ui


def settled_box(page, locator):
    boxes = [None]

    def stable():
        box = locator.bounding_box()
        same = box is not None and box == boxes[0]
        boxes[0] = box
        page.wait_for_timeout(100)
        return same

    wait_until(stable, page)
    return boxes[0]


def item_boxes(page, items):
    return [settled_box(page, items.nth(i)) for i in range(items.count())]


LONG_TEXT = " ".join(["Words that wrap onto more lines as their tile narrows."] * 12)


def gap_grid(**params):
    return TileGrid(
        objects=[Markdown(f"Tile {i}") for i in range(3)],
        layout=[
            {"index": 0, "width": 50, "height": 80, "visible": True},
            {"index": 1, "width": 50, "height": 80, "visible": True},
            {"index": 2, "width": 100, "height": 80, "visible": True},
        ],
        editable=False,
        local_save=False,
        responsive_mode="scale",
        sizing_mode="stretch_width",
        **params,
    )


def spacing(page):
    grid = settled_box(page, page.locator(".muuri-grid"))
    first, second, third = item_boxes(page, page.locator(".muuri-grid-item"))
    return {
        "left": first["x"] - grid["x"],
        "between": second["x"] - (first["x"] + first["width"]),
        "right": grid["x"] + grid["width"] - (second["x"] + second["width"]),
        "top": first["y"] - grid["y"],
        "below": third["y"] - (first["y"] + first["height"]),
        "bottom": grid["y"] + grid["height"] - (third["y"] + third["height"]),
    }


def assert_spacing(page, between, edge):
    def matches():
        gaps = spacing(page)
        expected = {"left": edge, "right": edge, "top": edge, "bottom": edge, "between": between, "below": between}
        return all(abs(gaps[k] - v) <= 1 for k, v in expected.items())

    # Each attempt waits for four boxes to settle.
    wait_until(matches, page, timeout=10000)


@pytest.mark.parametrize("viewport", [390, 1024, 1440])
def test_gap_between_tiles_and_at_grid_edge(page, viewport):
    page.set_viewport_size({"width": viewport, "height": 900})
    serve_component(page, gap_grid(gap=12))
    expect(page.locator(".muuri-grid-item")).to_have_count(3)

    assert_spacing(page, between=12, edge=12)
    assert page.evaluate("() => document.documentElement.scrollWidth <= window.innerWidth")


def test_gap_unset_keeps_default_spacing(page):
    page.set_viewport_size({"width": 1024, "height": 900})
    serve_component(page, gap_grid())
    expect(page.locator(".muuri-grid-item")).to_have_count(3)

    assert_spacing(page, between=20, edge=10)


def test_gap_zero_packs_tiles_flush(page):
    page.set_viewport_size({"width": 1024, "height": 900})
    serve_component(page, gap_grid(gap=0))
    expect(page.locator(".muuri-grid-item")).to_have_count(3)

    assert_spacing(page, between=0, edge=0)


def test_gap_change_relays_out_tiles(page):
    page.set_viewport_size({"width": 1024, "height": 900})
    grid = gap_grid(gap=12)
    serve_component(page, grid)
    expect(page.locator(".muuri-grid-item")).to_have_count(3)
    assert_spacing(page, between=12, edge=12)

    grid.gap = 30
    assert_spacing(page, between=30, edge=30)

    grid.gap = None
    assert_spacing(page, between=20, edge=10)


def assert_not_clipped(page, item):
    wait_until(lambda: item.evaluate("el => el.scrollHeight <= el.clientHeight + 1"), page)


def test_content_sized_tile_grows_with_appended_content(page):
    text = Markdown("Short")
    grid = TileGrid(objects=[text, Markdown("Below")], layout=[{"width": 100}, {"width": 100, "height": 60}], editable=False, local_save=False, width=600)
    serve_component(page, grid)
    items = page.locator(".muuri-grid-item")
    expect(items).to_have_count(2)
    before, _ = item_boxes(page, items)

    text.object = "\n\n".join(f"Paragraph {i}" for i in range(12))

    wait_until(lambda: settled_box(page, items.nth(0))["height"] > before["height"] + 100, page)
    assert_not_clipped(page, items.nth(0))
    first, second = item_boxes(page, items)
    assert second["y"] >= first["y"] + first["height"]

    text.object = "Short"
    wait_until(lambda: abs(settled_box(page, items.nth(0))["height"] - before["height"]) <= 1, page)


def test_content_sized_tile_grows_when_text_wraps(page):
    page.set_viewport_size({"width": 1440, "height": 900})
    grid = TileGrid(
        objects=[Markdown(LONG_TEXT), Markdown("Below")],
        layout=[{"width": 100}, {"width": 100, "height": 60}],
        editable=False,
        local_save=False,
        sizing_mode="stretch_width",
    )
    serve_component(page, grid)
    items = page.locator(".muuri-grid-item")
    expect(items).to_have_count(2)
    wide, _ = item_boxes(page, items)

    page.set_viewport_size({"width": 390, "height": 900})

    wait_until(lambda: settled_box(page, items.nth(0))["height"] > wide["height"] * 2, page)
    assert_not_clipped(page, items.nth(0))
    first, second = item_boxes(page, items)
    assert second["y"] >= first["y"] + first["height"]


def test_tile_with_explicit_height_is_not_remeasured(page):
    text = Markdown("Short")
    grid = TileGrid(objects=[text], layout=[{"width": 100, "height": 100}], editable=False, local_save=False, width=600)
    serve_component(page, grid)
    items = page.locator(".muuri-grid-item")
    wait_until(lambda: items.nth(0).evaluate("el => el.style.height") == "100px", page)

    text.object = "\n\n".join(f"Paragraph {i}" for i in range(12))
    page.wait_for_timeout(500)

    assert items.nth(0).evaluate("el => el.style.height") == "100px"


def test_content_sized_tile_exports_no_height(page):
    grid = TileGrid(objects=[Markdown("A"), Markdown("B")], layout=[{"width": 50}, {"width": 50, "height": 120}], local_save=False, width=600)
    serve_component(page, grid)
    items = page.locator(".muuri-grid-item")
    expect(items).to_have_count(2)
    settled_box(page, items.nth(1))

    # Any edit commits the layout; dragging the second tile's resize handle downwards is one.
    handle = items.nth(1).locator(".muuri-handle.resize")
    box = handle.bounding_box()
    page.mouse.move(box["x"] + 8, box["y"] + 8)
    page.mouse.down()
    page.mouse.move(box["x"] + 8, box["y"] + 48, steps=5)
    page.mouse.up()

    wait_until(lambda: grid.layout and grid.layout[1]["height"] > 120, page)
    assert grid.layout[0]["height"] is None


def drag_resize_handle(page, item, dx, dy):
    box = item.locator(".muuri-handle.resize").bounding_box()
    x, y = box["x"] + 8, box["y"] + 8
    page.mouse.move(x, y)
    page.mouse.down()
    page.mouse.move(x + dx, y + dy, steps=5)
    page.mouse.up()


def test_height_drag_gives_a_content_sized_tile_a_height(page):
    grid = TileGrid(objects=[Markdown("A")], layout=[{"width": 50}], local_save=False, width=600)
    serve_component(page, grid)
    item = page.locator(".muuri-grid-item").first
    settled_box(page, item)

    drag_resize_handle(page, item, 0, 50)

    wait_until(lambda: grid.layout and grid.layout[0].get("height") is not None, page)
    height = grid.layout[0]["height"]

    # An explicit height no longer follows the content.
    grid.objects[0].object = "\n\n".join(f"Paragraph {i}" for i in range(12))
    page.wait_for_timeout(500)
    assert abs(settled_box(page, item)["height"] - height) <= 1


def test_width_drag_keeps_a_tile_content_sized(page):
    # The tall neighbour's bottom edge is within snapping range of A's, so the
    # sideways drag snaps A's height without the pointer moving vertically.
    grid = TileGrid(
        objects=[Markdown("A"), Markdown("B")],
        layout=[{"width": 30}, {"width": 40, "height": 120}],
        local_save=False,
        width=1000,
    )
    serve_component(page, grid)
    items = page.locator(".muuri-grid-item")
    expect(items).to_have_count(2)
    before = settled_box(page, items.nth(0))

    drag_resize_handle(page, items.nth(0), 60, 0)

    wait_until(lambda: grid.layout and grid.layout[0]["width"] > 30, page)
    assert grid.layout[0]["height"] is None
    wait_until(lambda: abs(settled_box(page, items.nth(0))["height"] - before["height"]) <= 1, page)


def test_row_fitting_uses_the_measured_height_of_content_sized_tiles(page):
    # A is far shorter than the 200px assumed for a tile without a height, so C
    # starts a row of its own under B and keeps its authored width.
    grid = TileGrid(
        objects=[Markdown("A", min_width=400), Markdown("B"), Markdown("C")],
        layout=[{"width": 30}, {"width": 70, "height": 100}, {"width": 70, "height": 100}],
        editable=False,
        local_save=False,
        responsive_mode="scale",
        width=1000,
    )
    serve_component(page, grid)
    items = page.locator(".muuri-grid-item")
    expect(items).to_have_count(3)
    item_boxes(page, items)

    c = items.nth(2)
    assert c.evaluate("el => el.style.width") == "calc(70% - 20px)"
    assert c.get_attribute("data-fit-width") is None


# Counts the targets observed by ResizeObservers inside a TileGrid.
COUNT_GRID_OBSERVERS = """
window.__gridObserved = 0
const inGrid = (el) => !!(el.classList?.contains("muuri-grid") || el.closest?.(".muuri-grid"))
const Base = window.ResizeObserver
window.ResizeObserver = class extends Base {
  constructor(callback) { super(callback); this.__targets = new Set() }
  observe(target, options) {
    if (inGrid(target) && !this.__targets.has(target)) { this.__targets.add(target); window.__gridObserved++ }
    return super.observe(target, options)
  }
  unobserve(target) {
    if (this.__targets.delete(target)) { window.__gridObserved-- }
    return super.unobserve(target)
  }
  disconnect() {
    window.__gridObserved -= this.__targets.size
    this.__targets.clear()
    return super.disconnect()
  }
}
"""


def test_removed_grids_release_their_observers(page):
    page.add_init_script(COUNT_GRID_OBSERVERS)
    layout = Column(Markdown("Start"))
    serve_component(page, layout)
    expect(page.locator(".markdown").first).to_be_visible()

    for i in range(5):
        layout.objects = [TileGrid(objects=[Markdown(f"Tile {j}") for j in range(3)], editable=False, local_save=False, width=600)]
        expect(page.locator(".muuri-grid-item")).to_have_count(3)
        wait_until(lambda: page.evaluate("() => window.__gridObserved") >= 4, page)
        layout.objects = [Markdown(f"Removed {i}")]
        expect(page.locator(".muuri-grid")).to_have_count(0)
        wait_until(lambda: page.evaluate("() => window.__gridObserved") == 0, page)


def test_removed_tiles_release_their_observers(page):
    page.add_init_script(COUNT_GRID_OBSERVERS)
    grid = TileGrid(objects=[Markdown(f"Tile {j}") for j in range(3)], editable=False, local_save=False, width=600)
    serve_component(page, grid)
    expect(page.locator(".muuri-grid-item")).to_have_count(3)
    wait_until(lambda: page.evaluate("() => window.__gridObserved") >= 4, page)
    with_three = page.evaluate("() => window.__gridObserved")

    grid.objects = grid.objects[:1]
    expect(page.locator(".muuri-grid-item")).to_have_count(1)

    wait_until(lambda: page.evaluate("() => window.__gridObserved") == with_three - 2, page)
