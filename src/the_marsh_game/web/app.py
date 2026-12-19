"""Web UI process: one page per browser tab, each with its own server connection."""

import argparse
from functools import partial

import flet as ft
from websockets.asyncio.client import ClientConnection, connect
from websockets.exceptions import WebSocketException

from the_marsh_game.cards import Card
from the_marsh_game.protocol import (
    ClientMessage,
    NextRound,
    PassTurn,
    PlayCards,
    RoundFinished,
    StartGame,
    parse_server_message,
)
from the_marsh_game.web.layout import STAGE_HEIGHT, STAGE_WIDTH
from the_marsh_game.web.pace import Pace
from the_marsh_game.web.panels import error_panel, ranking_panel, start_panel
from the_marsh_game.web.seat_view import GOLD
from the_marsh_game.web.table_view import TableView

DEFAULT_SERVER_URL = "ws://127.0.0.1:8000/game"
DEFAULT_PORT = 8550


class GamePage:
    def __init__(self, page: ft.Page, server_url: str) -> None:
        self._page = page
        self._server_url = server_url
        self._connection: ClientConnection | None = None
        self._pace = Pace()
        self._table = TableView(self._pace, self._play, self._pass)
        self._panel = ft.Stack(left=0, top=0, right=0, bottom=0, visible=False)
        self._speed_button = ft.TextButton(
            self._speed_label(),
            on_click=self._switch_speed,
            style=ft.ButtonStyle(color=GOLD),
            right=12,
            top=8,
        )

    def open(self) -> None:
        self._page.title = "A Mocsár"
        self._page.bgcolor = "#18211c"
        self._page.padding = 0
        self._page.theme_mode = ft.ThemeMode.LIGHT
        self._page.on_resize = self._fit_to_window
        self._page.on_close = self._disconnect
        self._page.add(
            ft.Stack(
                [self._table.control, self._panel, self._speed_button], expand=True
            )
        )
        self._fit_to_window()
        self._show_start_panel()

    def _fit_to_window(self) -> None:
        width, height = self._page.width, self._page.height
        if not width or not height:
            return
        stage = self._table.control
        stage.left = (width - STAGE_WIDTH) / 2
        stage.top = (height - STAGE_HEIGHT) / 2
        stage.scale = min(width / STAGE_WIDTH, height / STAGE_HEIGHT)
        self._page.update()

    def _show_start_panel(self) -> None:
        self._show_panel(start_panel(self._start_game))

    def _show_panel(self, panel: ft.Control | None) -> None:
        self._panel.controls = [panel] if panel else []
        self._panel.visible = panel is not None
        self._page.update()

    async def _start_game(self, player_count: int) -> None:
        self._show_panel(None)
        try:
            # Animations are slower than the server, so messages must be able to wait
            # in an unlimited queue without blocking the connection's keepalive.
            async with connect(self._server_url, max_queue=None) as connection:
                self._connection = connection
                await self._send(StartGame(player_count=player_count))
                async for text in connection:
                    message = parse_server_message(text)
                    if isinstance(message, RoundFinished):
                        self._show_panel(
                            ranking_panel(message.ranking, self._next_round)
                        )
                    else:
                        await self._table.show(message)
        except (OSError, WebSocketException):
            pass
        self._connection = None
        self._show_panel(
            error_panel(
                f"Nem érem el a játékszervert: {self._server_url}",
                self._show_start_panel,
            )
        )

    async def _send(self, message: ClientMessage) -> None:
        if self._connection:
            await self._connection.send(message.model_dump_json())

    async def _play(self, cards: list[Card]) -> None:
        await self._send(PlayCards(cards=cards))

    async def _pass(self) -> None:
        await self._send(PassTurn())

    async def _next_round(self) -> None:
        self._show_panel(None)
        await self._send(NextRound())

    async def _disconnect(self) -> None:
        if self._connection:
            await self._connection.close()

    def _speed_label(self) -> str:
        return f"Sebesség: {self._pace.speed}x"

    def _switch_speed(self) -> None:
        self._pace.switch()
        self._speed_button.content = self._speed_label()
        self._speed_button.update()


def _open_page(page: ft.Page, server_url: str) -> None:
    GamePage(page, server_url).open()


def main() -> None:
    parser = argparse.ArgumentParser(description="The Marsh web UI")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    parser.add_argument("--server", default=DEFAULT_SERVER_URL, help="game server URL")
    arguments = parser.parse_args()
    ft.run(
        partial(_open_page, server_url=arguments.server),
        host="127.0.0.1",
        port=arguments.port,
        view=ft.AppView.WEB_BROWSER,
        no_cdn=True,
    )
