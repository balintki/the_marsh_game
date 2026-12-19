"""WebSocket server: every connection is a separate game."""

import argparse
import asyncio
from contextlib import suppress
from queue import Queue
from random import Random

import uvicorn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from pydantic import ValidationError

from the_marsh_game.protocol import ClientMessage, ServerMessage, parse_client_message
from the_marsh_game.server.session import run_session

DEFAULT_PORT = 8000


class Disconnected(Exception):
    """The client has left, so its game should stop."""


def create_app(seed: int | None = None) -> FastAPI:
    app = FastAPI(title="The Marsh Game")

    @app.websocket("/game")
    async def game(websocket: WebSocket) -> None:
        await websocket.accept()
        await _serve_game(websocket, Random(seed))

    return app


async def _serve_game(websocket: WebSocket, rng: Random) -> None:
    """Run the blocking game engine in a thread, and bridge it to the async socket."""
    loop = asyncio.get_running_loop()
    inbox: Queue[ClientMessage | None] = Queue()

    async def fill_inbox() -> None:
        try:
            while True:
                inbox.put(parse_client_message(await websocket.receive_text()))
        except (WebSocketDisconnect, ValidationError):
            pass
        finally:
            # Also on cancellation, or the game thread would wait forever.
            inbox.put(None)

    def send(message: ServerMessage) -> None:
        sending = websocket.send_text(message.model_dump_json())
        try:
            asyncio.run_coroutine_threadsafe(sending, loop).result()
        except (WebSocketDisconnect, RuntimeError) as error:
            raise Disconnected from error

    def receive() -> ClientMessage:
        message = inbox.get()
        if message is None:
            raise Disconnected
        return message

    receiver = asyncio.create_task(fill_inbox())
    try:
        with suppress(Disconnected):
            await asyncio.to_thread(run_session, send, receive, rng)
    finally:
        receiver.cancel()
    with suppress(WebSocketDisconnect, RuntimeError):  # the client may be gone already
        await websocket.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="The Marsh game server")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    parser.add_argument("--seed", type=int, help="repeatable games")
    arguments = parser.parse_args()
    uvicorn.run(create_app(arguments.seed), host="127.0.0.1", port=arguments.port)
