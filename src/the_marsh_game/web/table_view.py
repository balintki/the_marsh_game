"""The card table: turns server messages into animations, and clicks into callbacks."""

import asyncio
from collections.abc import Awaitable, Callable
from random import uniform

import flet as ft

from the_marsh_game.cards import Card
from the_marsh_game.protocol import (
    CardsExchanged,
    CardsPlayed,
    PlayerFinished,
    PlayerPassed,
    PlayRejected,
    RoundStarted,
    ServerMessage,
    TrickWon,
    YourTurn,
)
from the_marsh_game.web.card_view import CardView, flip_up
from the_marsh_game.web.layout import (
    DISCARD_SPOT,
    SEAT_RADIUS_X,
    SEAT_RADIUS_Y,
    SELECTED_LIFT,
    STAGE_HEIGHT,
    STAGE_WIDTH,
    TABLE_CENTER,
    Spot,
    hand_spots,
    pile_spots,
    seat_spot,
)
from the_marsh_game.web.pace import Pace
from the_marsh_game.web.seat_view import GOLD, SeatView

FIRST_FRAME_MS = 40  # new controls must be drawn once before they can animate
DEAL_LAPS = 2
DEAL_STEP_MS = 45
DEAL_FLIGHT_MS = 320
THROW_MS = 380
HAND_MOVE_MS = 220
EXCHANGE_MS = 900
SWEEP_MS = 480
UNPLAYABLE_OPACITY = 0.45
BUTTON_STYLE = ft.ButtonStyle(
    color={
        ft.ControlState.DISABLED: "#8fa096",
        ft.ControlState.DEFAULT: "#1f2a24",
    },
    bgcolor={
        ft.ControlState.DISABLED: "#2c3a33",
        ft.ControlState.DEFAULT: GOLD,
    },
)


class TableView:
    def __init__(
        self,
        pace: Pace,
        on_play: Callable[[list[Card]], Awaitable[None]],
        on_pass: Callable[[], Awaitable[None]],
    ) -> None:
        self._pace = pace
        self._on_play = on_play
        self._on_pass = on_pass

        self._seats: list[SeatView] = []
        self._your_seat = 0
        self._hand: list[CardView] = []
        self._pile: list[CardView] = []
        self._selected: list[CardView] = []
        self._turn: YourTurn | None = None
        self._chose_to_pass = False
        self._background_tasks: set[asyncio.Task[None]] = set()

        self._seat_layer = _full_size_layer()
        self._card_layer = _full_size_layer()
        self._status = ft.Text(
            size=19, color="#f3ead3", text_align=ft.TextAlign.CENTER
        )
        self._play_button = ft.Button(
            "Lerakom",
            icon=ft.Icons.ARROW_UPWARD,
            style=BUTTON_STYLE,
            on_click=self._play_clicked,
        )
        self._pass_button = ft.Button(
            "Passz",
            icon=ft.Icons.BACK_HAND,
            style=BUTTON_STYLE,
            on_click=self._pass_clicked,
        )
        self._buttons = ft.Row(
            [self._play_button, self._pass_button],
            alignment=ft.MainAxisAlignment.CENTER,
            left=0,
            right=0,
            top=618,
            visible=False,
        )
        self.control = ft.Stack(
            [
                _felt(),
                self._seat_layer,
                self._card_layer,
                ft.Container(
                    self._status,
                    left=0,
                    right=0,
                    top=432,
                    alignment=ft.Alignment.CENTER,
                    ignore_interactions=True,
                ),
                self._buttons,
            ],
            width=STAGE_WIDTH,
            height=STAGE_HEIGHT,
            clip_behavior=ft.ClipBehavior.NONE,
        )

    async def show(self, message: ServerMessage) -> None:
        """Animate one message; returns when the next one may start."""
        match message:
            case RoundStarted():
                await self._start_round(message)
            case CardsExchanged():
                await self._exchange(message)
            case YourTurn():
                self._start_turn(message)
            case PlayRejected():
                self._set_status("Ezt most nem rakhatod le.")
                if self._turn:
                    self._start_turn(self._turn, keep_status=True)
            case CardsPlayed():
                await self._throw_cards(message)
            case PlayerPassed():
                await self._pass(message.seat)
            case PlayerFinished():
                self._seats[message.seat].show_finished(message.place)
                self.control.update()
                await self._pace.wait(500)
            case TrickWon():
                await self._sweep_pile(message.seat)

    # Dealing and exchange

    async def _start_round(self, message: RoundStarted) -> None:
        self._your_seat = message.your_seat
        self._hand, self._pile, self._selected = [], [], []
        self._turn = None
        self._buttons.visible = False
        self._seats = [
            SeatView(
                seat,
                seat_spot(number, message.your_seat, len(message.seats)),
                self._pace,
            )
            for number, seat in enumerate(message.seats)
        ]
        self._seat_layer.controls = [
            control for seat in self._seats for control in seat.controls
        ]
        self._card_layer.controls = []
        self._set_status("Osztás...")
        self.control.update()

        await self._deal_to_seats()
        await self._deal_your_hand(message.your_hand)
        self._set_status("")
        self.control.update()

    async def _deal_to_seats(self) -> None:
        """A few laps of card backs stand for the whole deal, which goes to the right."""
        dealer = self._seats[-1]
        receivers = [*reversed(self._seats[:-1]), dealer] * DEAL_LAPS
        backs = [CardView(dealer.spot, self._pace) for _ in receivers]
        self._card_layer.controls = [back.control for back in backs]
        self.control.update()
        await self._pace.wait(FIRST_FRAME_MS)
        for back, receiver in zip(backs, receivers, strict=True):
            back.fly_to(receiver.spot, DEAL_FLIGHT_MS)
            back.fade_to(0, DEAL_FLIGHT_MS * 2)
            back.control.update()
            await self._pace.wait(DEAL_STEP_MS)
        await self._pace.wait(DEAL_FLIGHT_MS)
        self._card_layer.controls = []

    async def _deal_your_hand(self, cards: list[Card]) -> None:
        start = self._seats[self._your_seat].spot
        self._hand = [self._hand_card(card, start, face_up=False) for card in cards]
        self._card_layer.controls = [view.control for view in self._hand]
        self.control.update()
        await self._pace.wait(FIRST_FRAME_MS)
        self._arrange_hand(DEAL_FLIGHT_MS)
        self.control.update()
        await self._pace.wait(DEAL_FLIGHT_MS)
        await flip_up(self._hand, self._pace, self._card_layer.update)

    async def _exchange(self, message: CardsExchanged) -> None:
        aristocrat = self._seats[message.aristocrat]
        peasant = self._seats[message.peasant]
        aristocrat.highlight(True)
        peasant.highlight(True)
        self._set_status(f"Lapcsere: {message.card_count} lap")

        if message.tribute is None or message.alms is None:
            await self._exchange_between_others(aristocrat, peasant, message.card_count)
        elif message.aristocrat == self._your_seat:
            await self._exchange_yours(peasant, message.alms, message.tribute)
        else:
            await self._exchange_yours(aristocrat, message.tribute, message.alms)

        aristocrat.highlight(False)
        peasant.highlight(False)
        self._set_status("")
        self.control.update()

    async def _exchange_between_others(
        self, one: SeatView, other: SeatView, card_count: int
    ) -> None:
        to_other = self._add_cards([None] * card_count, one.spot)
        to_one = self._add_cards([None] * card_count, other.spot)
        self.control.update()
        await self._pace.wait(FIRST_FRAME_MS)
        self._fly_side_by_side(to_other, other.spot)
        self._fly_side_by_side(to_one, one.spot)
        self.control.update()
        await self._pace.wait(EXCHANGE_MS)
        self._remove_cards(to_other + to_one)

    async def _exchange_yours(
        self, partner: SeatView, given: list[Card], received: list[Card]
    ) -> None:
        leaving = self._take_from_hand(given)
        arriving = [
            self._hand_card(card, partner.spot, face_up=True) for card in received
        ]
        self._card_layer.controls += [view.control for view in arriving]
        self.control.update()
        await self._pace.wait(FIRST_FRAME_MS)

        self._fly_side_by_side(arriving, TABLE_CENTER)
        self._fly_side_by_side(leaving, partner.spot)
        for view in leaving:
            view.fade_to(0, EXCHANGE_MS * 2)
        self.control.update()
        await self._pace.wait(EXCHANGE_MS * 2)

        self._remove_cards(leaving)
        self._hand = sorted(self._hand + arriving, key=lambda view: view.card)
        self._bring_hand_to_order()
        self._arrange_hand(THROW_MS)
        self.control.update()
        await self._pace.wait(THROW_MS)

    def _fly_side_by_side(self, views: list[CardView], target: Spot) -> None:
        for index, view in enumerate(views):
            shift = (index - (len(views) - 1) / 2) * 44
            view.fly_to(
                Spot(target.x + shift, target.y),
                EXCHANGE_MS,
                ft.AnimationCurve.EASE_IN_OUT_CUBIC,
            )

    # Playing

    async def _throw_cards(self, message: CardsPlayed) -> None:
        self._highlight_only(message.seat)
        self._set_status("")
        is_yours = message.seat == self._your_seat
        if is_yours:
            views = self._take_from_hand(message.cards)
            self._card_layer.controls = [
                *(c for c in self._card_layer.controls if c not in _controls(views)),
                *_controls(views),
            ]
            self._arrange_hand(HAND_MOVE_MS)
        else:
            views = self._add_cards(message.cards, self._seats[message.seat].spot)
            self.control.update()
            await self._pace.wait(FIRST_FRAME_MS)

        spots = pile_spots(len(views), tilt=uniform(-0.22, 0.22))
        for view, spot in zip(views, spots, strict=True):
            view.fly_to(spot, THROW_MS)
        self._seats[message.seat].set_count(message.cards_left)
        self._pile += views
        self.control.update()
        if not is_yours:
            await flip_up(views, self._pace, self._card_layer.update)
        await self._pace.wait(THROW_MS)

    async def _pass(self, seat: int) -> None:
        self._highlight_only(seat)
        if seat == self._your_seat and not self._chose_to_pass:
            self._set_status("Nem tudsz rakni.")
        self._chose_to_pass = False
        self.control.update()
        await self._seats[seat].pass_turn()
        self._run_in_background(self._seats[seat].hide_bubble())
        await self._pace.wait(120)

    async def _sweep_pile(self, winner: int) -> None:
        self._highlight_only(winner)
        self._set_status("")
        self.control.update()
        await self._pace.wait(500)
        for view in self._pile:
            view.fly_to(DISCARD_SPOT, SWEEP_MS, ft.AnimationCurve.EASE_IN_CUBIC)
            view.fade_to(0, SWEEP_MS)
        self.control.update()
        await self._pace.wait(SWEEP_MS)
        self._remove_cards(self._pile)
        self._pile = []
        self.control.update()

    # Your turn

    def _start_turn(self, turn: YourTurn, keep_status: bool = False) -> None:
        self._turn = turn
        self._highlight_only(self._your_seat)
        for view in self._hand:
            view.fade_to(1 if view.card in turn.playable else UNPLAYABLE_OPACITY, 150)
        if not keep_status:
            self._set_status(
                f"Te jössz: {turn.cards_to_play} nagyobb lap kell"
                if turn.cards_to_play
                else "Te hívsz: rakj le egy vagy több egyforma lapot"
            )
        self._pass_button.disabled = turn.cards_to_play is None
        self._buttons.visible = True
        self._refresh_play_button()
        self.control.update()

    def _card_clicked(self, view: CardView) -> None:
        if not self._turn or view.card not in self._turn.playable:
            return
        if view in self._selected:
            self._selected.remove(view)
        else:
            self._selected.append(view)
        self._arrange_hand(140)
        self._refresh_play_button()
        self.control.update()

    def _refresh_play_button(self) -> None:
        needed = self._turn.cards_to_play if self._turn else None
        count = len(self._selected)
        self._play_button.disabled = count != needed if needed else count == 0

    async def _play_clicked(self) -> None:
        if not self._turn or not self._selected:
            return
        cards = [view.card for view in self._selected]
        self._end_turn()
        await self._on_play(cards)

    async def _pass_clicked(self) -> None:
        if not self._turn:
            return
        self._chose_to_pass = True
        self._selected = []
        self._end_turn()
        self._arrange_hand(HAND_MOVE_MS)
        self.control.update()
        await self._on_pass()

    def _end_turn(self) -> None:
        """Runs before anything is sent, so a double click cannot play twice."""
        self._turn = None
        self._buttons.visible = False
        self._set_status("")
        for view in self._hand:
            view.fade_to(1, 150)
        self.control.update()

    # Helpers

    def _hand_card(self, card: Card, spot: Spot, face_up: bool) -> CardView:
        return CardView(spot, self._pace, card, face_up, on_click=self._card_clicked)

    def _add_cards(self, cards: list[Card] | list[None], spot: Spot) -> list[CardView]:
        views = [CardView(spot, self._pace, card) for card in cards]
        self._card_layer.controls += _controls(views)
        return views

    def _remove_cards(self, views: list[CardView]) -> None:
        removed = _controls(views)
        self._card_layer.controls = [
            control for control in self._card_layer.controls if control not in removed
        ]

    def _take_from_hand(self, cards: list[Card]) -> list[CardView]:
        """Two decks contain equal cards, so prefer the ones that were selected."""
        taken = []
        for card in cards:
            candidates = [view for view in self._hand if view.card == card]
            view = next((v for v in candidates if v in self._selected), candidates[0])
            self._hand.remove(view)
            taken.append(view)
        self._selected = []
        return taken

    def _arrange_hand(self, milliseconds: int) -> None:
        for view, spot in zip(self._hand, hand_spots(len(self._hand)), strict=True):
            lift = SELECTED_LIFT if view in self._selected else 0
            view.fly_to(Spot(spot.x, spot.y - lift, spot.angle), milliseconds)

    def _bring_hand_to_order(self) -> None:
        self._remove_cards(self._hand)
        self._card_layer.controls += _controls(self._hand)

    def _highlight_only(self, active: int) -> None:
        for number, seat in enumerate(self._seats):
            seat.highlight(number == active)

    def _set_status(self, text: str) -> None:
        self._status.value = text

    def _run_in_background(self, work: Awaitable[None]) -> None:
        task = asyncio.ensure_future(work)
        self._background_tasks.add(task)  # asyncio itself keeps only weak references
        task.add_done_callback(self._background_tasks.discard)


def _controls(views: list[CardView]) -> list[ft.Control]:
    return [view.control for view in views]


def _full_size_layer() -> ft.Stack:
    return ft.Stack(
        width=STAGE_WIDTH,
        height=STAGE_HEIGHT,
        clip_behavior=ft.ClipBehavior.NONE,
    )


def _felt() -> ft.Control:
    width, height = SEAT_RADIUS_X * 2 - 40, SEAT_RADIUS_Y * 2 - 10
    return ft.Container(
        width=width,
        height=height,
        left=TABLE_CENTER.x - width / 2,
        top=TABLE_CENTER.y - height / 2,
        border_radius=height / 2,
        border=ft.Border.all(12, "#4a3222"),
        gradient=ft.RadialGradient(colors=["#3f7a55", "#255239"], radius=0.9),
        shadow=ft.BoxShadow(blur_radius=30, color="#99000000"),
    )
