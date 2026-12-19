"""Computer-controlled player."""

from collections.abc import Iterable
from random import Random

from the_marsh_game.cards import Card, Hand, Rank
from the_marsh_game.plays import Play, legal_plays

ENDGAME_HAND_SIZE = 6
BOT_NAMES = [
    "Aladár", "Borbála", "Csongor", "Dorottya", "Elemér", "Fruzsina",
    "Gedeon", "Hedvig", "Ignác", "Jolán", "Kázmér",
]  # fmt: skip


class BotPlayer:
    """Strength (0-1) is the chance of making a considered move instead of a random one."""

    def __init__(self, name: str, strength: float, rng: Random) -> None:
        self.name = name
        self._strength = strength
        self._rng = rng

    def choose_play(self, hand: Hand, to_beat: Play | None) -> Play | None:
        options = legal_plays(hand, to_beat)
        if not options:
            return None
        if self._rng.random() < self._strength:
            return _considered_choice(options, hand, to_beat)
        if to_beat is None:
            return self._rng.choice(options)
        return self._rng.choice([*options, None])


def _considered_choice(
    options: list[Play], hand: Hand, to_beat: Play | None
) -> Play | None:
    """Get rid of low, complete sets first and save the strongest cards for the endgame."""
    going_out = [play for play in options if len(play.cards) == len(hand)]
    if going_out:
        return going_out[0]

    cheapest = min(options, key=lambda play: _cost(play, hand))
    is_precious = cheapest.joker_count > 0 or cheapest.rank >= Rank.ACE
    if to_beat and is_precious and len(hand) > ENDGAME_HAND_SIZE:
        return None
    return cheapest


def _cost(play: Play, hand: Hand) -> tuple[int, bool, Rank]:
    breaks_set = _count(play.rank, play.cards) < _count(play.rank, hand)
    return play.joker_count, breaks_set, play.rank


def _count(rank: Rank, cards: Iterable[Card]) -> int:
    return sum(card.rank is rank for card in cards)


def create_bots(count: int, rng: Random) -> list[BotPlayer]:
    names = rng.sample(BOT_NAMES, count)
    return [BotPlayer(name, strength=rng.random(), rng=rng) for name in names]
