import asyncio
import contextlib
import json
import logging
import os
from urllib.parse import urlencode

import httpx
import websockets

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s"
)
logger = logging.getLogger("methmi.ari")

ARI_URL = os.getenv(
    "METHMI_ARI_URL",
    "http://127.0.0.1:8088/ari"
).rstrip("/")

ARI_USER = os.getenv("METHMI_ARI_USERNAME", "methmi")
ARI_PASSWORD = os.getenv("METHMI_ARI_PASSWORD", "")

APP_NAME = "methmi-call"

_task = None
_connected = False
_last_event = None
_last_error = None


def get_status():
    return {
        "configured": bool(ARI_PASSWORD),
        "connected": _connected,
        "running": _task is not None and not _task.done(),
        "last_event": _last_event,
        "last_error": _last_error,
        "application": APP_NAME
    }


async def _handle_event(event):
    global _last_event, _last_error

    event_type = event.get("type")
    _last_event = event_type

    logger.info("ARI event received: %s", event_type)

    if event_type == "StasisStart":
        channel_id = event.get("channel", {}).get("id")

        if not channel_id:
            logger.error("StasisStart received without channel ID")
            return

        async with httpx.AsyncClient(
            auth=(ARI_USER, ARI_PASSWORD),
            timeout=10
        ) as client:

            answer = await client.post(
                f"{ARI_URL}/channels/{channel_id}/answer"
            )

            if answer.status_code not in (200, 204):
                logger.error(
                    "Channel answer failed: HTTP %s %s",
                    answer.status_code,
                    answer.text[:300]
                )
                return

            logger.info("Channel answered: %s", channel_id)

            playback = await client.post(
                f"{ARI_URL}/channels/{channel_id}/play",
                params={"media": "sound:demo-congrats"}
            )

            if playback.status_code not in (200, 201, 202, 204):
                logger.error(
                    "Playback request failed: HTTP %s %s",
                    playback.status_code,
                    playback.text[:300]
                )
            else:
                logger.info("Demo playback started: %s", channel_id)

    elif event_type == "PlaybackFinished":
        channel_id = event.get("channel", {}).get("id")

        if channel_id:
            async with httpx.AsyncClient(
                auth=(ARI_USER, ARI_PASSWORD),
                timeout=10
            ) as client:
                result = await client.delete(
                    f"{ARI_URL}/channels/{channel_id}"
                )

                if result.status_code not in (200, 204, 404):
                    logger.warning(
                        "Channel cleanup returned HTTP %s",
                        result.status_code
                    )
                else:
                    logger.info("Playback finished; channel cleanup requested")


async def _listener():
    global _connected, _last_error

    if not ARI_PASSWORD:
        _last_error = "ARI password is not configured"
        logger.error(_last_error)
        return

    ws_base = ARI_URL.replace("https://", "wss://").replace(
        "http://", "ws://"
    )

    query = urlencode({
        "app": APP_NAME,
        "api_key": f"{ARI_USER}:{ARI_PASSWORD}"
    })

    ws_url = f"{ws_base}/events?{query}"

    while True:
        try:
            logger.info("Connecting to Asterisk ARI WebSocket")

            async with websockets.connect(
                ws_url,
                subprotocols=["ari"],
                proxy=None,
                ping_interval=20,
                ping_timeout=20,
                open_timeout=10,
                close_timeout=10
            ) as ws:

                _connected = True
                _last_error = None

                logger.info(
                    "ARI WebSocket connected; subprotocol=%s",
                    ws.subprotocol
                )

                async for raw in ws:
                    try:
                        event = json.loads(raw)
                        await _handle_event(event)
                    except asyncio.CancelledError:
                        raise
                    except Exception as exc:
                        _last_error = f"{type(exc).__name__}: {exc}"
                        logger.exception("ARI event handling failed")

        except asyncio.CancelledError:
            logger.info("ARI WebSocket listener stopping")
            raise

        except Exception as exc:
            _connected = False
            _last_error = f"{type(exc).__name__}: {exc}"
            logger.exception("ARI WebSocket connection failed")

        finally:
            _connected = False

        logger.warning("ARI listener reconnecting in 5 seconds")
        await asyncio.sleep(5)


async def start_listener():
    global _task

    if _task is None or _task.done():
        _task = asyncio.create_task(_listener())
        logger.info("ARI listener task started")


async def stop_listener():
    global _task, _connected

    if _task:
        _task.cancel()

        with contextlib.suppress(asyncio.CancelledError):
            await _task

        _task = None

    _connected = False
    logger.info("ARI listener stopped")
