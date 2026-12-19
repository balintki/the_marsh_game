from unittest.mock import Mock

import pytest

from the_marsh_game.cards import Card, Rank
from the_marsh_game.plays import Play
from the_marsh_game.round import Round


class ScriptedPlayer:
    """Plays the given ranks in order, one entry per turn; None passes."""

    def __init__(self, name, *script):
        self.name = name
        self._script = list(script)

    def choose_play(self, hand, to_beat):
        rank = self._script.pop(0)
        return Play((Card(rank),)) if rank else None


TWO, THREE, FOUR, FIVE, ACE = Rank.TWO, Rank.THREE, Rank.FOUR, Rank.FIVE, Rank.ACE


def play(hands, *players):
    observer = Mock()
    hands = [[Card(rank) for rank in hand] for hand in hands]
    ranking = Round(list(players), hands, observer).play()
    winners = [call.args[0].name for call in observer.trick_won.call_args_list]
    return [player.name for player in ranking], winners


def test_player_may_rejoin_after_passing_and_trick_winner_leads():
    a = ScriptedPlayer("a", TWO, None, None, None, None)
    b = ScriptedPlayer("b", None, FIVE, TWO)
    c = ScriptedPlayer("c", THREE, None, None, ACE)
    ranking, winners = play([[TWO, TWO], [TWO, FIVE], [THREE, ACE]], a, b, c)
    assert winners == ["b", "b"]
    assert ranking == ["b", "c", "a"]


def test_next_player_leads_when_the_trick_winner_has_gone_out():
    a = ScriptedPlayer("a", ACE)
    b = ScriptedPlayer("b", None, TWO)
    c = ScriptedPlayer("c", None)
    ranking, winners = play([[ACE], [TWO], [THREE, FOUR]], a, b, c)
    assert winners == ["a"]
    assert ranking == ["a", "b", "c"]


def test_leader_cannot_pass():
    with pytest.raises(ValueError):
        play([[TWO], [THREE]], ScriptedPlayer("a", None), ScriptedPlayer("b"))


def test_illegal_play_is_rejected():
    with pytest.raises(ValueError):
        play([[FOUR], [THREE, TWO]], ScriptedPlayer("a", ACE), ScriptedPlayer("b"))
