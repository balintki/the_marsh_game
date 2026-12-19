"""Panels shown over the table between rounds."""

from collections.abc import Awaitable, Callable

import flet as ft

from the_marsh_game.labels import TITLE_LABELS
from the_marsh_game.protocol import RankedPlayer
from the_marsh_game.society import MAX_PLAYERS, MIN_PLAYERS
from the_marsh_game.web.seat_view import TITLE_ICONS


def start_panel(on_start: Callable[[int], Awaitable[None]]) -> ft.Control:
    player_count = ft.Slider(
        min=MIN_PLAYERS,
        max=MAX_PLAYERS,
        divisions=MAX_PLAYERS - MIN_PLAYERS,
        value=MIN_PLAYERS,
        label="{value}",
        width=300,
    )

    async def start() -> None:
        await on_start(round(player_count.value))

    return _panel(
        "A Mocsár",
        [
            ft.Text("Szabadulj meg a lapjaidtól elsőként, és te leszel a király!"),
            ft.Text(f"Játékosok száma ({MIN_PLAYERS}-{MAX_PLAYERS}):"),
            player_count,
            ft.FilledButton("Játék indítása", on_click=start),
        ],
    )


def ranking_panel(
    ranking: list[RankedPlayer], on_next: Callable[[], Awaitable[None]]
) -> ft.Control:
    rows = [
        ft.Row(
            [
                ft.Text(f"{place}.", size=16, width=26),
                ft.Icon(TITLE_ICONS[player.title], size=18, color="#7b1e2b"),
                ft.Text(f"{player.name} - {TITLE_LABELS[player.title]}", size=16),
            ],
            width=230,
        )
        for place, player in enumerate(ranking, start=1)
    ]
    return _panel(
        "Az új társadalmi rend",
        [*rows, ft.FilledButton("Következő játék", on_click=on_next)],
    )


def error_panel(text: str, on_retry: Callable[[], None]) -> ft.Control:
    return _panel(
        "Nincs kapcsolat",
        [ft.Text(text), ft.FilledButton("Újra", on_click=on_retry)],
    )


def _panel(title: str, content: list[ft.Control]) -> ft.Control:
    return ft.Container(
        ft.Container(
            ft.Column(
                [ft.Text(title, size=28, weight=ft.FontWeight.BOLD), *content],
                tight=True,
                spacing=10,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            bgcolor="#f5efdf",
            border_radius=18,
            padding=30,
            shadow=ft.BoxShadow(blur_radius=40, color="#aa000000"),
        ),
        alignment=ft.Alignment.CENTER,
        bgcolor="#66000000",
        left=0,
        top=0,
        right=0,
        bottom=0,
    )
