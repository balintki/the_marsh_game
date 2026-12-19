import pytest
from helpers import cards

from the_marsh_game.cards import Card, Rank, Suit
from the_marsh_game.plays import Play, is_legal, legal_plays, playable_cards


def play(text):
    return Play(tuple(cards(text)))


def test_joker_takes_the_rank_of_the_other_cards():
    assert play("7 *").rank is Rank.SEVEN
    assert play("* *").rank is Rank.JOKER


@pytest.mark.parametrize("text", ["", "7 8", "7 8 *"])
def test_invalid_plays_are_rejected(text):
    with pytest.raises(ValueError):
        play(text)


def test_suits_do_not_matter():
    spade, heart = Card(Rank.SEVEN, Suit.SPADES), Card(Rank.SEVEN, Suit.HEARTS)
    assert Play((spade, heart)).rank is Rank.SEVEN
    assert not Play((spade,)).beats(Play((heart,)))


def test_only_same_size_and_higher_rank_beats():
    pair = play("7 7")
    assert play("8 *").beats(pair)
    assert play("* *").beats(pair)
    assert not play("7 *").beats(pair)
    assert not play("8").beats(pair)


def test_play_must_come_from_the_hand():
    assert not is_legal(play("7 7"), cards("7 8"), None)


def test_legal_plays_use_jokers_only_when_needed():
    assert legal_plays(cards("7 8 8 *"), play("6 6")) == [play("7 *"), play("8 8")]


@pytest.mark.parametrize(
    ("hand", "to_beat", "expected"),
    [
        ("3 7 *", None, "3 7 *"),
        ("3 8 8 *", "7 7", "8 8 *"),
        ("3 8 *", "7", "8 *"),
        ("3 8 *", "*", ""),
        ("3 4 *", "7 7", ""),
    ],
)
def test_playable_cards(hand, to_beat, expected):
    target = play(to_beat) if to_beat else None
    assert playable_cards(cards(hand), target) == cards(expected)
