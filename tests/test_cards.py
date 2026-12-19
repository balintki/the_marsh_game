from random import Random

import pytest

from the_marsh_game.cards import Card, Rank, build_deck, deal, decks_needed


def test_deck_has_52_cards_and_3_jokers():
    deck = build_deck()
    assert len(deck) == 55
    assert deck.count(Card(Rank.JOKER)) == 3


@pytest.mark.parametrize("player_count", range(7, 13))
def test_everyone_gets_at_least_12_cards_and_all_are_dealt(player_count):
    hands = deal(player_count, Random(1))
    assert min(map(len, hands)) >= 12
    assert sum(map(len, hands)) == 55 * decks_needed(player_count)


def test_extra_cards_go_to_the_seats_dealt_first():
    # 110 cards for 7 players: 5 extra cards go to the dealer's right-hand side.
    assert [len(hand) for hand in deal(7, Random(1))] == [15, 16, 16, 16, 16, 16, 15]
