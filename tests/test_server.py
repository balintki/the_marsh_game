import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from the_marsh_game.protocol import (
    CardsExchanged,
    NextRound,
    PassTurn,
    PlayCards,
    PlayRejected,
    RoundFinished,
    RoundStarted,
    StartGame,
    YourTurn,
    parse_server_message,
)
from the_marsh_game.server.app import create_app


@pytest.fixture
def socket():
    with TestClient(create_app(seed=1)).websocket_connect("/game") as websocket:
        yield websocket


def send(socket, message):
    socket.send_text(message.model_dump_json())


def play_until(socket, message_type):
    """Lead one card, otherwise pass, until a message of the given type arrives."""
    messages = []
    while True:
        message = parse_server_message(socket.receive_text())
        messages.append(message)
        if isinstance(message, message_type):
            return messages
        if isinstance(message, YourTurn):
            leading = message.cards_to_play is None
            send(socket, PlayCards(cards=message.playable[:1]) if leading else PassTurn())


def test_two_rounds_over_the_network(socket):
    send(socket, StartGame(player_count=8))
    first = play_until(socket, RoundFinished)
    start = first[0]
    assert isinstance(start, RoundStarted)
    assert len(start.your_hand) == start.seats[start.your_seat].card_count
    assert {seat.title for seat in start.seats} == {None}

    send(socket, NextRound())
    second = play_until(socket, RoundFinished)
    ranked_names = [player.name for player in first[-1].ranking]
    assert [seat.name for seat in second[0].seats] == ranked_names

    your_seat = second[0].your_seat
    exchanges = [m for m in second if isinstance(m, CardsExchanged)]
    assert len(exchanges) == 3
    for exchange in exchanges:
        took_part = your_seat in (exchange.aristocrat, exchange.peasant)
        assert (exchange.tribute is not None) == took_part
        assert (exchange.alms is not None) == took_part


def test_illegal_play_is_rejected_without_ending_the_game(socket):
    send(socket, StartGame(player_count=7))
    while not isinstance(parse_server_message(socket.receive_text()), YourTurn):
        pass
    send(socket, PlayCards(cards=[]))
    assert isinstance(parse_server_message(socket.receive_text()), PlayRejected)


def test_invalid_message_ends_the_connection(socket):
    socket.send_text('{"type": "start_game", "player_count": 99}')
    with pytest.raises(WebSocketDisconnect):
        socket.receive_text()
