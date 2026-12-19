"""One round: tricks are played until a single player still holds cards."""

from the_marsh_game.cards import Hand
from the_marsh_game.interfaces import GameObserver, Player
from the_marsh_game.plays import Play, is_legal


class Round:
    """Seat numbers grow to the left, which is the direction of play. Seat 0 leads first."""

    def __init__(
        self, seating: list[Player], hands: list[Hand], observer: GameObserver
    ) -> None:
        self._seating = seating
        self._hands = [list(hand) for hand in hands]
        self._observer = observer
        self._finished_seats: list[int] = []

    def play(self) -> list[Player]:
        """Play the round and return the players from first to last place."""
        leader = 0
        while not self._is_over():
            winner = self._play_trick(leader)
            leader = self._seat_holding_cards_from(winner)
        last_seat = self._seat_holding_cards_from(0)
        return [self._seating[seat] for seat in [*self._finished_seats, last_seat]]

    def _is_over(self) -> bool:
        return len(self._finished_seats) >= len(self._seating) - 1

    def _play_trick(self, leader: int) -> int:
        """Play until the passes get back to whoever played last, and return that seat."""
        winner = leader
        to_beat = self._take_turn(leader, None)
        seat = self._next_seat(leader)
        while seat != winner and not self._is_over():
            play = self._take_turn(seat, to_beat) if self._hands[seat] else None
            if play:
                winner, to_beat = seat, play
            seat = self._next_seat(seat)
        if not self._is_over():
            self._observer.trick_won(self._seating[winner])
        return winner

    def _take_turn(self, seat: int, to_beat: Play | None) -> Play | None:
        player, hand = self._seating[seat], self._hands[seat]
        play = player.choose_play(list(hand), to_beat)
        if play is None:
            if to_beat is None:
                raise ValueError(f"{player.name} must lead and cannot pass")
            self._observer.player_passed(player)
            return None
        if not is_legal(play, hand, to_beat):
            raise ValueError(f"Illegal play by {player.name}: {play}")

        for card in play.cards:
            hand.remove(card)
        self._observer.cards_played(player, play, len(hand))
        if not hand:
            self._finished_seats.append(seat)
            self._observer.player_finished(player, len(self._finished_seats))
        return play

    def _seat_holding_cards_from(self, seat: int) -> int:
        while not self._hands[seat]:
            seat = self._next_seat(seat)
        return seat

    def _next_seat(self, seat: int) -> int:
        return (seat + 1) % len(self._seating)
