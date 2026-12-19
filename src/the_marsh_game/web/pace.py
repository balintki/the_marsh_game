"""Animation speed, shared by everything that moves."""

import asyncio
from itertools import cycle

import flet as ft


class Pace:
    def __init__(self) -> None:
        self._speeds = cycle([1, 2, 4])
        self.speed = next(self._speeds)

    def switch(self) -> None:
        self.speed = next(self._speeds)

    def animation(
        self,
        milliseconds: int,
        curve: ft.AnimationCurve = ft.AnimationCurve.EASE_OUT_CUBIC,
    ) -> ft.Animation:
        return ft.Animation(duration=round(milliseconds / self.speed), curve=curve)

    async def wait(self, milliseconds: int) -> None:
        await asyncio.sleep(milliseconds / 1000 / self.speed)
