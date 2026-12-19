"""A player's place at the table: name, title, number of cards, and a speech bubble."""

import flet as ft

from the_marsh_game.labels import TITLE_LABELS
from the_marsh_game.protocol import Seat
from the_marsh_game.society import Title
from the_marsh_game.web.layout import SEAT_HEIGHT, SEAT_WIDTH, Spot
from the_marsh_game.web.pace import Pace

GOLD = "#e8c468"
SHAKES = [-0.06, 0.06, -0.04, 0.0]
SHAKE_MS = 70
BUBBLE_WIDTH, BUBBLE_HEIGHT = 84, 34
BUBBLE_VISIBLE_MS = 700
TITLE_ICONS = {
    Title.KING: ft.Icons.CASTLE,
    Title.DUKE: ft.Icons.SHIELD,
    Title.CHANCELLOR: ft.Icons.HISTORY_EDU,
    Title.CITIZEN: ft.Icons.HOME,
    Title.PEASANT: ft.Icons.AGRICULTURE,
    Title.SERF: ft.Icons.HIKING,
}


class SeatView:
    """Changes made here become visible when the caller updates the stage."""

    def __init__(self, seat: Seat, spot: Spot, pace: Pace) -> None:
        self.spot = spot
        self._pace = pace
        self._count = ft.Text(
            str(seat.card_count), size=17, weight=ft.FontWeight.BOLD, color="#ffffff"
        )
        self._subtitle = ft.Text(
            TITLE_LABELS[seat.title] if seat.title else "",
            size=12,
            color="#d8d2bd",
            visible=seat.title is not None,
        )
        title_icon = ft.Icon(
            TITLE_ICONS[seat.title] if seat.title else None,
            size=18,
            color=GOLD,
            visible=seat.title is not None,
        )
        self._badge = ft.Container(
            ft.Row(
                [
                    title_icon,
                    ft.Column(
                        [
                            ft.Text(
                                seat.name,
                                size=15,
                                weight=ft.FontWeight.BOLD,
                                color="#ffffff",
                            ),
                            self._subtitle,
                        ],
                        spacing=0,
                        alignment=ft.MainAxisAlignment.CENTER,
                        expand=True,
                    ),
                    ft.Container(
                        self._count,
                        width=30,
                        height=40,
                        bgcolor="#7b1e2b",
                        border=ft.Border.all(2, "#f3ead3"),
                        border_radius=5,
                        alignment=ft.Alignment.CENTER,
                    ),
                ],
                spacing=6,
            ),
            width=SEAT_WIDTH,
            height=SEAT_HEIGHT,
            left=spot.x - SEAT_WIDTH / 2,
            top=spot.y - SEAT_HEIGHT / 2,
            padding=ft.Padding.symmetric(horizontal=10),
            border_radius=14,
            bgcolor="#1f2a24",
            rotate=ft.Rotate(angle=0),
            opacity=1,
        )
        self._bubble = ft.Container(
            ft.Text("Passz", size=15, weight=ft.FontWeight.BOLD, color="#1f2a24"),
            width=BUBBLE_WIDTH,
            height=BUBBLE_HEIGHT,
            left=spot.x - BUBBLE_WIDTH / 2,
            top=spot.y - SEAT_HEIGHT / 2 - BUBBLE_HEIGHT + 6,
            alignment=ft.Alignment.CENTER,
            bgcolor="#ffffff",
            border_radius=17,
            opacity=0,
            scale=0.2,
        )
        self.highlight(False)
        self.controls: list[ft.Control] = [self._badge, self._bubble]

    def highlight(self, is_active: bool) -> None:
        self._badge.border = ft.Border.all(3, GOLD if is_active else "#4d5f54")
        self._badge.shadow = (
            ft.BoxShadow(blur_radius=22, spread_radius=3, color=GOLD)
            if is_active
            else None
        )

    def set_count(self, card_count: int) -> None:
        self._count.value = str(card_count)

    def show_finished(self, place: int) -> None:
        self._subtitle.value = f"{place}. hely"
        self._subtitle.color = GOLD
        self._subtitle.visible = True
        self._badge.opacity = 0.65

    async def pass_turn(self) -> None:
        """Shake the head and say it; the bubble fades while the game goes on."""
        self._bubble.animate_scale = self._pace.animation(
            260, ft.AnimationCurve.EASE_OUT_BACK
        )
        self._bubble.animate_opacity = self._pace.animation(140)
        self._bubble.scale = 1
        self._bubble.opacity = 1
        self._bubble.update()
        for angle in SHAKES:
            self._badge.animate_rotation = self._pace.animation(SHAKE_MS)
            self._badge.rotate = ft.Rotate(angle=angle)
            self._badge.update()
            await self._pace.wait(SHAKE_MS)

    async def hide_bubble(self) -> None:
        await self._pace.wait(BUBBLE_VISIBLE_MS)
        self._bubble.animate_opacity = self._pace.animation(250)
        self._bubble.opacity = 0
        self._bubble.scale = 0.2
        self._bubble.update()
