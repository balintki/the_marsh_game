"""Hungarian names shared by the command line and the web UI."""

from the_marsh_game.cards import Rank
from the_marsh_game.society import Title

_FACE_LABELS = {
    Rank.JACK: "J",
    Rank.QUEEN: "Q",
    Rank.KING: "K",
    Rank.ACE: "A",
    Rank.JOKER: "Jolly",
}
RANK_LABELS = {rank: _FACE_LABELS.get(rank, str(rank.value)) for rank in Rank}

TITLE_LABELS = {
    Title.KING: "király",
    Title.DUKE: "herceg",
    Title.CHANCELLOR: "kancellár",
    Title.CITIZEN: "polgár",
    Title.PEASANT: "paraszt",
    Title.SERF: "zsellér",
}
