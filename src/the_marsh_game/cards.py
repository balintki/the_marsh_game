"""Cards, decks and dealing. Suits are only for show: the rules never look at them."""

from dataclasses import dataclass
from enum import IntEnum, StrEnum, auto
from math import ceil
from random import Random

MIN_CARDS_PER_PLAYER = 12
JOKERS_PER_DECK = 3


class Rank(IntEnum):
    TWO = 2
    THREE = 3
    FOUR = 4
    FIVE = 5
    SIX = 6
    SEVEN = 7
    EIGHT = 8
    NINE = 9
    TEN = 10
    JACK = 11
    QUEEN = 12
    KING = 13
    ACE = 14
    JOKER = 15


class Suit(StrEnum):
    CLUBS = auto()
    DIAMONDS = auto()
    HEARTS = auto()
    SPADES = auto()


@dataclass(frozen=True, order=True)
class Card:
    """Cards sort by rank first. Jokers have no suit."""

    rank: Rank
    suit: Suit | None = None

    @property
    def is_joker(self) -> bool:
        return self.rank is Rank.JOKER


type Hand = list[Card]


def build_deck() -> list[Card]:
    naturals = [
        Card(rank, suit) for rank in Rank if rank is not Rank.JOKER for suit in Suit
    ]
    return naturals + [Card(Rank.JOKER)] * JOKERS_PER_DECK


def decks_needed(player_count: int) -> int:
    return ceil(player_count * MIN_CARDS_PER_PLAYER / len(build_deck()))


def deal(player_count: int, rng: Random) -> list[Hand]:
    """Deal every card to the right, starting next to the dealer, who sits in the last seat.

    Seat numbers grow to the left, so dealing to the right means going backwards.
    """
    cards = build_deck() * decks_needed(player_count)
    rng.shuffle(cards)
    hands: list[Hand] = [[] for _ in range(player_count)]
    dealer = player_count - 1
    for distance, card in enumerate(cards, start=1):
        hands[(dealer - distance) % player_count].append(card)
    return [sorted(hand) for hand in hands]
