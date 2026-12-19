from the_marsh_game.cards import Card, Hand, Rank
from the_marsh_game.labels import RANK_LABELS

_RANKS = {label: rank for rank, label in RANK_LABELS.items()} | {"*": Rank.JOKER}


def cards(text: str) -> Hand:
    """Build cards without suits from text such as "7 7 Q *"."""
    return [Card(_RANKS[label]) for label in text.split()]
