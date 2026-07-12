# Performance (Kotlin + XML/Views)

> **Android-native (Kotlin + XML/Views) supplement** to `skills/performance/SKILL.md`. Read the generic skill first; this file holds the Android View-system stack choices, APIs, and gotchas. Single-platform Android; UI is the Android View toolkit (XML layouts).
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Flatten the view hierarchy

Layout and measure cost grows with depth. Use **ConstraintLayout** to express complex UIs in a single
flat level instead of nested `LinearLayout`/`RelativeLayout`. Avoid **nested weights** especially —
weighted `LinearLayout` inside weighted `LinearLayout` forces multiple measure passes; use ConstraintLayout
chains/percent guidelines instead. Delete wrapper `ViewGroup`s that exist only to hold one child.

## Inflate less, and lazily

- `<merge>` as a layout root that will be `<include>`d — it splices children straight into the parent,
  dropping a redundant container level.
- `<include>` to reuse a layout without copy-paste (and keep the tree consistent).
- **`ViewStub`** for views that are rarely shown (empty states, error banners, expandable panels): a
  zero-size placeholder that inflates its real layout only on `stub.inflate()` / `isVisible = true`
  (why: nothing is measured/drawn until first use). It's one-shot — after inflation the stub is gone.

## Reduce overdraw

Overdraw is the GPU painting the same pixel several times. The usual culprit is redundant backgrounds —
a window background under an opaque container background under an item background. Strip backgrounds that
something on top fully covers; drop `android:background` on the theme's content root when a full-bleed
child already paints. Verify with **Debug GPU overdraw** (Developer options) — aim for mostly no-tint /
light blue, not red.

## RecyclerView done right

- `ListAdapter` + **`DiffUtil`** for granular animated updates; **never** `notifyDataSetChanged()` for
  content changes (it rebinds everything and loses animations).
- Stable, lean `ViewHolder`s: inflate + find/bind once, keep `onBindViewHolder` allocation-free, and
  set `setHasStableIds(true)` where identity is real.
- `recyclerView.setHasFixedSize(true)` when item changes don't resize the list (skips a relayout).
- Share a `RecycledViewPool` across lists with identical view types (e.g. nested horizontal carousels),
  and lean on the built-in prefetch (keep item binding cheap so prefetch actually helps).
- For paged data, back it with Paging 3's `PagingDataAdapter` (see `data-fetching.md`).

## Draw & measure hot paths

`onDraw` and `onBindViewHolder` run per frame/per item — **no allocations** there (no `new Paint()`,
no `Rect`, no autoboxing, no `String` building). Allocate in the constructor and reuse. Do no I/O,
inflation, or bitmap decode on the main thread.

## Profile, don't guess

Measure with **Layout Inspector** (hierarchy depth), the **GPU-overdraw** debug view, and
**Perfetto**/Systrace for jank and dropped frames. For repeatable numbers write a **Macrobenchmark**
test and ship a **Baseline Profile** — these apply to View apps just as they do to Compose, improving
cold start and scroll jank by pre-compiling hot paths.

## Anti-patterns

- Deeply nested `LinearLayout`/`RelativeLayout` and nested weights instead of a flat ConstraintLayout.
- Always-inflated empty/error views that a `ViewStub` should defer.
- Redundant stacked backgrounds causing overdraw; never checking the GPU-overdraw view.
- `notifyDataSetChanged()`, or allocating in `onBindViewHolder`/`onDraw`.
- Judging performance by feel instead of Perfetto/Macrobenchmark numbers.

## Checklist

- [ ] Flat ConstraintLayout hierarchies; no nested weights; `<merge>`/`<include>`/`ViewStub` used
- [ ] Overdraw checked in the GPU-overdraw debug view; redundant backgrounds stripped
- [ ] RecyclerView uses `ListAdapter`/`DiffUtil`, `setHasFixedSize`, pooling; no `notifyDataSetChanged`
- [ ] No allocations in `onDraw`/`onBind`; profiled with Layout Inspector/Perfetto; Baseline Profile shipped
