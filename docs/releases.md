# Releases

## Version 0.8.2

### Bug Fixes

- **Tiles place at once on load**: new tiles now appear directly in their place until the grid has shown one, instead of sliding in from the corner, so a page that fills its grid while loading no longer shifts. ([#40](https://github.com/panel-extensions/panel-tiles/pull/40))

## Version 0.8.1

### Bug Fixes

- **Tiles added during a render**: tiles added while the grid is still rendering an earlier addition now show, instead of staying hidden until the next layout change. ([#36](https://github.com/panel-extensions/panel-tiles/pull/36))
- **Grids rendered before they are on the page**: a grid rendered into a container that isn't in the document yet, as when a pane mounts a frame after its children, now waits until the container is attached before laying out. It used to raise "Container element must be an existing DOM element" and stay empty. ([#35](https://github.com/panel-extensions/panel-tiles/pull/35))

## Version 0.8.0

### New Features

- **Compact rows**: `TileGrid(compact_rows=True)` reflows rows of width-limited tiles so more fit across the grid, instead of leaving most of each row empty. ([#33](https://github.com/panel-extensions/panel-tiles/pull/33))

### Bug Fixes

- **Breakpoint preview outline**: previewing a breakpoint band marks the screen's edges quietly, and only when the band is narrower than the grid's space, instead of framing the whole grid in the primary colour. ([#32](https://github.com/panel-extensions/panel-tiles/pull/32))

## Version 0.7.0

### New Features

- **Gap**: `gap` sets the space in pixels between neighbouring tiles and between the tiles and the edge of the grid, e.g. `gap=12`. Left unset, tiles stay 20px apart and 10px from the edge as before. ([#31](https://github.com/panel-extensions/panel-tiles/pull/31))
- **Content-sized tiles follow their content**: a tile whose layout entry has no `height` is measured again whenever its content changes size, for example when text wraps onto more lines as the tile narrows or content is added after the tile was created, and the grid lays out again so the tile is not clipped and the tiles below move. Such a tile exports `"height": None` in `layout` until its height is dragged, so a saved layout keeps it content-sized. Layouts that store a height load as before. ([#31](https://github.com/panel-extensions/panel-tiles/pull/31))

## Version 0.6.1

### Bug Fixes

- Removing a grid from the page now releases it. Every removed grid used to stay registered with the Muuri layout library together with all of its views, so an app that swaps grids in and out leaked memory in the browser on every swap: about 7.6 MB per round trip for a dashboard, growing a tab to 1.8 GB over half an hour. The grid is now destroyed when its view is removed. ([#29](https://github.com/panel-extensions/panel-tiles/pull/29))

## Version 0.6.0

### New Features

- **Rows layout mode**: `layout_mode="rows"` is an opt-in alternative to the default masonry packing. Tiles fill each row left to right in list order and a row is as tall as its tallest tile, so moving or resizing one tile no longer makes unrelated tiles jump into holes further up. Dragging is decided by the edge leading the drag rather than by how much tiles overlap, so a tile passes its neighbour after a much shorter drag, including fast ones. Widening a tile in a full row moves the boundary with its neighbour like a split pane instead of pushing the following tiles onto the next row; set `row_resize="wrap"` for the overflow behaviour instead. The `layout`, `responsive_layouts` and `reference_width` formats are unchanged. ([#21](https://github.com/panel-extensions/panel-tiles/pull/21), [#23](https://github.com/panel-extensions/panel-tiles/pull/23), [#27](https://github.com/panel-extensions/panel-tiles/pull/27))
- **Column and row snapping**: `columns` and `row_height` add column lines and height steps to the resize snap targets in either layout mode. Both are off by default and widths are still stored as percentages. ([#21](https://github.com/panel-extensions/panel-tiles/pull/21))
- **Selection**: `selected` holds the index of the tile last clicked, focused, dragged or resized. On an editable grid the selected tile is outlined, including when `selected` is set from Python. The index follows its tile when `objects` changes and it resets to `None` when the tile is removed or closed. ([#21](https://github.com/panel-extensions/panel-tiles/pull/21))
- **Breakpoint control from Python**: `preview_band` sets or reads the breakpoint band being previewed and edited, and `show_breakpoint_toolbar=False` hides the built-in chips so an app can supply its own. A forced band is laid out at a width inside that band, so previewing the desktop layout on a narrow grid shows and edits the authored layout. ([#22](https://github.com/panel-extensions/panel-tiles/pull/22))
- A dashed placeholder previews where a dragged tile will land, and dragging near the edge of the window or a scrolling parent scrolls it. ([#21](https://github.com/panel-extensions/panel-tiles/pull/21))
- The card padding can be themed with the `--tile-padding` CSS variable. ([#25](https://github.com/panel-extensions/panel-tiles/pull/25))

### Bug Fixes

- A tile whose layout entry has no `height` no longer collapses when another tile has a layout entry; it keeps the size measured from its content. Tiles added after the first render are measured once their content has rendered, instead of coming out as thin strips. ([#24](https://github.com/panel-extensions/panel-tiles/pull/24))
- Turning `editable` off during a resize ends the resize where it is and clears the outlines, ghost and row marker, which previously stayed in view mode and kept following the pointer. ([#25](https://github.com/panel-extensions/panel-tiles/pull/25))
- Tiles in every grid on a page can be resized; previously only the grid rendered last could. ([#25](https://github.com/panel-extensions/panel-tiles/pull/25))
- A tile widened to its minimum width takes the room from the other tiles in its row instead of pushing the last tile onto the next row. ([#26](https://github.com/panel-extensions/panel-tiles/pull/26))
- A tile hidden with the close button is recorded as hidden in the exported layout. ([#21](https://github.com/panel-extensions/panel-tiles/pull/21))
- A drag commits the layout once instead of on every intermediate move, and a resize triggers far fewer relayouts while the pointer moves. ([#21](https://github.com/panel-extensions/panel-tiles/pull/21))

---

## Version 0.5.3

### Bug Fixes

- Removing or adding a tile no longer re-renders every tile that was in the grid when it first loaded. The grid now tells Panel which tiles it has already rendered, so the other tiles keep their plots and only reflow. ([#18](https://github.com/panel-extensions/panel-tiles/pull/18))
- Resizing a tile beside tiles stacked on top of one another now shows the fill and overflow feedback. The room left in the row counted every stacked tile separately, so it came out too small and no feedback was shown at any drag distance. ([#19](https://github.com/panel-extensions/panel-tiles/pull/19))
- The grid lays its tiles out again when its width changes without a window resize, for example when a sidebar opens or closes, instead of leaving them overlapping or spread apart. ([#20](https://github.com/panel-extensions/panel-tiles/pull/20))

---

## Version 0.5.2

### Bug Fixes

- A grid no longer stays blank for the rest of the session when another component on the page never finishes rendering, for example one removed before it mounted while switching layouts quickly. The grid now waits only for its own tiles instead of the whole page. ([#17](https://github.com/panel-extensions/panel-tiles/pull/17))
- A grid laid out while hidden (its own `visible=False`, a hidden parent or an inactive tab) now lays out its tiles again when shown, instead of leaving them stacked at the top. ([#17](https://github.com/panel-extensions/panel-tiles/pull/17))
- A tile that raises an error while rendering no longer leaves the whole grid empty; the error is logged and the other tiles render. ([#17](https://github.com/panel-extensions/panel-tiles/pull/17))

---

## Version 0.5.1

### Bug Fixes

- Dragging a tile that already fills its row slightly past the row end now shows the fill outline and row-end marker. Previously the drag snapped straight back to the tile's width without any feedback, so the forgiving resize was invisible on full rows. ([#16](https://github.com/panel-extensions/panel-tiles/pull/16))
- The bundle URL now always carries a hash of the bundle, so browsers load the new code after an upgrade instead of reusing a cached bundle from an older release. ([#16](https://github.com/panel-extensions/panel-tiles/pull/16))

---

## Version 0.5.0

### New Features

- **Forgiving resize**: Widening a tile slightly past the end of its row now snaps it to fill the remaining row space exactly instead of reflowing the row. Only dragging further than the new `overflow_tolerance` parameter (56 pixels by default, `0` for the previous behavior) reflows on release. While resizing, a subtle outline and row-end marker show when the tile fills the row, and past the tolerance a dashed preview shows the released size and the tiles that will move are outlined. Colors follow the theme through the `--tile-snap-color` and `--tile-overflow-color` CSS variables. ([#15](https://github.com/panel-extensions/panel-tiles/pull/15))

### Bug Fixes

- Resized tiles no longer jump to another row after snapping to a neighbour's edge. Widths were converted against the grid's rounded width, so on fractional container widths (sidebars, padding, browser zoom) a snapped tile came out a fraction of a pixel too wide. Stored widths are now computed against the real width and rounded down so they always fit. ([#15](https://github.com/panel-extensions/panel-tiles/pull/15))
- Resizing no longer shrinks the tile by its margins on every drag, and a height-only resize keeps the tile's width exactly. ([#15](https://github.com/panel-extensions/panel-tiles/pull/15))
- Snapping picks the nearest edge on each axis, and snapping to the grid's edge is flush instead of 10px short. ([#15](https://github.com/panel-extensions/panel-tiles/pull/15))

---

## Version 0.4.0

### New Features

- **Generated responsive layouts**: Below the width a layout was arranged at, tiles now wrap onto new lines once they would shrink below half their authored size (`wrap_shrink`), `min_col_width` or their own `min_width`, instead of shrinking proportionally. Works with or without `breakpoints`. The new `reference_width` parameter records the authoring width, and `responsive_mode="scale"` restores the previous behavior.
- The breakpoint toolbar marks the base band and bands with custom layouts, and a Reset button discards a band's custom layout. `TileGrid.reset_responsive_layout()` does the same from Python.

### Behavior Changes

- `responsive_layouts` now only holds layouts created by editing a band other than the base band. Previously every edit in AUTO mode, and every switch between bands, copied the displayed layout into the current band.
- Editing a band preview no longer overwrites `layout`.
- A band without a custom layout is generated from `layout` rather than copied from the next larger band.

---

## v0.3.0 (Upcoming)

### New Features

- **Responsive breakpoint layouts**: Define `breakpoints` (e.g. `[768, 1200]`) to author per-breakpoint tile arrangements. A toolbar appears in edit mode to switch between breakpoint views, and layouts are stored in the new `responsive_layouts` parameter. ([#278adf3](https://github.com/panel-extensions/panel-tiles/commit/278adf3))

### Bug Fixes

- Fixed tile opacity not being restored correctly after an error during drag/resize. ([#8](https://github.com/panel-extensions/panel-tiles/pull/8))

---

## v0.2.0 (2026-06-14)

### New Features

- **`min_col_width` parameter**: Set a minimum tile width in pixels. When the container is too narrow for a tile at its authored percentage, the tile responsively widens to prevent overflow without modifying the persisted layout. ([#5](https://github.com/panel-extensions/panel-tiles/pull/5))

---

## v0.1.0 (2026-06-04)

Initial release of panel-tiles, providing `TileGrid`, a draggable and resizable grid layout for Panel apps powered by Muuri and interact.js.

### Features

- Drag-and-drop tile reordering
- Resize tiles from the corner handle
- Configurable layout with percentage-based widths and pixel heights
- Close buttons with `hide` or `remove` behavior via the `close_action` parameter
- Persist user layouts to browser localStorage with `local_save`
- Read-only mode (`editable=False`) for fixed dashboards
- Dynamic add/remove of tiles at runtime
- Card-style tile appearance with configurable `elevation`
- Gap-filling layout algorithm (`fill_gaps`)
