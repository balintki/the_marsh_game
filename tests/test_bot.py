from random import Random

from helpers import cards

from the_marsh_game.bot import BotPlayer
from the_marsh_game.plays import Play

SMART_BOT = BotPlayer("smart", strength=1.0, rng=Random(0))


def test_leads_lowest_complete_set():
    assert SMART_BOT.choose_play(cards("3 3 9 *"), None) == Play(tuple(cards("3 3")))


def test_saves_jokers_while_holding_many_cards():
    to_beat = Play(tuple(cards("K")))
    assert SMART_BOT.choose_play(cards("3 3 3 3 3 3 3 *"), to_beat) is None


def test_goes_out_when_possible():
    assert SMART_BOT.choose_play(cards("9 *"), None) == Play(tuple(cards("9 *")))
