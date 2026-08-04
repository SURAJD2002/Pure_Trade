import asyncio

from fastapi import APIRouter, Query, WebSocket, WebSocketDisconnect

from app.config import settings
from app.db.clickhouse import clickhouse_client

router = APIRouter(tags=["websocket"])


@router.websocket("/ws/stream")
async def stream_quotes(
    websocket: WebSocket,
    symbols: str = Query(..., description="Comma-separated symbols"),
) -> None:
    await websocket.accept()
    symbol_list = [s.strip().upper() for s in symbols.split(",") if s.strip()]
    if not symbol_list:
        await websocket.send_json({"type": "ERROR", "payload": {"message": "No symbols provided"}})
        await websocket.close(code=1008)
        return

    last_payload: dict[str, dict] = {}

    try:
        while True:
            quotes = clickhouse_client.get_latest_quotes(symbol_list)
            for quote in quotes:
                payload = quote.model_dump(mode="json")
                previous = last_payload.get(quote.symbol)
                if previous != payload:
                    last_payload[quote.symbol] = payload
                    await websocket.send_json({"type": "QUOTE_UPDATE", "payload": payload})
            await asyncio.sleep(settings.ws_poll_interval_seconds)
    except WebSocketDisconnect:
        return
