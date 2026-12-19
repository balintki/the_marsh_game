import pytest

from the_marsh_game.web.layout import (
    CARD_WIDTH,
    SEAT_HEIGHT,
    SEAT_WIDTH,
    STAGE_WIDTH,
    TABLE_CENTER,
    hand_spots,
    seat_spot,
)


def test_you_sit_at_the_bottom_and_play_goes_to_the_left():
    you, next_player = seat_spot(3, 3, 8), seat_spot(4, 3, 8)
    assert you.x == pytest.approx(TABLE_CENTER.x)
    assert you.y > TABLE_CENTER.y
    assert next_player.x < you.x


@pytest.mark.parametrize("seat_count", range(7, 13))
def test_seats_do_not_overlap(seat_count):
    spots = [seat_spot(seat, 0, seat_count) for seat in range(seat_count)]
    for index, one in enumerate(spots):
        for other in spots[index + 1 :]:
            is_apart_x = abs(one.x - other.x) >= SEAT_WIDTH
            is_apart_y = abs(one.y - other.y) >= SEAT_HEIGHT
            assert is_apart_x or is_apart_y


def test_large_hand_fits_on_the_stage():
    spots = hand_spots(20)
    assert spots[0].x >= CARD_WIDTH / 2
    assert spots[-1].x <= STAGE_WIDTH - CARD_WIDTH / 2
