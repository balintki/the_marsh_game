"""Where things are on the table, in stage pixels. No UI code, only geometry."""

from dataclasses import dataclass
from math import cos, pi, sin

STAGE_WIDTH, STAGE_HEIGHT = 1280, 820
CARD_WIDTH, CARD_HEIGHT = 76, 108
SEAT_WIDTH, SEAT_HEIGHT = 150, 58

TABLE_CENTER_X, TABLE_CENTER_Y = STAGE_WIDTH / 2, 320
SEAT_RADIUS_X, SEAT_RADIUS_Y = 540, 258

HAND_CENTER_Y = 742
HAND_MAX_WIDTH = 1000
HAND_MAX_SPACING = 62
PILE_SPACING = 34
SELECTED_LIFT = 26


@dataclass(frozen=True)
class Spot:
    """The centre of something on the stage, and its rotation in radians."""

    x: float
    y: float
    angle: float = 0


TABLE_CENTER = Spot(TABLE_CENTER_X, TABLE_CENTER_Y)
DISCARD_SPOT = Spot(STAGE_WIDTH + CARD_WIDTH, -CARD_HEIGHT, angle=1.5)


def seat_spot(seat: int, your_seat: int, seat_count: int) -> Spot:
    """You sit at the bottom; the next seats follow clockwise, so to the left."""
    turn = (seat - your_seat) % seat_count / seat_count
    angle = pi / 2 + 2 * pi * turn
    return Spot(
        TABLE_CENTER_X + SEAT_RADIUS_X * cos(angle),
        TABLE_CENTER_Y + SEAT_RADIUS_Y * sin(angle),
    )


def hand_spots(card_count: int) -> list[Spot]:
    """A slightly curved fan that gets tighter as the number of cards grows."""
    spacing = min(HAND_MAX_SPACING, HAND_MAX_WIDTH / max(card_count, 1))
    middle = (card_count - 1) / 2
    return [
        Spot(
            STAGE_WIDTH / 2 + (index - middle) * spacing,
            HAND_CENTER_Y + 0.35 * (index - middle) ** 2,
            angle=0.012 * (index - middle),
        )
        for index in range(card_count)
    ]


def pile_spots(card_count: int, tilt: float) -> list[Spot]:
    """Cards of one play next to each other, with a tilt that makes the pile look thrown."""
    middle = (card_count - 1) / 2
    return [
        Spot(
            TABLE_CENTER_X + (index - middle) * PILE_SPACING * cos(tilt),
            TABLE_CENTER_Y + (index - middle) * PILE_SPACING * sin(tilt),
            angle=tilt,
        )
        for index in range(card_count)
    ]
