from random import Random
from unittest.mock import Mock

import pytest

from the_marsh_game.bot import BotPlayer
from the_marsh_game.game import Game


def bots(count, rng, strength=0.5):
    return [BotPlayer(str(number), strength, rng) for number in range(count)]


@pytest.mark.parametrize("player_count", [6, 13])
def test_player_count_is_limited(player_count):
    with pytest.raises(ValueError):
        Game(bots(player_count, Random()), Mock(), Random())


@pytest.mark.parametrize("player_count", range(7, 13))
def test_ranking_becomes_next_seating_and_exchange_starts_in_round_two(player_count):
    rng = Random(player_count)
    players, observer = bots(player_count, rng), Mock()
    game = Game(players, observer, rng)

    ranking = game.play_round()
    assert sorted(p.name for p in ranking) == sorted(p.name for p in players)
    observer.cards_exchanged.assert_not_called()

    game.play_round()
    assert observer.round_started.call_args.args[0] == ranking
    assert observer.round_started.call_args.args[2] is True
    assert observer.cards_exchanged.call_count == 3


def test_strong_bots_finish_ahead_of_weak_ones():
    rng = Random(42)
    strong, weak = bots(4, rng, strength=1.0), bots(4, rng, strength=0.0)
    strong_places = weak_places = 0
    for _ in range(100):
        ranking = Game(strong + weak, Mock(), rng).play_round()
        strong_places += sum(ranking.index(bot) for bot in strong)
        weak_places += sum(ranking.index(bot) for bot in weak)
    assert strong_places < weak_places
