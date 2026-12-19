from helpers import cards

from the_marsh_game.society import Title, exchange_cards, titles


def test_titles_put_citizens_in_the_middle():
    assert titles(8) == [
        Title.KING, Title.DUKE, Title.CHANCELLOR,
        Title.CITIZEN, Title.CITIZEN,
        Title.PEASANT, Title.PEASANT, Title.SERF,
    ]  # fmt: skip


def test_peasants_give_best_and_aristocrats_give_worst_cards():
    hands = [cards("2 3 4 5") for _ in range(4)] + [cards("Q K A *") for _ in range(3)]

    exchange_cards(hands)

    assert hands == [
        cards("5 K A *"),
        cards("4 5 A *"),
        cards("3 4 5 *"),
        cards("2 3 4 5"),
        cards("2 Q K A"),
        cards("2 3 Q K"),
        cards("2 3 4 Q"),
    ]
