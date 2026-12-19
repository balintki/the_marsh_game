"""JSON messages between the game server and a frontend. Seats are indexes into the seating."""

from typing import Annotated, Literal

from pydantic import BaseModel, Field, TypeAdapter

from the_marsh_game.cards import Card
from the_marsh_game.society import MAX_PLAYERS, MIN_PLAYERS, Title


class StartGame(BaseModel):
    type: Literal["start_game"] = "start_game"
    player_count: int = Field(ge=MIN_PLAYERS, le=MAX_PLAYERS)


class PlayCards(BaseModel):
    type: Literal["play_cards"] = "play_cards"
    cards: list[Card]


class PassTurn(BaseModel):
    type: Literal["pass_turn"] = "pass_turn"


class NextRound(BaseModel):
    type: Literal["next_round"] = "next_round"


class Seat(BaseModel):
    name: str
    title: Title | None
    card_count: int


class RoundStarted(BaseModel):
    type: Literal["round_started"] = "round_started"
    seats: list[Seat]
    your_seat: int
    your_hand: list[Card]


class CardsExchanged(BaseModel):
    """The cards are only included if the receiver of the message took part."""

    type: Literal["cards_exchanged"] = "cards_exchanged"
    aristocrat: int
    peasant: int
    card_count: int
    tribute: list[Card] | None = None
    alms: list[Card] | None = None


class YourTurn(BaseModel):
    type: Literal["your_turn"] = "your_turn"
    cards_to_play: int | None = Field(description="None when leading: any number")
    playable: list[Card]


class PlayRejected(BaseModel):
    type: Literal["play_rejected"] = "play_rejected"


class CardsPlayed(BaseModel):
    type: Literal["cards_played"] = "cards_played"
    seat: int
    cards: list[Card]
    cards_left: int


class PlayerPassed(BaseModel):
    type: Literal["player_passed"] = "player_passed"
    seat: int


class PlayerFinished(BaseModel):
    type: Literal["player_finished"] = "player_finished"
    seat: int
    place: int


class TrickWon(BaseModel):
    type: Literal["trick_won"] = "trick_won"
    seat: int


class RankedPlayer(BaseModel):
    name: str
    title: Title


class RoundFinished(BaseModel):
    type: Literal["round_finished"] = "round_finished"
    ranking: list[RankedPlayer]


ClientMessage = StartGame | PlayCards | PassTurn | NextRound
ServerMessage = (
    RoundStarted
    | CardsExchanged
    | YourTurn
    | PlayRejected
    | CardsPlayed
    | PlayerPassed
    | PlayerFinished
    | TrickWon
    | RoundFinished
)

_client_adapter: TypeAdapter[ClientMessage] = TypeAdapter(
    Annotated[ClientMessage, Field(discriminator="type")]
)
_server_adapter: TypeAdapter[ServerMessage] = TypeAdapter(
    Annotated[ServerMessage, Field(discriminator="type")]
)


def parse_client_message(text: str | bytes) -> ClientMessage:
    return _client_adapter.validate_json(text)


def parse_server_message(text: str | bytes) -> ServerMessage:
    return _server_adapter.validate_json(text)
