"""One remote player's game against bots, independent of the network library."""

from collections.abc import Callable
from random import Random

from the_marsh_game.bot import create_bots
from the_marsh_game.cards import Card, Hand
from the_marsh_game.game import Game
from the_marsh_game.interfaces import Player
from the_marsh_game.plays import Play, is_legal, legal_plays, playable_cards
from the_marsh_game.protocol import (
    CardsExchanged,
    CardsPlayed,
    ClientMessage,
    NextRound,
    PassTurn,
    PlayCards,
    PlayerFinished,
    PlayerPassed,
    PlayRejected,
    RankedPlayer,
    RoundFinished,
    RoundStarted,
    Seat,
    ServerMessage,
    StartGame,
    TrickWon,
    YourTurn,
)
from the_marsh_game.society import Exchange, titles

HUMAN_NAME = "Te"

type Send = Callable[[ServerMessage], None]
type Receive = Callable[[], ClientMessage]


class RemotePlayer:
    def __init__(self, name: str, send: Send, receive: Receive) -> None:
        self.name = name
        self._send = send
        self._receive = receive

    def choose_play(self, hand: Hand, to_beat: Play | None) -> Play | None:
        if not legal_plays(hand, to_beat):
            return None
        self._send(
            YourTurn(
                cards_to_play=len(to_beat.cards) if to_beat else None,
                playable=playable_cards(hand, to_beat),
            )
        )
        while True:
            answer = self._receive()
            if isinstance(answer, PassTurn) and to_beat:
                return None
            if isinstance(answer, PlayCards):
                play = _as_play(answer.cards)
                if play and is_legal(play, hand, to_beat):
                    return play
            self._send(PlayRejected())


def _as_play(cards: list[Card]) -> Play | None:
    try:
        return Play(tuple(cards))
    except ValueError:
        return None


class RemoteObserver:
    """Forwards the events, leaving out cards that the remote player must not see."""

    def __init__(self, player: Player, send: Send) -> None:
        self._player = player
        self._send = send
        self._seating: list[Player] = []

    def round_started(
        self, seating: list[Player], hands: list[Hand], has_titles: bool
    ) -> None:
        self._seating = list(seating)
        seat_titles = titles(len(seating)) if has_titles else [None] * len(seating)
        your_seat = seating.index(self._player)
        self._send(
            RoundStarted(
                seats=[
                    Seat(name=player.name, title=title, card_count=len(hand))
                    for player, title, hand in zip(
                        seating, seat_titles, hands, strict=True
                    )
                ],
                your_seat=your_seat,
                your_hand=hands[your_seat],
            )
        )

    def cards_exchanged(self, seating: list[Player], exchange: Exchange) -> None:
        took_part = self._player in (
            seating[exchange.aristocrat],
            seating[exchange.peasant],
        )
        self._send(
            CardsExchanged(
                aristocrat=exchange.aristocrat,
                peasant=exchange.peasant,
                card_count=len(exchange.tribute),
                tribute=exchange.tribute if took_part else None,
                alms=exchange.alms if took_part else None,
            )
        )

    def cards_played(self, player: Player, play: Play, cards_left: int) -> None:
        self._send(
            CardsPlayed(
                seat=self._seat(player), cards=list(play.cards), cards_left=cards_left
            )
        )

    def player_passed(self, player: Player) -> None:
        self._send(PlayerPassed(seat=self._seat(player)))

    def player_finished(self, player: Player, place: int) -> None:
        self._send(PlayerFinished(seat=self._seat(player), place=place))

    def trick_won(self, player: Player) -> None:
        self._send(TrickWon(seat=self._seat(player)))

    def _seat(self, player: Player) -> int:
        return self._seating.index(player)


def run_session(send: Send, receive: Receive, rng: Random) -> None:
    """Play rounds for as long as `receive` keeps returning messages."""
    start = _wait_for(StartGame, receive)
    human = RemotePlayer(HUMAN_NAME, send, receive)
    players = [human, *create_bots(start.player_count - 1, rng)]
    game = Game(players, RemoteObserver(human, send), rng)
    while True:
        ranking = game.play_round()
        send(
            RoundFinished(
                ranking=[
                    RankedPlayer(name=player.name, title=title)
                    for player, title in zip(ranking, titles(len(ranking)), strict=True)
                ]
            )
        )
        _wait_for(NextRound, receive)


def _wait_for[M: ClientMessage](message_type: type[M], receive: Receive) -> M:
    while True:
        message = receive()
        if isinstance(message, message_type):
            return message
