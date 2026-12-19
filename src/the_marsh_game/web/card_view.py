"""A playing card that can fly, turn over and fade."""

from collections.abc import Callable

import flet as ft

from the_marsh_game.cards import Card, Suit
from the_marsh_game.labels import RANK_LABELS
from the_marsh_game.web.layout import CARD_HEIGHT, CARD_WIDTH, Spot
from the_marsh_game.web.pace import Pace

FLIP_HALF_MS = 110

SUIT_ICONS = {
    Suit.CLUBS: ft.CupertinoIcons.SUIT_CLUB_FILL,
    Suit.DIAMONDS: ft.CupertinoIcons.SUIT_DIAMOND_FILL,
    Suit.HEARTS: ft.CupertinoIcons.SUIT_HEART_FILL,
    Suit.SPADES: ft.CupertinoIcons.SUIT_SPADE_FILL,
}
RED, BLACK, PURPLE = "#c62828", "#1c1c1c", "#6a1b9a"
RED_SUITS = {Suit.DIAMONDS, Suit.HEARTS}


class CardView:
    """Changes made here become visible when the caller updates the stage."""

    def __init__(
        self,
        spot: Spot,
        pace: Pace,
        card: Card | None = None,
        face_up: bool = False,
        on_click: Callable[["CardView"], None] | None = None,
    ) -> None:
        self.card = card
        self._pace = pace
        self.control = ft.Container(
            width=CARD_WIDTH,
            height=CARD_HEIGHT,
            border_radius=9,
            shadow=ft.BoxShadow(
                blur_radius=7, color="#66000000", offset=ft.Offset(1, 3)
            ),
            rotate=ft.Rotate(angle=spot.angle),
            scale=ft.Scale(scale_x=1, scale_y=1),
            opacity=1,
            on_click=(lambda _: on_click(self)) if on_click else None,
        )
        self._place(spot)
        self.show_side(face_up)

    def show_side(self, face_up: bool) -> None:
        if face_up and self.card:
            self.control.content = _face(self.card)
            self.control.bgcolor = "#fffdf6"
            self.control.border = ft.Border.all(1, "#bdb6a4")
        else:
            self.control.content = _back()
            self.control.bgcolor = "#7b1e2b"
            self.control.border = ft.Border.all(4, "#f3ead3")

    def fly_to(
        self,
        spot: Spot,
        milliseconds: int,
        curve: ft.AnimationCurve = ft.AnimationCurve.EASE_OUT_CUBIC,
    ) -> None:
        animation = self._pace.animation(milliseconds, curve)
        self.control.animate_position = animation
        self.control.animate_rotation = animation
        self._place(spot)
        self.control.rotate = ft.Rotate(angle=spot.angle)

    def fade_to(self, opacity: float, milliseconds: int) -> None:
        self.control.animate_opacity = self._pace.animation(milliseconds)
        self.control.opacity = opacity

    def _place(self, spot: Spot) -> None:
        self.control.left = spot.x - CARD_WIDTH / 2
        self.control.top = spot.y - CARD_HEIGHT / 2

    def narrow(self, is_narrow: bool) -> None:
        """Half of a flip: the card turns edge-on, or back to full width."""
        self.control.animate_scale = self._pace.animation(
            FLIP_HALF_MS, ft.AnimationCurve.LINEAR
        )
        self.control.scale = ft.Scale(scale_x=0.02 if is_narrow else 1, scale_y=1)


async def flip_up(cards: list[CardView], pace: Pace, update: Callable[[], None]) -> None:
    for card in cards:
        card.narrow(True)
    update()
    await pace.wait(FLIP_HALF_MS)
    for card in cards:
        card.show_side(face_up=True)
        card.narrow(False)
    update()
    await pace.wait(FLIP_HALF_MS)


def _face(card: Card) -> ft.Control:
    if card.suit is None:
        return _face_content(ft.Icons.STAR, "JOLLY", PURPLE, corner_size=12)
    color = RED if card.suit in RED_SUITS else BLACK
    return _face_content(
        SUIT_ICONS[card.suit], RANK_LABELS[card.rank], color, corner_size=21
    )


def _face_content(
    icon: ft.IconData, label: str, color: str, corner_size: int
) -> ft.Control:
    return ft.Stack(
        [
            ft.Container(
                ft.Icon(icon, size=40, color=color),
                alignment=ft.Alignment.CENTER,
                padding=ft.Padding.only(top=22),
            ),
            ft.Column(
                [
                    ft.Text(
                        label,
                        size=corner_size,
                        color=color,
                        weight=ft.FontWeight.BOLD,
                        height=corner_size * 1.15,
                    ),
                    ft.Icon(icon, size=14, color=color),
                ],
                left=6,
                top=3,
                spacing=0,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            ),
        ],
        expand=True,
    )


def _back() -> ft.Control:
    return ft.Container(
        ft.Icon(ft.Icons.WATER, color="#d9b46a", size=30),
        alignment=ft.Alignment.CENTER,
        border=ft.Border.all(1, "#d9b46a"),
        border_radius=4,
        margin=3,
    )
