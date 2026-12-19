# The Marsh Game (Mocsár)

The Hungarian card game Mocsár: one human against 6-11 bots, in the browser or on the command
line. The game text is in Hungarian.

## Install

Requires Python 3.12 or newer. With [uv](https://docs.astral.sh/uv/):

```sh
uv sync --extra web
source .venv/bin/activate
```

Or with pip:

```sh
python -m venv .venv
source .venv/bin/activate
pip install -e ".[web]"
```

The command-line version needs no extra packages, so it also works without `web`.

## Run in the browser

Start the game server and the web UI in two terminals:

```sh
the-marsh-server
the-marsh-web
```

The web UI opens at <http://127.0.0.1:8550>. Both programs only accept connections from your own
computer. Use `--port` to change a port; if you change the server's, pass its address to the web
UI, for example `the-marsh-web --server ws://127.0.0.1:9000/game`.

## Run on the command line

```sh
the-marsh-game --players 8
```

`--players` sets the total number of players (7-12, default 7). `--seed` (also available for
`the-marsh-server`) makes the deals and bot behaviour repeatable.

## Rules

- Each deck has 52 cards and 3 jokers. Enough decks are used for everyone to get at least 12 cards.
- The leader plays one or more cards of equal rank. The others must play the same number of cards
  of a higher rank, or pass. A player who passed may still play later in the same trick.
- Rank order: 2 (lowest) to ace, then joker. A joker can stand in for any rank; jokers played
  alone are the highest.
- When everyone else passes, the last player to play leads. If that player has gone out, the next
  player to the left who still has cards leads.
- The finishing order sets the titles: king, duke, chancellor, citizens, two peasants, serf.
- From the second round on, the king swaps 3 cards with the serf, the duke 2 and the chancellor 1
  with the next peasants up. Peasants give their best cards, aristocrats their worst.

## Test

```sh
pip install pytest httpx   # not needed with uv
pytest
```

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the code structure.
