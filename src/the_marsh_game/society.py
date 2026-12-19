"""The social order: titles and the card exchange between aristocrats and peasants."""

from dataclasses import dataclass
from enum import StrEnum, auto

from the_marsh_game.cards import Hand

MIN_PLAYERS = 7
MAX_PLAYERS = 12


class Title(StrEnum):
    KING = auto()
    DUKE = auto()
    CHANCELLOR = auto()
    CITIZEN = auto()
    PEASANT = auto()
    SERF = auto()


ARISTOCRATS = [Title.KING, Title.DUKE, Title.CHANCELLOR]
PEASANTS = [Title.PEASANT, Title.PEASANT, Title.SERF]


@dataclass(frozen=True)
class Exchange:
    """Seats and the cards that changed hands between them."""

    aristocrat: int
    peasant: int
    tribute: Hand
    alms: Hand


def titles(player_count: int) -> list[Title]:
    """Titles in seating order, from the king down to the serf."""
    citizens = [Title.CITIZEN] * (player_count - len(ARISTOCRATS) - len(PEASANTS))
    return ARISTOCRATS + citizens + PEASANTS


def exchange_cards(hands: list[Hand]) -> list[Exchange]:
    """Swap cards in place: peasants give their best, aristocrats their worst.

    The king trades 3 cards with the last seat, the duke 2 with the one before, and so on.
    """
    exchanges = []
    for aristocrat in range(len(ARISTOCRATS)):
        card_count = len(ARISTOCRATS) - aristocrat
        peasant = len(hands) - 1 - aristocrat
        alms, kept_by_aristocrat = _split(hands[aristocrat], card_count)
        kept_by_peasant, tribute = _split(hands[peasant], -card_count)
        hands[aristocrat] = sorted(kept_by_aristocrat + tribute)
        hands[peasant] = sorted(kept_by_peasant + alms)
        exchanges.append(Exchange(aristocrat, peasant, tribute, alms))
    return exchanges


def _split(hand: Hand, index: int) -> tuple[Hand, Hand]:
    ordered = sorted(hand)
    return ordered[:index], ordered[index:]
