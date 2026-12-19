"""What may be put on the table, and what beats what."""

from collections import Counter
from dataclasses import dataclass

from the_marsh_game.cards import Card, Hand, Rank


@dataclass(frozen=True)
class Play:
    """One or more cards of equal rank; jokers stand in for any rank."""

    cards: tuple[Card, ...]

    def __post_init__(self) -> None:
        if not self.cards:
            raise ValueError("A play needs at least one card")
        if len({card.rank for card in self.cards if not card.is_joker}) > 1:
            raise ValueError("All cards of a play must have the same rank")

    @property
    def rank(self) -> Rank:
        """Jokers are the highest rank, so the lowest card is the natural one, if any."""
        return min(card.rank for card in self.cards)

    @property
    def joker_count(self) -> int:
        return sum(card.is_joker for card in self.cards)

    def beats(self, other: "Play") -> bool:
        return len(self.cards) == len(other.cards) and self.rank > other.rank


def is_legal(play: Play, hand: Hand, to_beat: Play | None) -> bool:
    has_cards = Counter(play.cards) <= Counter(hand)
    return has_cards and (to_beat is None or play.beats(to_beat))


def legal_plays(hand: Hand, to_beat: Play | None) -> list[Play]:
    """All useful legal plays: jokers are only added once the natural cards run out."""
    jokers = [card for card in hand if card.is_joker]
    plays = []
    for rank in sorted({card.rank for card in hand}):
        available = [card for card in hand if card.rank is rank]
        if rank is not Rank.JOKER:
            available += jokers
        sizes = range(1, len(available) + 1)
        plays += [Play(tuple(available[:size])) for size in sizes]
    return [play for play in plays if is_legal(play, hand, to_beat)]


def playable_cards(hand: Hand, to_beat: Play | None) -> Hand:
    """The cards that can be part of at least one legal play."""
    if to_beat is None:
        return list(hand)
    ranks = {play.rank for play in legal_plays(hand, to_beat)}
    joker_can_help = bool(ranks) and len(to_beat.cards) > 1
    return [
        card
        for card in hand
        if card.rank in ranks or (card.is_joker and joker_can_help)
    ]
