from random import Random

import pytest
from helpers import cards

from the_marsh_game.cli import (
    ConsoleObserver,
    HumanPlayer,
    parse_arguments,
    parse_play,
    run,
)
from the_marsh_game.plays import Play
from the_marsh_game.society import Exchange


def human_typing(*lines):
    answers = iter(lines)
    return HumanPlayer("Te", lambda prompt: next(answers))


def test_parse_play_accepts_labels_in_any_case():
    hand = cards("7 Q Q * *")
    assert parse_play("q Q jolly *", hand) == Play(tuple(cards("Q Q * *")))


@pytest.mark.parametrize("text", ["1", "x", "7 8", "7 7"])
def test_parse_play_rejects_invalid_text(text):
    with pytest.raises(ValueError):
        parse_play(text, cards("7 8"))


def test_human_is_asked_again_until_the_play_is_legal():
    human = human_typing("x", "3", "9", "8")
    to_beat = Play(tuple(cards("7")))
    assert human.choose_play(cards("3 8"), to_beat) == Play(tuple(cards("8")))


def test_human_can_pass_only_when_not_leading():
    hand, to_beat = cards("8"), Play(tuple(cards("2")))
    assert human_typing("").choose_play(hand, to_beat) is None
    assert human_typing("", "8").choose_play(hand, None) == Play(tuple(hand))


def test_exchange_between_others_does_not_reveal_cards(capsys):
    king, serf, human = (HumanPlayer(name) for name in ("Király", "Zsellér", "Te"))
    exchange = Exchange(0, 1, tribute=cards("*"), alms=cards("2"))
    ConsoleObserver(human).cards_exchanged([king, serf, human], exchange)
    assert "Jolly" not in capsys.readouterr().out


@pytest.mark.parametrize("player_count", ["6", "13"])
def test_player_count_argument_is_limited(player_count):
    with pytest.raises(SystemExit):
        parse_arguments(["--players", player_count])


def test_whole_game_runs_from_the_console(capsys):
    """The human leads with any single card they can, and otherwise passes."""
    ranks = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "j", "q", "k", "a", "*"]
    attempts = iter(())
    rounds_played = 0

    def read_line(prompt):
        nonlocal attempts, rounds_played
        if "következő" in prompt:
            rounds_played += 1
            return "n" if rounds_played == 2 else ""
        if "Ütnöd" in prompt:
            attempts = iter(())
            return "p"
        rank = next(attempts, None)
        if rank is None:
            attempts = iter(ranks)
            rank = next(attempts)
        return rank

    run(7, Random(3), read_line)
    output = capsys.readouterr().out
    assert output.count("Az új társadalmi rend") == 2
    assert "Lapcsere vele" in output
