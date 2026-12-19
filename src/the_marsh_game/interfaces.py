"""What the game engine needs from the outside world."""

from typing import Protocol

from the_marsh_game.cards import Hand
from the_marsh_game.plays import Play
from the_marsh_game.society import Exchange


class Player(Protocol):
    @property
    def name(self) -> str: ...

    def choose_play(self, hand: Hand, to_beat: Play | None) -> Play | None:
        """Return a legal play, or None to pass. Passing is not allowed when leading."""
        ...


class GameObserver(Protocol):
    def round_started(
        self, seating: list[Player], hands: list[Hand], has_titles: bool
    ) -> None:
        """Called after dealing. Observers must not reveal other players' hands."""
        ...

    def cards_exchanged(self, seating: list[Player], exchange: Exchange) -> None: ...

    def cards_played(self, player: Player, play: Play, cards_left: int) -> None: ...

    def player_passed(self, player: Player) -> None: ...

    def player_finished(self, player: Player, place: int) -> None: ...

    def trick_won(self, player: Player) -> None: ...
