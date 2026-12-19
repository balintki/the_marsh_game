# Architecture

## Overview

A turn-based card game with a rules engine that does no I/O. The engine asks `Player` objects for
moves and reports what happens to a `GameObserver`. There are two ways to play: a command line that
uses the engine directly, and a web UI that runs as a separate process and talks to a game server
over a WebSocket.

```
browser <-> web UI process (Flet) <-- JSON over WebSocket --> game server (FastAPI) -> engine
                                                              command line          -> engine
```

## Structure

All modules are in `src/the_marsh_game/`.

| Module | Responsibility |
| --- | --- |
| `cards.py` | Cards, deck, dealing |
| `plays.py` | What is a valid play, what beats what, listing legal plays |
| `society.py` | Titles, player limits, card exchange |
| `interfaces.py` | `Player` and `GameObserver` protocols |
| `round.py` | Tricks and turns of one round; validates every move |
| `game.py` | Series of rounds; each result becomes the next seating |
| `bot.py` | Computer players |
| `labels.py` | Hungarian names of ranks and titles, shared by both interfaces |
| `cli.py` | Command-line interface |
| `protocol.py` | Messages between the game server and a frontend |
| `server/session.py` | One remote player's game, independent of the network library |
| `server/app.py` | WebSocket endpoint; runs each game in its own thread |
| `web/app.py` | Page setup and server connection |
| `web/table_view.py` | Turns messages into animations and clicks into moves |
| `web/seat_view.py`, `web/card_view.py`, `web/panels.py` | Visual parts of the table |
| `web/layout.py`, `web/pace.py` | Positions on the table; animation speed |

Dependency rules:
- The engine (`cards` to `bot`) never depends on `cli`, `protocol`, `server` or `web`.
- `game.py` and `round.py` know only the protocols, never a concrete player or observer.
- `web` uses only `protocol`, `labels` and the plain types and limits in `cards` and `society`. It
  contains no rules: the server tells it which cards are playable and checks every move.
- `server` and `web` never import each other.

## Design decisions

### Strategy: `Player`
- **Where:** `interfaces.py`, implemented in `bot.py`, `cli.py` and `server/session.py`
- **Why:** bots, terminal players and remote players choose moves differently, but the engine should
  treat them the same. Tests also use scripted players.
- **Alternatives considered:** an `is_human` check in the engine, which would mix I/O into the rules.

### Observer: `GameObserver`
- **Where:** `interfaces.py`, implemented in `cli.py` and `server/session.py`
- **Why:** lets the engine report events without knowing whether they are printed or sent over a
  network. The observer also decides what its player may see, so hidden cards never leave the server.
- **Alternatives considered:** printing from the engine; a general event bus, which is more than one
  listener needs.

### Separate backend and frontend processes
- **Where:** `protocol.py`, `server/`, `web/`
- **Why:** a different frontend or online play can be added without touching the engine. Both sides
  use the same typed messages, so they cannot drift apart.
- **Alternatives considered:** calling the engine from the UI process, which is simpler but ties the
  two together.

### The engine stays synchronous
- **Where:** `server/app.py`
- **Why:** the engine simply waits for a player's move. The server runs each game in a thread and
  connects it to the asynchronous socket with a queue, so the rules stay free of `async`.
- **Alternatives considered:** an `async` engine, which would also complicate the command line and tests.

### The frontend sets the pace
- **Where:** `web/table_view.py`, `web/app.py`
- **Why:** the server sends events immediately and the UI animates them one at a time. Animation
  speed is therefore purely a UI matter.
- **Alternatives considered:** delays on the server, which would slow down every client and the tests.

### Flet for the web UI
- **Where:** `web/`
- **Why:** pure Python with built-in animations for position, rotation, scale and opacity.
- **Alternatives considered:** NiceGUI, where card animations would need CSS.

### Suits are only for show
- **Where:** `cards.py`, `plays.py`
- **Why:** the web UI shows real card faces, but the rules compare ranks only.
- **Alternatives considered:** adding random suits in the UI, which could show impossible duplicates.

### Seat order carries the game state
- **Where:** `game.py`, `round.py`, `cards.py`
- **Why:** seat numbers grow to the left, the first seat leads and the last deals. After a round the
  finishing order is the new seating, so king, serf and dealer need no separate tracking.
- **Alternatives considered:** storing titles and dealer on the players, which could get out of sync.

### Randomness is injected
- **Where:** `game.py`, `cards.py`, `bot.py`, `server/app.py`
- **Why:** one `random.Random` is passed in, so tests and `--seed` runs are repeatable. The web UI
  uses its own randomness only for the tilt of thrown cards.
- **Alternatives considered:** the global `random` module, which hides shared state.
