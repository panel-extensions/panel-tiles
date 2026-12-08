# Reference: TileGrid

`TileGrid` is a draggable, resizable grid layout component for Panel applications. It wraps [Muuri](https://muuri.dev/) for drag-and-drop reordering and [interact.js](https://interactjs.io/) for resize handles, giving users full control over tile arrangement.

```python
from panel_tiles import TileGrid
```

## Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `objects` | `list` | `[]` | Panel components displayed as tiles in the grid. |
| `breakpoints` | `list[int]` | `[]` | Pixel-width thresholds defining responsive bands (e.g. `[768, 1200]`). When set with `editable=True`, a toolbar appears for authoring per-breakpoint layouts. |
| `editable` | `bool` | `True` | Whether tiles can be dragged and resized by the user. |
| `layout` | `list[dict]` | `[]` | Layout specification for each tile. Each entry is a dict with keys `width` (percent), `height` (pixels), `visible` (bool), and `index` (position). Applied on initial render and when updated programmatically. |
| `close_action` | `None \| "hide" \| "remove"` | `None` | Controls the close button behavior. `None` hides the close button entirely. `"hide"` hides the tile visually (it remains in `objects`). `"remove"` deletes the tile from `objects` on the server. |
| `gap` | `int \| None` | `None` | Space in pixels between neighbouring tiles and between the tiles and the edge of the grid, e.g. `12`. An int sets both spacings to the same value. `None` keeps tiles 20px apart and 10px from the edge. |
| `fill_gaps` | `bool` | `True` | Whether Muuri should fill gaps in the grid layout when items are different sizes. |
| `local_save` | `bool` | `False` | Persist user layout changes to `localStorage` so they survive page refreshes. Requires `name` to be set for unique identification. |
| `min_col_width` | `int` | `None` | Minimum tile width in pixels. When the container is too narrow for a tile at its authored percentage, the tile is responsively widened, taking the room from the other tiles in its row where they have it. The persisted layout is unaffected. |
| `overflow_tolerance` | `int` | `56` | How far in pixels a tile may be dragged past the end of its row while resizing before the row reflows. Within this distance the tile snaps to fill the remaining row space exactly. `0` reflows as soon as the row overflows. Does not apply to resizes that split a row with a neighbour (see `row_resize`). |
| `row_resize` | `"split" \| "wrap"` | `"split"` | How resizing a tile's width treats its neighbours when `layout_mode="rows"`. `"split"` moves the boundary with the tile flush against its right edge, so the neighbour shrinks or grows and the row stays full. Pulling the edge to the row end makes the tile take the whole row on release, and the last tile in a row still overflows. `"wrap"` lets the tile grow past the row end and reflows the row on release. No effect in masonry mode. |
| `name` | `str` | `""` | Unique identifier for the grid, used as the `localStorage` key when `local_save=True`. Required when multiple grids exist on the same page. |
| `responsive_layouts` | `dict` | `{}` | Dict mapping breakpoint labels (e.g. `"xs"`, `"sm"`, `"md"`) to layout lists. Auto-populated as users arrange tiles at different breakpoint views. Can also be set programmatically. |

## Layout Specification

Each entry in the `layout` list corresponds to a tile by position:

```python
layout = [
    {"width": 50, "height": 300, "visible": True},
    {"width": 50, "height": 300, "visible": True},
]
```

- **`width`** (float): Percentage of the grid container width (1-100).
- **`height`** (float | None): Height in pixels. If omitted or `None`, the tile is sized to its content and follows it: it is measured again when its content grows or shrinks, for example when text wraps as the tile narrows, and the tiles below move with it. Such a tile exports `"height": None` in `layout` until its height is dragged, which gives it an explicit height. Dragging only its width keeps it content-sized.
- **`visible`** (bool): Whether the tile is shown. Hidden tiles remain in `objects` but are not rendered in the grid.
- **`index`** (int): The sort position of the tile.

When `layout` is empty, tiles auto-size based on their content dimensions and the `width`/`height` parameters of child components.

## Responsive Breakpoints

When `breakpoints` is set (e.g. `[768, 1200]`), the grid supports per-breakpoint layouts. The thresholds divide the viewport into bands labeled sequentially: `xs`, `sm`, `md`, `lg`, `xl`, `xxl`.

For example, `breakpoints=[768, 1200]` creates:

| Band | Width range |
|------|-------------|
| `xs` | < 768px |
| `sm` | 768 - 1200px |
| `md` | > 1200px |

When `editable=True`, a toolbar with breakpoint chips appears above the grid. Selecting a chip constrains the grid container to that breakpoint's max width so you can visually author the layout for that viewport. Edits are saved to `responsive_layouts` under the active breakpoint's label. The "AUTO" chip returns to natural width and automatically applies the correct layout as the viewport resizes.

If no layout has been authored for a breakpoint, the grid seeds from the nearest larger breakpoint's layout (or falls back to the default `layout`).

## Layout Precedence

When `local_save=True`, the priority on page load is:

1. Saved layout from `localStorage` (user customizations)
2. Explicit `layout` parameter (developer default)
3. Auto-sizing from content

A programmatic update to `layout` (from the server) overwrites the saved `localStorage` value, resetting user customizations.

When responsive breakpoints are configured, the precedence for a given viewport width is:

1. Saved responsive layout from `localStorage` for the active band
2. `responsive_layouts[band]` from the server
3. Layout from the nearest larger breakpoint
4. The default `layout`

## Methods

`TileGrid` inherits from `ListLike`, so you can manipulate tiles dynamically:

- `grid.append(component)` - Add a tile to the end
- `grid.insert(index, component)` - Insert a tile at a position
- `grid.pop(index)` - Remove and return a tile
- `grid[index]` - Access a tile by index
- `grid.clear_local_save()` - Clear the saved layout from the browser's `localStorage`

## Sizing

The grid container itself accepts standard Panel sizing parameters (`width`, `height`, `sizing_mode`, `min_height`, `max_height`, etc.). Tiles within the grid are sized either by the `layout` spec or by intrinsic content dimensions.

When no `layout` is provided, tiles compute their initial width from:

1. The child component's `width` parameter (if set)
2. Explicit pixel widths in the child's inline styles
3. The rendered bounding box width

Similarly for height. The tile width is expressed as a percentage of the container, while height is always in pixels.
