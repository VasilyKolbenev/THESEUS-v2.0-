"""NOUS 9.0 · Cinema-Grade J.A.R.V.I.S. Vocal Synthesis & Tactical Briefing Organ.

Three-tier zero-pip-dependency Russian J.A.R.V.I.S. speech architecture:
  1. Tier 1A (OpenAI HD Neural if API key configured): OpenAI `tts-1` (`onyx` / `nova`).
  2. Tier 1B (24kHz Neural Baritone via pure-stdlib TLS WebSocket when online):
     Microsoft ReadAloud Neural `ru-RU-DmitryNeural` (deep, composed cinema-dubbing male baritone)
     and `ru-RU-SvetlanaNeural` (for Astra), with in-memory LRU audio cache.
  3. Tier 2 (Instant 16ms Offline Fallback): Persistent warm Windows 10/11 WinRT OneCore worker
     (`Microsoft Pavel` baritone / `Microsoft Irina`) + pure-Python harmonic fallback.
"""
from __future__ import annotations

import atexit
import base64
from collections import OrderedDict
import email.utils
import hashlib
import html
import io
import json
import math
import os
import re
import socket
import ssl
import struct
import subprocess
import threading
import time
import urllib.request
import uuid
import wave
from typing import Any

from nous.harness.core import CognitiveState


def clean_text_for_jarvis_speech(raw: str, max_chars: int = 760) -> str:
    """Normalize markdown, symbols, hashes, and notation for natural Russian J.A.R.V.I.S. speech."""
    txt = str(raw or "").strip()
    txt = re.sub(r"```[\s\S]*?```", " ", txt)
    txt = txt.replace("`", "")
    txt = re.sub(r"[*_#]+", "", txt)
    txt = re.sub(r"sha256:[0-9a-fA-F]{6,64}", "криптографической квитанции", txt)
    txt = re.sub(r"theseus://v6/[A-Za-z0-9_\-=]+", "капсула Тесея", txt)

    replacements = {
        "J.A.R.V.I.S.": "Джарвис",
        "JARVIS": "Джарвис",
        "NOUS": "Ноус",
        "Nous": "Ноус",
        "S_t^other": "модели других агентов",
        "S_t^self": "модели себя",
        "S_t": "модели себя",
        "W_t": "модели мира",
        "G_t": "вектора воли",
        "M_t": "памяти",
        "I_t": "ядра личности",
        "GNWT": "глобального рабочего пространства",
        "SHA-256": "ша двести пятьдесят шесть",
        "№64Б": "шестьдесят четыре Б",
        "64Б": "шестьдесят четыре Б",
        "N6-01": "эн шесть ноль один",
        "N6-02": "эн шесть ноль два",
        "N6-03": "эн шесть ноль три",
        "N6-04": "эн шесть ноль четыре",
        "N6-05": "эн шесть ноль пять",
        "F7-01": "эф семь ноль один",
        "F7-02": "эф семь ноль два",
        "F7-03": "эф семь ноль три",
        "F7-04": "эф семь ноль четыре",
        "F7-05": "эф семь ноль пять",
        "0.6B": "ноль шесть миллиарда",
        "512B": "пятьсот двенадцать байт",
        "Δt": "дельта тэ",
        "≤": "не более ",
        ">=": "не менее ",
        "<=": "не более ",
    }
    for k, v in replacements.items():
        txt = txt.replace(k, v)

    txt = re.sub(r"[^\w\s.,!?:;—\-()/%«»а-яА-ЯёЁ]", " ", txt)
    txt = re.sub(r"\s+", " ", txt).strip()
    if len(txt) > max_chars:
        cut = txt[:max_chars].rsplit(".", 1)[0]
        txt = (cut + ".") if len(cut) > 80 else (txt[:max_chars] + "…")
    return txt


def compose_jarvis_status_briefing(state: CognitiveState, watched_files_count: int = 1) -> str:
    """Compose a live J.A.R.V.I.S. tactical vocal briefing from real CognitiveState telemetry."""
    short_name = state.name.split("·")[0].strip()
    preds = state.self_model.predictions
    if preds:
        p_last = preds[-1]
        if isinstance(p_last, dict):
            last_q = float(p_last.get("q_self", p_last.get("q_error", 0.12)))
        else:
            last_q = float(getattr(p_last, "q_self", getattr(p_last, "q_error", 0.12)))
    else:
        last_q = 0.12

    rel_pct = int(round((1.0 - min(0.95, max(0.02, last_q))) * 100))
    solid = sum(
        1 for m in state.memories
        if m.status == "active" and not m.quarantine_reason and m.provenance != "own_inference"
    )
    zombies = sum(1 for m in state.memories if m.quarantine_reason or m.status == "revoked")
    open_intents = sum(1 for i in state.intentions if i.status == "open")

    is_astra = "астра" in short_name.lower() or state.bio_id.startswith("astra")
    if is_astra:
        return (
            f"На связи {short_name}. Пространственная лаборатория Ноус синхронизирована на такте {state.tick}. "
            f"Калиброванная надёжность контура — {rel_pct} процентов, подтверждённых опор памяти — {solid}. "
            "Все восемь когнитивных органов активны. Готова к исследованию."
        )

    mem_part = (
        f"В иммунной памяти {solid} подтверждённых опор, карантин слухов чист."
        if zombies == 0
        else f"Иммунный контур изолировал {zombies} сомнительных записей в карантин, твёрдых опор — {solid}."
    )
    return (
        f"Пространственная лаборатория Ноус синхронизирована. "
        f"Активный субъект — {short_name}, такт биографии {state.tick}. "
        f"Расчётная надёжность самопрогноза — {rel_pct} процентов. {mem_part} "
        f"Подкорковый радар контролирует {watched_files_count} объектов среды, открытых замыслов — {open_intents}. "
        "Контур готов к работе."
    )


# ---------------------------------------------------------------------------
# PURE-STDLIB TLS WEBSOCKET CLIENT FOR 24kHz NEURAL BARITONE (DmitryNeural)
# ---------------------------------------------------------------------------

_EDGE_TRUSTED_TOKEN = "6A5AA1D4EAFF4E9FB37E23D68491D6F4"
_EDGE_CHROMIUM_VER = "131.0.2903.112"
_EDGE_SEC_VER = f"1-{_EDGE_CHROMIUM_VER}"


def _compute_sec_ms_gec(unix_ts: float | None = None) -> str:
    ticks = (unix_ts if unix_ts is not None else time.time()) + 11644473600.0
    ticks -= ticks % 300.0
    win_ticks = int(round(ticks * 10_000_000))
    to_hash = f"{win_ticks}{_EDGE_TRUSTED_TOKEN}".encode("ascii")
    return hashlib.sha256(to_hash).hexdigest().upper()


def _ws_send_text(sock: ssl.SSLSocket, payload: str) -> None:
    raw = payload.encode("utf-8")
    mask = os.urandom(4)
    header = bytearray([0x81])  # FIN + text frame
    n = len(raw)
    if n < 126:
        header.append(0x80 | n)
    elif n < 65536:
        header.append(0x80 | 126)
        header.extend(struct.pack("!H", n))
    else:
        header.append(0x80 | 127)
        header.extend(struct.pack("!Q", n))
    header.extend(mask)
    masked = bytes(b ^ mask[i % 4] for i, b in enumerate(raw))
    sock.sendall(bytes(header) + masked)


def _ws_recv_exact(sock: ssl.SSLSocket, n: int) -> bytes:
    buf = bytearray()
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            raise ConnectionError("WebSocket closed unexpectedly")
        buf.extend(chunk)
    return bytes(buf)


def _ws_recv_frame(sock: ssl.SSLSocket) -> tuple[int, bytes]:
    b0, b1 = _ws_recv_exact(sock, 2)
    opcode = b0 & 0x0F
    masked = bool(b1 & 0x80)
    length = b1 & 0x7F
    if length == 126:
        length = struct.unpack("!H", _ws_recv_exact(sock, 2))[0]
    elif length == 127:
        length = struct.unpack("!Q", _ws_recv_exact(sock, 8))[0]
    mask_key = _ws_recv_exact(sock, 4) if masked else b""
    data = _ws_recv_exact(sock, length) if length > 0 else b""
    if masked:
        data = bytes(b ^ mask_key[i % 4] for i, b in enumerate(data))
    return opcode, data


def synthesize_edge_neural_mp3(
    spoken_text: str,
    voice_profile: str = "jarvis_male",
    timeout: float = 3.2,
    _server_ts: float | None = None,
) -> bytes | None:
    """Synthesize 24kHz MP3 using `ru-RU-DmitryNeural` (or `ru-RU-SvetlanaNeural`) via pure stdlib ssl+socket."""
    voice_name = "ru-RU-SvetlanaNeural" if voice_profile == "astra_female" else "ru-RU-DmitryNeural"
    pitch = "-1Hz" if voice_profile == "astra_female" else "-5Hz"
    rate = "+4%" if voice_profile == "astra_female" else "+5%"

    conn_id = uuid.uuid4().hex
    muid = uuid.uuid4().hex.upper()
    req_id = uuid.uuid4().hex
    gec = _compute_sec_ms_gec(_server_ts)
    host = "speech.platform.bing.com"
    path = (
        f"/consumer/speech/synthesize/readaloud/edge/v1"
        f"?TrustedClientToken={_EDGE_TRUSTED_TOKEN}"
        f"&Sec-MS-GEC={gec}&Sec-MS-GEC-Version={_EDGE_SEC_VER}"
        f"&ConnectionId={conn_id}"
    )
    ws_key = base64.b64encode(os.urandom(16)).decode("ascii")
    handshake = (
        f"GET {path} HTTP/1.1\r\n"
        f"Host: {host}\r\n"
        "Upgrade: websocket\r\n"
        "Connection: Upgrade\r\n"
        f"Sec-WebSocket-Key: {ws_key}\r\n"
        "Sec-WebSocket-Version: 13\r\n"
        f"Cookie: muid={muid};\r\n"
        "Origin: chrome-extension://jdiccldimpdaibmpdkjnbmckianbfold\r\n"
        f"User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{_EDGE_CHROMIUM_VER} Safari/537.36 Edg/{_EDGE_CHROMIUM_VER}\r\n"
        "\r\n"
    ).encode("ascii")

    ctx = ssl.create_default_context()
    raw_sock = socket.create_connection((host, 443), timeout=timeout)
    try:
        tls_sock = ctx.wrap_socket(raw_sock, server_hostname=host)
        tls_sock.settimeout(timeout)
        tls_sock.sendall(handshake)

        resp_hdr = bytearray()
        while b"\r\n\r\n" not in resp_hdr:
            chunk = tls_sock.recv(1024)
            if not chunk:
                return None
            resp_hdr.extend(chunk)
            if len(resp_hdr) > 16384:
                return None
        if b"101 Switching Protocols" not in resp_hdr:
            # Clock-skew self-healing: parse Microsoft server Date header and retry once!
            if _server_ts is None:
                m_date = re.search(rb"^Date:\s*(.+?)\r\n", bytes(resp_hdr), flags=re.IGNORECASE | re.MULTILINE)
                if m_date:
                    srv_dt = email.utils.parsedate_to_datetime(m_date.group(1).decode("ascii", errors="ignore"))
                    return synthesize_edge_neural_mp3(
                        spoken_text,
                        voice_profile=voice_profile,
                        timeout=timeout,
                        _server_ts=srv_dt.timestamp(),
                    )
            return None

        cfg_msg = (
            f"X-Timestamp:{time.strftime('%a %b %d %Y %H:%M:%S GMT+0000 (Coordinated Universal Time)', time.gmtime())}\r\n"
            "Content-Type:application/json; charset=utf-8\r\n"
            "Path:speech.config\r\n\r\n"
            '{"context":{"synthesis":{"audio":{"metadataoptions":{"sentenceBoundaryEnabled":"false","wordBoundaryEnabled":"false"},'
            '"outputFormat":"audio-24khz-48kbitrate-mono-mp3"}}}}'
        )
        _ws_send_text(tls_sock, cfg_msg)

        escaped = html.escape(spoken_text)
        ssml = (
            f"<speak version='1.0' xmlns='http://www.w3.org/2001/10/synthesis' xml:lang='ru-RU'>"
            f"<voice name='{voice_name}'><prosody pitch='{pitch}' rate='{rate}' volume='+0%'>"
            f"{escaped}</prosody></voice></speak>"
        )
        ssml_msg = (
            f"X-RequestId:{req_id}\r\n"
            "Content-Type:application/ssml+xml\r\n"
            f"X-Timestamp:{time.strftime('%a %b %d %Y %H:%M:%S GMT+0000 (Coordinated Universal Time)', time.gmtime())}Z\r\n"
            "Path:ssml\r\n\r\n"
            f"{ssml}"
        )
        _ws_send_text(tls_sock, ssml_msg)

        mp3_chunks = bytearray()
        while True:
            opcode, frame = _ws_recv_frame(tls_sock)
            if opcode == 0x8:  # close
                break
            if opcode == 0x1:  # text
                txt = frame.decode("utf-8", errors="ignore")
                if "Path:turn.end" in txt:
                    break
            elif opcode == 0x2 and len(frame) > 2:  # binary audio
                hdr_len = struct.unpack("!H", frame[:2])[0]
                hdr_txt = frame[2 : 2 + hdr_len].decode("utf-8", errors="ignore")
                if "Path:audio" in hdr_txt:
                    mp3_chunks.extend(frame[2 + hdr_len :])

        return bytes(mp3_chunks) if len(mp3_chunks) > 256 else None
    finally:
        try:
            raw_sock.close()
        except Exception:
            pass


# ---------------------------------------------------------------------------
# OFFLINE WINRT ONECORE WORKER (`Microsoft Pavel` Baritone, 16ms warm)
# ---------------------------------------------------------------------------

_WINRT_WORKER_SCRIPT = r"""
Add-Type -AssemblyName System.Runtime.WindowsRuntime
[Console]::InputEncoding = [System.Text.Encoding]::UTF8
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
[Windows.Media.SpeechSynthesis.SpeechSynthesizer,Windows.Media,ContentType=WindowsRuntime] | Out-Null
[Windows.Storage.Streams.DataReader,Windows.Storage,ContentType=WindowsRuntime] | Out-Null

$synth = New-Object Windows.Media.SpeechSynthesis.SpeechSynthesizer
$allVoices = [Windows.Media.SpeechSynthesis.SpeechSynthesizer]::AllVoices
$pavel = $allVoices | Where-Object { $_.DisplayName -like '*Pavel*' } | Select-Object -First 1
$irina = $allVoices | Where-Object { $_.DisplayName -like '*Irina*' } | Select-Object -First 1

$asTaskStream = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
    $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.IsGenericMethod
})[0].MakeGenericMethod([Windows.Media.SpeechSynthesis.SpeechSynthesisStream])

$asTaskUint = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
    $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.IsGenericMethod
})[0].MakeGenericMethod([uint32])

while ($null -ne ($line = [Console]::In.ReadLine())) {
    if ($line -eq 'EXIT') { break }
    try {
        $req = $line | ConvertFrom-Json
        if ($req.voice -eq 'female' -and $null -ne $irina) {
            $synth.Voice = $irina
        } elseif ($null -ne $pavel) {
            $synth.Voice = $pavel
        }
        $stream = $asTaskStream.Invoke($null, @($synth.SynthesizeSsmlToStreamAsync($req.ssml))).Result
        $size = [uint32]$stream.Size
        $reader = New-Object Windows.Storage.Streams.DataReader($stream.GetInputStreamAt(0))
        [void]$asTaskUint.Invoke($null, @($reader.LoadAsync($size))).Result
        $bytes = New-Object byte[] $size
        $reader.ReadBytes($bytes)
        $reader.Dispose()
        $stream.Dispose()
        $b64 = [Convert]::ToBase64String($bytes)
        Write-Output ("OK:" + $synth.Voice.DisplayName + ":" + $b64)
    } catch {
        Write-Output ("ERR:" + $_.Exception.Message)
    }
}
"""


class JarvisVoiceEngine:
    """Thread-safe J.A.R.V.I.S. speech engine with LRU cache, Neural HD baritone, and 16ms offline fallback."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._proc: subprocess.Popen[str] | None = None
        self._cache: OrderedDict[tuple[str, str], dict[str, Any]] = OrderedDict()
        self._edge_neural_available: bool | None = None  # Probed once per session

    def _ensure_worker(self) -> subprocess.Popen[str] | None:
        if self._proc is not None and self._proc.poll() is None:
            return self._proc
        try:
            cflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
            self._proc = subprocess.Popen(
                ["powershell", "-NoProfile", "-NonInteractive", "-Command", _WINRT_WORKER_SCRIPT],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                text=True,
                encoding="utf-8",
                bufsize=1,
                creationflags=cflags,
            )
            return self._proc
        except Exception:
            self._proc = None
            return None

    @staticmethod
    def _fallback_chime_wav() -> bytes:
        buf = io.BytesIO()
        sr = 22050
        n = int(sr * 0.35)
        with wave.open(buf, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            frames = bytearray()
            for i in range(n):
                t = i / sr
                env = math.exp(-t * 8.0)
                val = int(12000 * env * (0.6 * math.sin(2 * math.pi * 523.25 * t) + 0.4 * math.sin(2 * math.pi * 783.99 * t)))
                frames.extend(struct.pack("<h", val))
            wf.writeframes(bytes(frames))
        return buf.getvalue()

    def synthesize(
        self,
        text: str,
        *,
        voice_profile: str = "jarvis_male",
        openai_api_key: str = "",
        openai_base_url: str = "",
        allow_network_neural: bool = True,
    ) -> dict[str, Any]:
        spoken = clean_text_for_jarvis_speech(text)
        if not spoken:
            spoken = "Контур синхронизирован, сэр."

        cache_key = (voice_profile, spoken)
        with self._lock:
            if cache_key in self._cache:
                self._cache.move_to_end(cache_key)
                return dict(self._cache[cache_key])

        result: dict[str, Any] | None = None

        # Tier 1A: OpenAI HD Neural TTS if user configured an OpenAI API key
        if (
            openai_api_key
            and not openai_api_key.startswith("sk-test-")
            and ("api.openai.com" in (openai_base_url or "api.openai.com"))
        ):
            try:
                url = (openai_base_url.rstrip("/") or "https://api.openai.com/v1") + "/audio/speech"
                body = json.dumps(
                    {
                        "model": "tts-1",
                        "voice": "nova" if voice_profile == "astra_female" else "onyx",
                        "input": spoken,
                        "response_format": "mp3",
                        "speed": 1.02,
                    }
                ).encode("utf-8")
                req = urllib.request.Request(
                    url,
                    data=body,
                    headers={"Authorization": f"Bearer {openai_api_key}", "Content-Type": "application/json"},
                    method="POST",
                )
                with urllib.request.urlopen(req, timeout=8.0) as resp:
                    audio_bytes = resp.read()
                    if len(audio_bytes) > 256:
                        result = {
                            "audio_bytes": audio_bytes,
                            "mime": "audio/mpeg",
                            "engine": "openai-neural:onyx",
                            "spoken_text": spoken,
                        }
            except Exception:
                pass

        # Tier 1B: 24kHz Cinema-Grade Neural Baritone (`ru-RU-DmitryNeural` / `SvetlanaNeural`)
        if result is None and allow_network_neural and self._edge_neural_available is not False:
            try:
                mp3 = synthesize_edge_neural_mp3(spoken, voice_profile=voice_profile, timeout=2.8)
                if mp3:
                    self._edge_neural_available = True
                    v_lbl = "ru-RU-SvetlanaNeural" if voice_profile == "astra_female" else "ru-RU-DmitryNeural"
                    result = {
                        "audio_bytes": mp3,
                        "mime": "audio/mpeg",
                        "engine": f"neural-24khz:{v_lbl}",
                        "spoken_text": spoken,
                    }
                else:
                    self._edge_neural_available = False
            except Exception:
                self._edge_neural_available = False

        # Tier 2: Warm Offline WinRT OneCore (`Microsoft Pavel` Baritone, 16ms)
        if result is None:
            escaped = html.escape(spoken)
            escaped = escaped.replace(" — ", ' <break time="135ms"/> ').replace(". ", '. <break time="185ms"/> ')
            if voice_profile == "astra_female":
                ssml = (
                    '<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="ru-RU">'
                    f'<prosody rate="+5%" pitch="-2%">{escaped}</prosody></speak>'
                )
                v_tag = "female"
            else:
                ssml = (
                    '<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="ru-RU">'
                    f'<prosody rate="+8%" pitch="-9%" volume="+6%">{escaped}</prosody></speak>'
                )
                v_tag = "male"

            with self._lock:
                proc = self._ensure_worker()
                if proc and proc.stdin and proc.stdout:
                    try:
                        payload_line = json.dumps({"voice": v_tag, "ssml": ssml}, ensure_ascii=False)
                        proc.stdin.write(payload_line + "\n")
                        proc.stdin.flush()
                        resp_line = proc.stdout.readline().strip()
                        if resp_line.startswith("OK:"):
                            _, v_name, b64 = resp_line.split(":", 2)
                            wav_bytes = base64.b64decode(b64)
                            if len(wav_bytes) > 44:
                                result = {
                                    "audio_bytes": wav_bytes,
                                    "mime": "audio/wav",
                                    "engine": f"winrt-onecore:{v_name}",
                                    "spoken_text": spoken,
                                }
                    except Exception:
                        self._proc = None

        if result is None:
            result = {
                "audio_bytes": self._fallback_chime_wav(),
                "mime": "audio/wav",
                "engine": "fallback-harmonic",
                "spoken_text": spoken,
            }

        with self._lock:
            self._cache[cache_key] = dict(result)
            if len(self._cache) > 28:
                self._cache.popitem(last=False)
        return result

    def close(self) -> None:
        with self._lock:
            if self._proc and self._proc.poll() is None:
                try:
                    if self._proc.stdin:
                        self._proc.stdin.write("EXIT\n")
                        self._proc.stdin.flush()
                    self._proc.terminate()
                except Exception:
                    pass
            self._proc = None


GLOBAL_JARVIS_VOICE = JarvisVoiceEngine()
atexit.register(GLOBAL_JARVIS_VOICE.close)
