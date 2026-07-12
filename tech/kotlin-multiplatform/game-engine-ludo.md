
# Game Engine (Ludo domain)

> **Project-specific example** (an offline Ludo board game built in Kotlin Multiplatform / Compose). This is what a good project-level domain skill looks like — copy the *pattern* into your own project's `.claude/skills/`, not the content. The generic principles live in `skills/domain-core/SKILL.md`.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## What this app actually is

A **single-screen, offline Ludo board game** — not a networked CRUD app. There is **no backend,
no auth, no server state, no push, no offline sync**. So most of the golden-stack skills
(networking-api, data-fetching, authentication, push-notifications) **do not apply** to the core.
Ignore the instinct to add a Ktor client or repository layer; this app's complexity is
**deterministic game rules + pixel-exact geometry**, and that is what this skill governs.

> **Planned (not yet started):** online multiplayer over **Socket.IO** (via the `kmp-socketio`
> client) will come after core gameplay is complete — conventions are pre-decided in
> skills/realtime-sockets/SKILL.md. Until that feature formally starts (`/prd` → `/design` →
> `/build`), do **not** add any networking scaffolding. The pure-core rule below is what makes the
> engine reusable server-side (on a JVM/Ktor server) when that day comes.

Everything lives in one feature slice: `feature/gameboard/` (under
`shared/src/commonMain/kotlin/com/ludo/kinetic/`), split into pure logic (`board/`, `engine/`,
`turn/`), domain models (`domain/`), state + orchestration (`presentation/`), and presentation
(`ui/`).

## The cardinal rule: a pure core with no Compose/platform

`board/`, `engine/`, and `turn/` are **pure Kotlin with zero Compose / platform / ViewModel /
coroutine imports**. They live in `commonMain` and depend only on the Kotlin stdlib + the domain
models. Every file's header doc says so (`// Pure: no Compose/platform imports`) — keep that true.
Pure means:

- **Functions take inputs and return new values.** No mutation — `data class` + `copy()`
  (`token.copy(index = next)`), never reassign a parameter or mutate a `MutableList` that escapes.
- **No hidden state, no side effects, no `kotlin.random.Random` or `Clock.System.now()` reached for
  directly** in a rule. Randomness is an **injected seam** (see below).
- **No imports from `presentation/`, `ui/`, or any platform API.** The dependency arrow points one
  way: ViewModel → engine, never engine → ViewModel. The ViewModel performs side-effects (mutating
  its token state) and feeds results _back into_ the pure layer as data.
- **State stays plain `@Serializable` data** — `data class`es of primitives, enums, and `List`s; no
  class instances with behavior, no lambdas inside state. It must survive a JSON round-trip
  unchanged: when multiplayer lands, this exact state crosses the socket as snapshots and runs on the
  server. (Need a `Coord`-keyed map at runtime? **Derive** it from a serializable `List` — don't
  store a non-string-keyed `Map`/`Set` in the serialized state.)

This is why the rules are exhaustively unit-testable without rendering. Don't break it for
convenience.

## Rules as a pure reducer + injectable RNG

The turn flow is a **single pure decision point**: `reduceTurn(state, action, ctx): TurnResult`
(`feature/gameboard/turn/TurnMachine.kt`), where `TurnResult` is a `data class` carrying the new
`TurnState` (+ an optional `resetTimer` flag). Conventions to follow when extending rules:

- **One reducer, one `when`, exhaustive.** `TurnAction` is a `sealed interface`; add new behavior as a
  new subtype + a `reduceX` helper. A `when` over a sealed type is **exhaustive by the compiler** — a
  missed case is a _compile_ error, so **never add an `else` branch** (it would silently defeat that).
  This replaces the TS `assertNever` trick — Kotlin gives it to you for free.
- **Randomness is injected.** The die is a `fun interface DieRoller { fun roll(): Int }`
  (`feature/gameboard/turn/Rng.kt`); `DefaultDieRoller` uses `kotlin.random.Random`, tests inject a
  deterministic sequence. Any new randomness follows the same pattern — never call `Random` inside a rule.
- **Guards return state unchanged.** Illegal actions for the current `phase` return `TurnResult(state)`
  untouched (e.g. `Roll` outside `AwaitingRoll`) rather than throwing.
- **The ViewModel wires the machine to side-effects.** `GameViewModel` calls its token-state
  side-effects (`moveToken`/`enterBoard`), then feeds the resulting `MoveResult` back as a
  `ResolveMove` action so the _pure_ layer decides bonus-vs-pass. Keep mutation in the ViewModel; keep
  decisions in the machine.

## Index-based model, geometry derived from it

A token's position is a **route index in `[0, 56]`**, not a pixel or a coord. `advanceToken` applies
`newIndex = index + dice`; a token finishes only by landing **exactly** on `FINISH_INDEX` (56) —
`index + dice > 56` is an illegal overshoot and the token does not move. Screen coords are **derived**
from the index via `routes[color][index]`, never stored. Results are **sealed types** —
`sealed interface MoveResult { data class Ok(...) ; data class Illegal(val reason: ...) }`,
`LayoutResult` ok/error — so call sites must handle both branches in an exhaustive `when`.

## Board geometry: derive from the live window, never hardcode pixels

`feature/gameboard/board/Dimensions.kt` is the source of truth for size:

- `boardSize = floor(min(width, 0.6f * height))` — **floored** to a whole unit so the board never
  exceeds the available space.
- `cellSize = boardSize / 15f` — left as an **exact `Float`, deliberately NOT rounded**, so 15 cells
  tile `boardSize` with no cumulative gap.
- **Nothing hardcodes a pixel constant.** Geometry re-derives from the current window on every
  resize. In Compose the "live window" is `BoxWithConstraints` (`maxWidth`/`maxHeight`) or
  `Modifier.onSizeChanged` + `LocalDensity` for px↔dp. Validate untrusted size input
  (`computeBoardLayoutSafe` rejects NaN/∞/non-positive → returns a `LayoutResult`) before computing.
- Use a `data class Coord(val row: Int, val col: Int)` **directly as a `Map`/`Set` key** — Kotlin data
  classes have structural equality + `hashCode`, giving O(1) membership with no string key (a cleaner
  idiom than the TS `"r,c"` string). Use `cellToRect`/`cellCenter(coord, cellSize)` for positioning.

## Visual layer vs functional grid (the alignment identity)

The board art is a **single 600×600 texture** (`ludo_path` drawable) stretched by one continuous
factor, **not** 225 individually-colored cells. Overlays lock to it by math, not by reading offsets
from the image (`feature/gameboard/board/ImageLayer.kt`):

- `IMAGE_GRID_BLOCK * imageScaleFactor(boardSize) == boardSize / 15 == cellSize`. The painted block
  and the functional cell **reduce to the same screen rectangle** — they are not two computations to
  keep in sync.
- **Never round an overlay position** (no `roundToInt()` on a cell/overlay coordinate). The texture
  stretches continuously; rounding pins the overlay to a different (integer-px) grid and re-introduces
  a ≤0.5px mismatch. Compute each edge as **one independent multiply from the origin** (`i * cellSize`),
  never a running sum — so there's no drift. Compose rasterizes to integer px **once at the leaf**
  (the final `offset`/draw); that single rounding is fine — what breaks alignment is pre-rounding
  `cellSize` or summing rounded per-cell steps.

When you add a new overlay (marker, highlight, animation), position it with `cellToRect`/`cellCenter`
at the live `cellSize` and it lands on the art automatically.

## Rendering layers are thin and presentational

Layer composables (`TokenLayer`, `HomeTokenLayer`, `MovingTokenLayer`, …) hold **no rules**. They:

- Take `tokens` + `cellSize` (+ ids of movable/hidden tokens) and position each token via
  `cellToRect(coordOf(token, LOGICAL_MODEL.routes), cellSize)`.
- Are **skippable** (stable/`@Immutable` params, immutable collections), sit in a `Box(Modifier.fillMaxSize())`,
  and make **only movable tokens clickable** (`Modifier.clickable` + `Modifier.semantics` exposing the
  disabled/role state for accessibility).
- Read geometry from `LOGICAL_MODEL` + the live `cellSize` only — they never recompute routes or rules.

Business logic stays in `turn/` + `engine/` + the ViewModel; the screen wires the turn timer
controller and collects the `UiState` (`collectAsStateWithLifecycle`), passing callbacks down.

## Testing the engine

- **Co-located `*Test.kt` in `commonTest`** mirroring every pure module (`MovementTest`,
  `TurnMachineTest`, `DimensionsTest`, `ImageLayerTest`, …). Pure modules are tested by **calling
  functions directly with crafted inputs — no rendering, no platform mocks**, runnable on every target.
- **Determinism via injection:** drive turn tests with a stubbed `DieRoller` so a fixed sequence of
  faces produces identical behavior. Geometry tests assert exact fractional values with a float
  tolerance (`assertEquals(expected, actual, absoluteTolerance = 1e-4)`) — don't assert a rounded pixel.
- A new rule isn't done until its decision table is covered: legal/illegal move, capture/safe,
  finish/overshoot, bonus/pass, the three-six void, no-move auto-pass.

## AC traceability

Rule/geometry code cites its PRD acceptance criteria inline (`// AC-22`, `// AC-32`) and **dates
amendments** (`// amended 2026-06-02`). Preserve this — it's how a reviewer maps code back to
`docs/prd/` and `docs/design/`. When a rule changes, update the cite and add a dated note rather than
silently rewriting it.

## Anti-patterns

- Importing Compose, the ViewModel, or a platform API into `board/`/`engine/`/`turn/`.
- Mutating a `Token`/`TurnState` in place instead of returning a new object via `copy()`.
- `kotlin.random.Random` (or `Clock.System.now()`) inside a rule instead of an injected seam.
- `roundToInt()` on a cell/overlay position — breaks image alignment.
- Hardcoding a pixel size instead of deriving from `boardSize`/`cellSize`.
- Putting rules (bonus/pass, legality, capture) inside a composable or the ViewModel's update path.
- Throwing on an illegal action instead of returning state unchanged.
- Adding an `else` to a sealed `when` (defeats compiler exhaustiveness) or storing a non-string-keyed `Map`/`Set` in serialized state.

## Checklist

- [ ] New rules live in a pure module (no Compose/platform/ViewModel import) and return new values
- [ ] Randomness/time injected, not called directly
- [ ] Geometry derives from the live window; no hardcoded px; overlays unrounded
- [ ] Reducer stays exhaustive (sealed `when`, no `else`); illegal actions no-op
- [ ] State is `@Serializable` and JSON-round-trippable
- [ ] Co-located deterministic `commonTest` covers the decision table
- [ ] AC cites added/updated; amendments dated
