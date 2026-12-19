"""A series of rounds, where each result decides the social order of the next round."""

from random import Random

from the_marsh_game.cards import deal
from the_marsh_game.interfaces import GameObserver, Player
from the_marsh_game.round import Round
from the_marsh_game.society import MAX_PLAYERS, MIN_PLAYERS, exchange_cards


class Game:
    """The last seat always deals, so the first seat always leads.

    In the first, democratic round seats are random; afterwards the king sits first
    and the serf last.
    """

    def __init__(
        self, players: list[Player], observer: GameObserver, rng: Random
    ) -> None:
        if not MIN_PLAYERS <= len(players) <= MAX_PLAYERS:
            raise ValueError(f"The game needs {MIN_PLAYERS}-{MAX_PLAYERS} players")
        self._seating = rng.sample(players, len(players))
        self._observer = observer
        self._rng = rng
        self._has_titles = False

    def play_round(self) -> list[Player]:
        """Play one round and return the players from king to serf."""
        hands = deal(len(self._seating), self._rng)
        self._observer.round_started(
            self._seating, [list(hand) for hand in hands], self._has_titles
        )
        if self._has_titles:
            for exchange in exchange_cards(hands):
                self._observer.cards_exchanged(self._seating, exchange)

        self._seating = Round(self._seating, hands, self._observer).play()
        self._has_titles = True
        return list(self._seating)
