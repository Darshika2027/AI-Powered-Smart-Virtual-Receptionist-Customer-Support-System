import asyncio
import logging
import os
import struct
import wave
from collections import deque
from io import BytesIO
from uuid import UUID

from app.services.whisper_service import transcribe_audio
from app.services.ollama_service import generate_response
from app.services.tts_service import generate_speech
from app.services.language_selection_service import (
    get_menu_messages,
    get_language_for_digit,
    get_confirmation_message,
    get_default_message,
    get_error_message,
    SELECTION_ATTEMPTS,
    SELECTION_TIMEOUT_SECONDS,
)
from app.services.conversation_service import (
    create_session, get_history, add_message, delete_session
)

logger = logging.getLogger("methmi.audiosocket")

HOST = os.getenv("METHMI_AUDIOSOCKET_HOST", "0.0.0.0")
PORT = int(os.getenv("METHMI_AUDIOSOCKET_PORT", "9019"))

_server = None
_connections = 0
_last_error = None

# AudioSocket 8 kHz signed linear PCM
FRAME_BYTES = 320
VOICE_THRESHOLD = 200
SILENCE_FRAMES = 30
MIN_UTTERANCE_BYTES = 6400
MAX_UTTERANCE_BYTES = 192000


def _frame(frame_type: int, payload: bytes = b"") -> bytes:
    if len(payload) > 65535:
        raise ValueError("AudioSocket frame too large")
    return struct.pack("!BH", frame_type, len(payload)) + payload


def _rms(pcm: bytes) -> float:
    if len(pcm) < 2:
        return 0.0

    usable = pcm[:len(pcm) - (len(pcm) % 2)]
    count = len(usable) // 2
    samples = struct.unpack("<" + "h" * count, usable)

    return (sum(sample * sample for sample in samples) / count) ** 0.5


def _wav_to_8khz(wav_bytes: bytes) -> bytes:
    with wave.open(BytesIO(wav_bytes), "rb") as wav:
        channels = wav.getnchannels()
        width = wav.getsampwidth()
        rate = wav.getframerate()
        frames = wav.readframes(wav.getnframes())

    if width != 2 or not frames:
        raise ValueError("Expected non-empty 16-bit PCM WAV audio")

    sample_count = len(frames) // 2
    samples = struct.unpack("<" + "h" * sample_count, frames[:sample_count * 2])

    if channels > 1:
        samples = tuple(
            int(sum(samples[i:i + channels]) / channels)
            for i in range(0, len(samples) - channels + 1, channels)
        )

    if not samples:
        return b""

    if rate == 8000:
        output = samples
    else:
        output_count = max(1, int(len(samples) * 8000 / rate))
        converted = []

        for i in range(output_count):
            position = i * rate / 8000
            left = min(int(position), len(samples) - 1)
            right = min(left + 1, len(samples) - 1)
            fraction = position - left
            value = samples[left] * (1 - fraction) + samples[right] * fraction
            converted.append(max(-32768, min(32767, int(value))))

        output = tuple(converted)

    return struct.pack("<" + "h" * len(output), *output)


async def _send_audio(writer, wav_bytes: bytes):
    pcm = await asyncio.to_thread(_wav_to_8khz, wav_bytes)

    if not pcm:
        raise ValueError("TTS generated empty audio")

    logger.info("Sending AI speech: %d PCM bytes", len(pcm))

    frame_interval = 0.020
    loop = asyncio.get_running_loop()
    next_frame_time = loop.time()

    for offset in range(0, len(pcm), FRAME_BYTES):
        chunk = pcm[offset:offset + FRAME_BYTES]
        chunk = chunk.ljust(FRAME_BYTES, b"\x00")

        writer.write(_frame(0x10, chunk))
        await writer.drain()

        next_frame_time += frame_interval
        delay = next_frame_time - loop.time()

        if delay > 0:
            await asyncio.sleep(delay)

    for _ in range(3):
        writer.write(_frame(0x10, bytes(FRAME_BYTES)))
        await writer.drain()

        next_frame_time += frame_interval
        delay = next_frame_time - loop.time()

        if delay > 0:
            await asyncio.sleep(delay)

async def _speak(writer, text: str, language: str):
    speech = await asyncio.to_thread(generate_speech, text, language)
    await _send_audio(writer, speech)


async def _process_utterance(pcm: bytes, writer, session_id: str, language: str):
    global _last_error

    if len(pcm) < MIN_UTTERANCE_BYTES:
        logger.info("Ignoring short audio utterance: %d bytes", len(pcm))
        return

    try:
        logger.info("Processing caller audio: %d bytes", len(pcm))

        buffer = BytesIO()
        with wave.open(buffer, "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(8000)
            wav.writeframes(pcm)

        transcript, detected_language = await asyncio.to_thread(
            transcribe_audio,
            buffer.getvalue(),
            "caller.wav",
            language
        )

        if not transcript.strip():
            logger.warning("Whisper returned an empty transcript")
            return

        logger.info(
            "Caller transcript [%s] (Whisper detected: %s): %s",
            language,
            detected_language,
            transcript,
        )

        add_message(session_id, "user", transcript)
        history = get_history(session_id)

        answer = await generate_response(history, language=language)

        if not answer.strip():
            raise RuntimeError("Ollama returned an empty answer")

        add_message(session_id, "assistant", answer)
        logger.info("AI response: %s", answer)

        await _speak(writer, answer, language)

        _last_error = None
        logger.info("AI speech successfully sent")

    except Exception as exc:
        _last_error = str(exc)
        logger.exception("AudioSocket AI processing failed")

        # Try to tell caller that the assistant has a temporary problem.
        try:
            await _speak(
                writer,
                get_error_message(language),
                language
            )
        except Exception:
            logger.exception("Unable to send error announcement")


async def _read_frame(reader):
    header = await reader.readexactly(3)
    frame_type, length = struct.unpack("!BH", header)
    payload = await reader.readexactly(length) if length else b""
    return frame_type, payload


async def _select_language(reader, writer):
    """Play the multilingual IVR menu and collect one DTMF selection."""

    for attempt in range(1, SELECTION_ATTEMPTS + 1):
        logger.info(
            "Playing multilingual language menu (attempt %d/%d)",
            attempt,
            SELECTION_ATTEMPTS,
        )

        for menu_language, message in get_menu_messages():
            await _speak(writer, message, menu_language)

        logger.info(
            "Waiting for language selection: 1=Sinhala, 2=Tamil, 3=English"
        )

        while True:
            try:
                frame_type, payload = await asyncio.wait_for(
                    _read_frame(reader),
                    timeout=SELECTION_TIMEOUT_SECONDS,
                )
            except asyncio.TimeoutError:
                logger.warning(
                    "Language selection timed out (attempt %d/%d)",
                    attempt,
                    SELECTION_ATTEMPTS,
                )
                break

            if frame_type == 0x00:
                logger.info("Caller disconnected during language selection")
                return None

            if frame_type != 0x03:
                # Ignore incoming audio while waiting for keypad selection.
                continue

            if len(payload) != 1:
                logger.warning("Invalid DTMF payload length: %d", len(payload))
                continue

            digit = payload.decode("ascii", errors="ignore")
            language = get_language_for_digit(digit)

            logger.info("DTMF digit received: %r", digit)

            if language is None:
                logger.warning("Unsupported language selection: %r", digit)
                break

            await _speak(
                writer,
                get_confirmation_message(language),
                language,
            )

            logger.info("Caller selected language: %s", language)
            return language

    await _speak(writer, get_default_message(), "en")
    logger.warning("No valid language selected; using English")
    return "en"


async def _handle_client(reader, writer):
    global _connections, _last_error

    _connections += 1
    session_id = None
    speech_buffer = bytearray()
    silence_frames = 0
    speech_started = False
    pre_roll = deque(maxlen=8)

    logger.info("AudioSocket client connected")

    try:
        frame_type, payload = await asyncio.wait_for(
            _read_frame(reader), timeout=10
        )

        if frame_type != 0x01 or len(payload) != 16:
            raise ValueError("Invalid AudioSocket UUID handshake")

        call_uuid = UUID(bytes=payload)
        session_id = create_session()

        logger.info(
            "AudioSocket session started: call=%s session=%s",
            call_uuid, session_id
        )

        language = await _select_language(reader, writer)

        if language is None:
            return

        logger.info("IVR language selection completed: %s", language)

        while True:
            frame_type, payload = await _read_frame(reader)

            if frame_type == 0x00:
                logger.info("AudioSocket hangup received")
                break

            if frame_type == 0x03:
                digit = (
                    payload.decode("ascii", errors="replace")
                    if len(payload) == 1
                    else "<invalid>"
                )
                logger.info("DTMF received during conversation: %s", digit)
                continue

            if frame_type != 0x10 or not payload:
                continue

            if len(payload) % 2:
                payload = payload[:-1]

            level = _rms(payload)

            if level >= VOICE_THRESHOLD:
                if not speech_started:
                    logger.info("Caller speech detected: RMS=%.1f", level)
                    speech_buffer.extend(b"".join(pre_roll))
                    pre_roll.clear()

                speech_started = True
                silence_frames = 0
                speech_buffer.extend(payload)

            elif speech_started:
                speech_buffer.extend(payload)
                silence_frames += 1
            else:
                pre_roll.append(payload)

            if speech_started and silence_frames >= SILENCE_FRAMES:
                audio = bytes(speech_buffer)
                speech_buffer.clear()
                silence_frames = 0
                speech_started = False

                await _process_utterance(audio, writer, session_id, language)

            if len(speech_buffer) >= MAX_UTTERANCE_BYTES:
                audio = bytes(speech_buffer)
                speech_buffer.clear()
                silence_frames = 0
                speech_started = False

                await _process_utterance(audio, writer, session_id, language)

    except asyncio.IncompleteReadError:
        logger.info("AudioSocket connection closed")

    except asyncio.TimeoutError:
        _last_error = "AudioSocket handshake timed out"
        logger.warning(_last_error)

    except Exception as exc:
        _last_error = str(exc)
        logger.exception("AudioSocket client error")

    finally:
        if session_id:
            try:
                delete_session(session_id)
            except Exception:
                logger.exception("Conversation cleanup failed")

        writer.close()

        try:
            await writer.wait_closed()
        except Exception:
            pass

        _connections = max(0, _connections - 1)
        logger.info("AudioSocket client disconnected")


async def start_server():
    global _server

    if _server is not None:
        return

    _server = await asyncio.start_server(_handle_client, HOST, PORT)
    logger.info("AudioSocket server listening on %s:%s", HOST, PORT)


async def stop_server():
    global _server

    if _server is not None:
        _server.close()
        await _server.wait_closed()
        _server = None


def get_audio_status():
    return {
        "running": _server is not None,
        "host": HOST,
        "port": PORT,
        "active_connections": _connections,
        "last_error": _last_error,
    }


