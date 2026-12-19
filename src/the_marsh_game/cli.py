"""Hungarian command-line interface."""

import argparse
from collections.abc import Callable, Iterable
from random import Random

from the_marsh_game.bot import create_bots
from the_marsh_game.cards import Card, Hand, Rank
from the_marsh_game.game import Game
from the_marsh_game.interfaces import Player
from the_marsh_game.labels import RANK_LABELS, TITLE_LABELS
from the_marsh_game.plays import Play, is_legal, legal_plays
from the_marsh_game.society import MAX_PLAYERS, MIN_PLAYERS, Exchange, titles

HUMAN_NAME = "Te"
RANKS_BY_INPUT = {label.lower(): rank for rank, label in RANK_LABELS.items()} | {
    "*": Rank.JOKER
}
PASS_INPUTS = {"", "p", "passz"}

HELP = """\
A MOCSÁR
Szabadulj meg a lapjaidtól elsőként, és te leszel a király!
 - Írd be a lerakandó lapokat szóközzel elválasztva, pl.: 7 7 vagy Q Q jolly
 - Passz: Enter vagy p. Passz után később még beszállhatsz ugyanabba a körbe.
 - Sorrend: 2 < 3 < ... < 10 < J < Q < K < A < Jolly
 - A jolly (röviden *) bármely lapot helyettesíti, magában a legerősebb.
 - Kilépés: Ctrl+C"""

type ReadLine = Callable[[str], str]


def format_cards(cards: Iterable[Card]) -> str:
    return " ".join(RANK_LABELS[card.rank] for card in cards)


def parse_play(text: str, hand: Hand) -> Play:
    """Take the typed ranks from the hand.

    Raise ValueError with a message for the user if that is not possible.
    """
    tokens = text.lower().split()
    unknown = [token for token in tokens if token not in RANKS_BY_INPUT]
    if unknown:
        raise ValueError(f"Ismeretlen lap: {' '.join(unknown)}")
    remaining, chosen = list(hand), []
    for token in tokens:
        card = next((c for c in remaining if c.rank is RANKS_BY_INPUT[token]), None)
        if card is None:
            raise ValueError("Nincs ennyi ilyen lapod.")
        remaining.remove(card)
        chosen.append(card)
    try:
        return Play(tuple(chosen))
    except ValueError:
        raise ValueError("Csak egyforma értékű lapokat rakhatsz le.") from None


class HumanPlayer:
    def __init__(self, name: str, read_line: ReadLine = input) -> None:
        self.name = name
        self._read_line = read_line

    def choose_play(self, hand: Hand, to_beat: Play | None) -> Play | None:
        print(f"\n  Lapjaid ({len(hand)}): {format_cards(hand)}")
        if not legal_plays(hand, to_beat):
            print("  Nem tudsz rakni.")
            return None

        prompt = f"  Ütnöd kell: {format_cards(to_beat.cards)}" if to_beat else "  Te hívsz"
        while True:
            answer = self._read_line(f"{prompt} > ").strip().lower()
            if answer in PASS_INPUTS:
                if to_beat:
                    return None
                print("  Hívásnál nem passzolhatsz.")
                continue
            try:
                play = parse_play(answer, hand)
            except ValueError as error:
                print(f"  {error}")
                continue
            if is_legal(play, hand, to_beat):
                return play
            print("  Ezt nem rakhatod le: ugyanannyi, nagyobb értékű lap kell.")


class ConsoleObserver:
    """Prints the events that the human player is allowed to see."""

    def __init__(self, human: Player) -> None:
        self._human = human

    def round_started(
        self, seating: list[Player], hands: list[Hand], has_titles: bool
    ) -> None:
        print("\n=== Új játék ===")
        if has_titles:
            print(f"Oszt: {seating[-1].name}")
            return
        names = ", ".join(player.name for player in seating)
        print(f"Demokratikus első játék. Ülésrend: {names}")

    def cards_exchanged(self, seating: list[Player], exchange: Exchange) -> None:
        aristocrat, peasant = seating[exchange.aristocrat], seating[exchange.peasant]
        if self._human is aristocrat:
            self._print_own_exchange(peasant, exchange.alms, exchange.tribute)
        elif self._human is peasant:
            self._print_own_exchange(aristocrat, exchange.tribute, exchange.alms)
        else:
            count = len(exchange.tribute)
            print(f"{aristocrat.name} és {peasant.name} {count} lapot cserél.")

    def _print_own_exchange(self, partner: Player, given: Hand, received: Hand) -> None:
        print(
            f"Lapcsere vele: {partner.name}. "
            f"Adtál: {format_cards(given)}. Kaptál: {format_cards(received)}."
        )

    def cards_played(self, player: Player, play: Play, cards_left: int) -> None:
        print(f"{player.name}: {format_cards(play.cards)}  (maradt: {cards_left})")

    def player_passed(self, player: Player) -> None:
        print(f"{player.name}: passz")

    def player_finished(self, player: Player, place: int) -> None:
        print(f"*** {player.name} kiment, helyezés: {place}. ***")

    def trick_won(self, player: Player) -> None:
        print(f"--- A kört vitte: {player.name} ---")


def print_ranking(ranking: list[Player]) -> None:
    print("\nAz új társadalmi rend:")
    ranked_titles = zip(ranking, titles(len(ranking)), strict=True)
    for place, (player, title) in enumerate(ranked_titles, start=1):
        print(f"{place:>3}. {player.name} - {TITLE_LABELS[title]}")


def parse_arguments(arguments: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="the-marsh-game", description="A Mocsár kártyajáték"
    )
    parser.add_argument(
        "--players",
        type=int,
        choices=range(MIN_PLAYERS, MAX_PLAYERS + 1),
        default=MIN_PLAYERS,
        help="játékosok száma veled együtt (alapértelmezés: %(default)s)",
    )
    parser.add_argument("--seed", type=int, help="megismételhető játékhoz")
    return parser.parse_args(arguments)


def run(player_count: int, rng: Random, read_line: ReadLine = input) -> None:
    human = HumanPlayer(HUMAN_NAME, read_line)
    players = [human, *create_bots(player_count - 1, rng)]
    game = Game(players, ConsoleObserver(human), rng)
    print(HELP)
    while True:
        print_ranking(game.play_round())
        if read_line("\nJöhet a következő játék? [I/n] ").strip().lower() in {"n", "nem"}:
            return


def main() -> None:
    arguments = parse_arguments()
    try:
        run(arguments.players, Random(arguments.seed))
    except (KeyboardInterrupt, EOFError):
        print("\nViszlát!")
