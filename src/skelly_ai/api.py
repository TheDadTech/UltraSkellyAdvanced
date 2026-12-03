import asyncio
import base64
import ipaddress
import json
import os
import re
import random
import time
import tempfile
import shutil
import zipfile
from datetime import datetime, UTC
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, Header, HTTPException, Request, status
from fastapi.responses import FileResponse, RedirectResponse, Response, JSONResponse
import httpx
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, SecretStr

from .backups import BackupManager, BackupError
from . import __version__, __release_channel__, __stable_transition_target__
from .brain import BrainResponseError, BrainUnavailable, LocalBrain
from .audio_output import (
    AudioOutputUnavailable,
    ExternalBluetoothAudio,
    SimulatedExternalBluetoothAudio,
)
from .cloud_providers import (
    CloudSpeechUnavailable,
    ElevenLabsVoice,
    GroqBrain,
    GroqVoice,
)
from .ble_hardware import BleSkelly, discover_skelly_devices
from .classic_audio import (
    BluetoothClassicAudio,
    ClassicAudio,
    ClassicAudioUnavailable,
    SimulatedClassicAudio,
)
from .config import Settings
from .fpp_sync import MediaTimeline, MultiSyncListener, FppPlayback, FppSettings, FppSettingsStore
from .credentials import (
    CredentialStore,
    CredentialStoreError,
    CredentialValidationError,
    ElevenLabsCredentials,
    validate_groq_key,
    validate_elevenlabs_key,
    fetch_elevenlabs_account,
    fetch_groq_quota,
)
from .diagnostics import collect_diagnostics
from .hardware import (
    EyeIcon,
    HardwareUnavailable,
    Movement,
    SkellyHardware,
    SimulatedSkelly,
)
from .perception import PerceptionEngine
from .pi_media import PiMediaError, PiMediaLibrary
from .tts_previews import TTSPreviewError, TTSPreviewManager
from .operation_settings import (
    OperationSettings,
    OperationSettingsStore,
    dbfs_to_listening_sensitivity,
    listening_sensitivity_to_dbfs,
)
from .onboarding import OnboardingStore
from .provider_settings import ProviderSettings, ProviderSettingsStore
from .sacn import DacUnavailable, SacnDacController
from .sensors import SensorLab, SensorUnavailable
from .speech import LocalSpeech, SpeechUnavailable
from .state import InvalidTransition, Mode, StateController
from .updates import UpdateError, UpdateManager


class ShowRequest(BaseModel):
    name: str | None = Field(default=None, max_length=200)


class EyeRequest(BaseModel):
    icon: EyeIcon


class MovementRequest(BaseModel):
    movement: Movement


class LiveModeRequest(BaseModel):
    enabled: bool


class EyeIndexRequest(BaseModel):
    index: int = Field(ge=1, le=18)


class MovementArmRequest(BaseModel):
    enabled: bool


class ExternalBluetoothSelectRequest(BaseModel):
    address: str = Field(min_length=17, max_length=17)


class MovementProbeRequest(BaseModel):
    action: int = Field(ge=8, le=248, multiple_of=8)
    duration_ms: int = Field(default=350, ge=100, le=2000)
    acknowledged: bool


class DacArmRequest(BaseModel):
    enabled: bool


class DacPositionRequest(BaseModel):
    jaw: int | None = Field(default=None, ge=0, le=255)
    tilt: int | None = Field(default=None, ge=1, le=255)
    yaw: int | None = Field(default=None, ge=1, le=255)
    pitch: int | None = Field(default=None, ge=1, le=255)


class HardwareConnectRequest(BaseModel):
    address: str | None = Field(default=None, max_length=100)


class ElevenLabsSetupRequest(BaseModel):
    api_key: SecretStr


class GroqSetupRequest(BaseModel):
    api_key: SecretStr


class WifiConnectRequest(BaseModel):
    ssid: str = Field(min_length=1, max_length=64)
    password: SecretStr = Field(min_length=8, max_length=128)


class DisclaimerRequest(BaseModel):
    accepted: bool


class SshEnableRequest(BaseModel):
    password: SecretStr = Field(min_length=10, max_length=128)
    persistent: bool = False


class VoicePreviewRequest(BaseModel):
    text: str = Field(
        default="Welcome, brave visitor. Skelly is awake!",
        min_length=1,
        max_length=180,
    )


class MicrophoneTranscriptionRequest(BaseModel):
    duration_seconds: int = Field(default=5, ge=2, le=10)


class OperatorSpeakRequest(BaseModel):
    text: str = Field(min_length=1, max_length=600)


class OperatorGestureRequest(BaseModel):
    gesture: Literal[
        "look_up",
        "look_down",
        "look_left",
        "look_right",
        "center",
        "tilt_left",
        "tilt_right",
        "listen",
        "confused",
        "yes",
        "no",
        "laugh",
    ]


class OperationStartRequest(BaseModel):
    mode: Literal["classic", "ai", "manual"]


class UpdateChannelRequest(BaseModel):
    channel: Literal["stable", "beta"]
    acknowledged: bool = False


class MediaPlayRequest(BaseModel):
    serial: int = Field(ge=0, le=65535)
    enabled: bool = True


class MediaVolumeRequest(BaseModel):
    volume: int = Field(ge=0, le=100)


class LightSettings(BaseModel):
    brightness: int = Field(default=200, ge=0, le=255)
    r: int = Field(default=255, ge=0, le=255)
    g: int = Field(default=255, ge=0, le=255)
    b: int = Field(default=255, ge=0, le=255)
    effect_mode: int = Field(default=1, ge=1, le=3)
    cycle: bool = False


class LightingRequest(LightSettings):
    channel: int = Field(ge=0, le=1)


class MediaEditRequest(BaseModel):
    serial: int = Field(ge=0, le=65535)
    action: int = Field(default=0)
    eye: int = Field(default=1, ge=1, le=18)
    head_light: LightSettings = Field(default_factory=LightSettings)
    torso_light: LightSettings = Field(default_factory=LightSettings)
    nag_response: bool = False


class MediaEnabledRequest(BaseModel):
    serial: int = Field(ge=0, le=65535)
    enabled: bool


class MediaDeleteRequest(BaseModel):
    serial: int = Field(ge=1, le=65535)


class PiMediaTTSSaveRequest(BaseModel):
    preview_id: str = Field(min_length=32, max_length=32)
    filename: str = Field(min_length=1, max_length=160)
    display_name: str = Field(min_length=1, max_length=120)


class PiMediaTTSGenerateRequest(BaseModel):
    text: str = Field(min_length=1, max_length=600)


class PiMediaPlayRequest(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    enabled: bool = True


class PiMediaEditRequest(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    display_name: str | None = Field(default=None, min_length=1, max_length=120)
    enabled: bool = True
    action: int = Field(default=255, ge=0, le=255)
    eye: int = Field(default=1, ge=1, le=18)
    head_light: LightSettings = Field(default_factory=LightSettings)
    torso_light: LightSettings = Field(default_factory=LightSettings)
    jaw_sync: bool = True
    jaw_timing_offset_ms: int = Field(default=0, ge=-5000, le=5000)
    movement_activity: Literal["low", "normal", "high"] = "normal"
    nag_response: bool = False


class PiMediaDeleteRequest(BaseModel):
    name: str = Field(min_length=1, max_length=160)


class PiMediaQuotaRequest(BaseModel):
    quota_gb: int = Field(ge=1, le=1000)


def _listening_head_pose(
    camera: dict[str, object],
    *,
    yaw_center: int,
    tilt_center: int,
    yaw_range: int,
    dead_zone_percent: float,
    tilt_offset: int,
    yaw_inverted: bool,
) -> dict[str, int]:
    """Map a camera target into a conservative listening pose."""

    raw_x = camera.get("target_x_percent")
    x_percent = float(raw_x) if raw_x is not None else 50.0
    distance = x_percent - 50.0
    if abs(distance) <= dead_zone_percent:
        yaw_offset = 0
    else:
        usable = max(1.0, 50.0 - dead_zone_percent)
        magnitude = min(1.0, (abs(distance) - dead_zone_percent) / usable)
        yaw_offset = round(yaw_range * magnitude) * (1 if distance > 0 else -1)
    if yaw_inverted:
        yaw_offset *= -1
    return {
        "yaw": max(1, min(255, yaw_center + yaw_offset)),
        "tilt": max(1, min(255, tilt_center + tilt_offset)),
    }


def choose_ai_response_movement(roll: float | None = None) -> Movement:
    """Choose response motion with 90% head, 50% torso, and 30% arm usage.

    The supported stock movement groups are weighted so those marginal rates
    hold over time while keeping the loud arms comparatively rare.
    """

    value = random.random() if roll is None else max(0.0, min(0.999999, roll))
    if value < 0.50:
        return Movement.HEAD_ONLY
    if value < 0.70:
        return Movement.HEAD_AND_TORSO
    if value < 0.80:
        return Movement.TORSO_AND_ARMS
    return Movement.ALL


def create_app(
    settings: Settings | None = None,
    credential_validator=validate_elevenlabs_key,
    groq_credential_validator=validate_groq_key,
    sensor_lab: SensorLab | None = None,
    brain_client: LocalBrain | None = None,
    hardware_client: SkellyHardware | None = None,
    dac_client: SacnDacController | None = None,
    local_speech_client: LocalSpeech | None = None,
    classic_audio_client: ClassicAudio | None = None,
) -> FastAPI:
    app_settings = settings or Settings()
    controller = StateController()
    hardware = hardware_client or (
        SimulatedSkelly()
        if app_settings.simulation
        else BleSkelly(
            address=app_settings.ble_address,
            name_filter=app_settings.ble_name,
            timeout=app_settings.ble_connect_timeout_seconds,
        )
    )
    sensors = sensor_lab or SensorLab(
        camera_device=app_settings.camera_device,
        microphone_device=app_settings.microphone_device,
        voice_threshold_dbfs=app_settings.voice_threshold_dbfs,
        speech_model_path=app_settings.speech_model_path,
    )
    brain = brain_client or LocalBrain(
        app_settings.brain_url,
        app_settings.brain_model,
        timeout_seconds=app_settings.brain_timeout_seconds,
    )
    dac = dac_client or SacnDacController(
        target=app_settings.dac_target_ip,
        port=app_settings.dac_target_port,
        universe=app_settings.dac_universe,
        priority=app_settings.dac_priority,
        fps=app_settings.dac_fps,
        source_name=f"{app_settings.name} AI",
        jaw_channel=app_settings.dac_jaw_channel,
        tilt_channel=app_settings.dac_tilt_channel,
        yaw_channel=app_settings.dac_yaw_channel,
        pitch_channel=app_settings.dac_pitch_channel,
        jaw_closed=app_settings.dac_jaw_closed,
        tilt_center=app_settings.dac_tilt_center,
        yaw_center=app_settings.dac_yaw_center,
        pitch_center=app_settings.dac_pitch_center,
    )
    local_speech = local_speech_client or LocalSpeech(
        voice=app_settings.local_speech_voice,
        speed=app_settings.local_speech_speed,
        pitch=app_settings.local_speech_pitch,
        word_gap=app_settings.local_speech_word_gap,
        bluetooth_delay_seconds=app_settings.local_speech_bluetooth_delay_seconds,
        speaker_preroll_seconds=app_settings.local_speech_speaker_preroll_seconds,
        system_helper=app_settings.system_helper,
    )
    from .audio_sessions import audio_session_users
    skelly_audio_session, primary_audio_session = (
        ("dadtech", "skelly-ai") if app_settings.simulation else audio_session_users()
    )
    classic_audio = classic_audio_client or (
        SimulatedClassicAudio()
        if app_settings.simulation
        else BluetoothClassicAudio(
            address=app_settings.classic_audio_address,
            name_filter=app_settings.classic_audio_name,
            pipewire_session=skelly_audio_session,
            timeout_seconds=app_settings.classic_audio_connect_timeout_seconds,
            system_helper=app_settings.system_helper,
        )
    )
    external_audio = (
        SimulatedExternalBluetoothAudio()
        if app_settings.simulation
        else ExternalBluetoothAudio(
            timeout_seconds=app_settings.classic_audio_connect_timeout_seconds,
            system_helper=app_settings.system_helper,
            pipewire_session=primary_audio_session,
        )
    )
    groq_brain = GroqBrain()
    groq_voice = GroqVoice()
    elevenlabs_voice = ElevenLabsVoice()

    provider_store = ProviderSettingsStore(
        app_settings.data_dir,
        ProviderSettings(
            local_voice=app_settings.local_speech_voice,
            local_speed=app_settings.local_speech_speed,
            local_pitch=app_settings.local_speech_pitch,
            local_word_gap=app_settings.local_speech_word_gap,
            speaker_preroll_ms=round(
                app_settings.local_speech_speaker_preroll_seconds * 1000
            ),
        ),
    )
    elevenlabs_cache_path = app_settings.data_dir / "elevenlabs-voices-cache.json"

    def load_elevenlabs_cache() -> dict[str, object]:
        if not elevenlabs_cache_path.exists():
            return {"voices": [], "remaining": None, "limit": None, "remaining_percent": None}
        try:
            import json
            payload = json.loads(elevenlabs_cache_path.read_text(encoding="utf-8"))
            return payload if isinstance(payload, dict) else {"voices": []}
        except (OSError, ValueError):
            return {"voices": [], "remaining": None, "limit": None, "remaining_percent": None}

    def save_elevenlabs_cache(payload: dict[str, object]) -> None:
        import json
        app_settings.data_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
        temporary = app_settings.data_dir / ".elevenlabs-voices-cache.json.tmp"
        temporary.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
        temporary.chmod(0o600)
        temporary.replace(elevenlabs_cache_path)
        elevenlabs_cache_path.chmod(0o600)

    fpp_store = FppSettingsStore(app_settings.data_dir, FppSettings(
        enabled=app_settings.fpp_sync_enabled,
        master_ip=app_settings.fpp_master_ip,
        interface_ip=app_settings.fpp_sync_interface_ip,
    ))
    fpp_settings = fpp_store.load()
    fpp_timeline = None
    fpp_listener = None
    fpp_playback = None
    fpp_poll_task = None
    fpp_connected = False
    fpp_config_lock = asyncio.Lock()
    application_started = False

    async def poll_fpp_connection():
        nonlocal fpp_connected
        try:
            async with httpx.AsyncClient(timeout=2, follow_redirects=False) as client:
                while True:
                    try:
                        response = await client.get(f"http://{fpp_settings.master_ip}/api/system/status")
                        body = response.json()
                        fpp_connected = response.status_code == 200 and isinstance(body, dict) and "fppd" in body and "mode_name" in body
                    except (httpx.HTTPError, ValueError):
                        fpp_connected = False
                    await asyncio.sleep(5)
        finally:
            fpp_connected = False

    async def stop_fpp():
        nonlocal fpp_poll_task, fpp_listener, fpp_playback, fpp_connected
        if fpp_poll_task:
            fpp_poll_task.cancel()
            try:
                await fpp_poll_task
            except asyncio.CancelledError:
                pass
            fpp_poll_task = None
        if fpp_playback:
            await fpp_playback.close()
            fpp_playback = None
        if fpp_listener:
            fpp_listener.close()
            fpp_listener = None
        fpp_connected = False

    fpp_saved_prop_volume = None

    def fpp_stock_target():
        speaker = classic_audio.snapshot()
        if not speaker.connected or not speaker.sink_ready:
            raise SpeechUnavailable("Skelly Bluetooth audio is not ready")
        target = speaker.sink_name or speaker.sink_id
        if not target:
            raise SpeechUnavailable("Skelly Bluetooth audio has no playback target")
        return str(target)

    async def mute_for_fpp():
        nonlocal fpp_saved_prop_volume
        fpp_stock_target()
        fpp_saved_prop_volume = int(hardware.media_status().get("volume", 100))
        await hardware.set_volume(0)

    async def restore_after_fpp():
        nonlocal fpp_saved_prop_volume
        if fpp_saved_prop_volume is not None:
            saved = fpp_saved_prop_volume
            fpp_saved_prop_volume = None
            await hardware.set_volume(saved)

    def fpp_output_ready():
        prop = hardware.snapshot()
        if not dac.snapshot().armed or fpp_settings.play_audio:
            speaker = classic_audio.snapshot()
            if not speaker.connected or not speaker.sink_ready:
                return False
        return (prop.connected and prop.live_mode
                and hardware.media_status().get("playing_serial") is None
                and pi_media_playing_name is None
                and operator_gesture_task is None
                and not perception.status().get("session_active"))

    async def update_fpp_priority(eligible):
        await perception.set_fpp_pause(bool(eligible and fpp_settings.override_ai), resume=application_started)

    def fpp_file_settings(path):
        try:
            return pi_media.get(path.name)
        except PiMediaError:
            return {}

    def fpp_timing_offset():
        path = fpp_timeline.local_file() if fpp_timeline else None
        extra = int(fpp_file_settings(path).get('jaw_timing_offset_ms', 0)) if path else 0
        return -(operation_store.load().jaw_sync_offset_ms + extra) / 1000

    fpp_movement_task = None

    async def apply_fpp_preset(path):
        nonlocal fpp_movement_task
        entry = fpp_file_settings(path)
        if not entry:
            return
        await hardware.set_eye_index(int(entry.get('eye', 1)))
        for channel, light in enumerate(entry.get('lights') or []):
            if channel > 1:
                break
            await hardware.set_lighting(channel, int(light.get('brightness', 255)), int(light.get('r', 255)), int(light.get('g', 0)), int(light.get('b', 0)), int(light.get('effect_mode', 1)), bool(light.get('cycle', False)))
        action = int(entry.get('action', 0))
        if pi_media_movement_bits(action):
            fpp_movement_task = asyncio.create_task(run_pi_media_movement(action, str(entry.get('movement_activity', 'normal'))))

    async def clear_fpp_preset():
        nonlocal fpp_movement_task
        if fpp_movement_task is not None:
            fpp_movement_task.cancel()
            try:
                await fpp_movement_task
            except asyncio.CancelledError:
                pass
            fpp_movement_task = None
        try:
            await hardware.stop()
        except HardwareUnavailable:
            pass

    async def configure_fpp():
        nonlocal fpp_timeline, fpp_listener, fpp_playback, fpp_poll_task
        await stop_fpp()
        fpp_timeline = (MediaTimeline(app_settings.data_dir / "media", str(fpp_settings.master_ip))
                        if fpp_settings.master_ip else None)
        if not fpp_settings.enabled or fpp_timeline is None or not application_started:
            return
        fpp_listener = MultiSyncListener(fpp_timeline)
        fpp_playback = FppPlayback(fpp_timeline, local_speech, dac,
                                  silent=not fpp_settings.play_audio,
                                  stock_before=mute_for_fpp, stock_after=restore_after_fpp, stock_target=fpp_stock_target,
                                  offset_seconds=fpp_timing_offset,
                                  priority_update=update_fpp_priority, preset_before=apply_fpp_preset, preset_after=clear_fpp_preset, file_settings=fpp_file_settings,
                                  ready=fpp_output_ready)
        try:
            await fpp_listener.start(str(fpp_settings.interface_ip))
            await fpp_playback.start()
        except OSError as exc:
            fpp_timeline.listener_error = str(exc)
        fpp_poll_task = asyncio.create_task(poll_fpp_connection())

    def fpp_sync_status() -> dict[str, object]:
        return {
            "enabled": fpp_settings.enabled,
            "configured": bool(fpp_settings.master_ip),
            "override_ai": fpp_settings.override_ai,
            "connected": fpp_connected,
            "listening": bool(fpp_listener and fpp_listener.transport),
            **(fpp_timeline.snapshot() if fpp_timeline else {}),
            **(fpp_playback.status() if fpp_playback else {}),
        }

    operation_store = OperationSettingsStore(
        app_settings.data_dir,
        defaults=OperationSettings(
            listening_sensitivity=dbfs_to_listening_sensitivity(
                app_settings.voice_threshold_dbfs
            )
        ),
    )
    speaker_repair_lock = asyncio.Lock()
    speaker_repair_state = {"state": "idle", "message": ""}
    nag_media_path = app_settings.data_dir / "nag-media.json"
    pi_media = PiMediaLibrary(app_settings.data_dir)
    from .fseq_import import SequenceLibrary, basename as sequence_basename
    sequence_library = SequenceLibrary(app_settings.data_dir)
    sequence_import_lock = asyncio.Lock()
    tts_previews = TTSPreviewManager(app_settings.data_dir)
    tts_generation_lock = asyncio.Lock()
    pi_media_task: asyncio.Task | None = None
    pi_media_playing_name: str | None = None

    def load_nag_media_serials() -> set[int]:
        if not nag_media_path.exists():
            return set()
        try:
            import json
            payload = json.loads(nag_media_path.read_text(encoding="utf-8"))
            values = payload.get("serials", []) if isinstance(payload, dict) else []
            return {int(value) for value in values}
        except (OSError, ValueError, TypeError):
            return set()

    def save_nag_media_serials(serials: set[int]) -> None:
        import json
        app_settings.data_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
        temporary = app_settings.data_dir / ".nag-media.json.tmp"
        temporary.write_text(
            json.dumps({"serials": sorted(serials)}, separators=(",", ":")),
            encoding="utf-8",
        )
        temporary.chmod(0o600)
        temporary.replace(nag_media_path)
        nag_media_path.chmod(0o600)

    def enrich_media_status(status: dict[str, object]) -> dict[str, object]:
        serials = load_nag_media_serials()
        result = dict(status)
        files = []
        for item in status.get("files", []):
            if isinstance(item, dict):
                entry = dict(item)
                entry["nag_response"] = int(entry.get("serial", -1)) in serials
                files.append(entry)
        result["files"] = files
        return result
    onboarding = OnboardingStore(
        app_settings.data_dir,
        app_settings.system_helper,
        enabled=app_settings.onboarding_required,
    )
    updates = UpdateManager(app_settings.data_dir, app_settings.system_helper)
    saved_operation_settings = operation_store.load()
    external_audio.set_saved_target(
        saved_operation_settings.external_bluetooth_address,
        saved_operation_settings.external_bluetooth_name,
    )
    sensors.voice_threshold_dbfs = listening_sensitivity_to_dbfs(
        saved_operation_settings.listening_sensitivity
    )
    if not saved_operation_settings.device_configured:
        clear_hardware_target = getattr(hardware, "clear_saved_target", None)
        if clear_hardware_target is not None:
            clear_hardware_target()
        clear_audio_target = getattr(classic_audio, "clear_saved_target", None)
        if clear_audio_target is not None:
            clear_audio_target()
    else:
        set_hardware_target = getattr(hardware, "set_saved_target", None)
        if set_hardware_target is not None and saved_operation_settings.control_address:
            set_hardware_target(saved_operation_settings.control_address)
        set_audio_target = getattr(classic_audio, "set_saved_target", None)
        if set_audio_target is not None and saved_operation_settings.speaker_address:
            set_audio_target(saved_operation_settings.speaker_address)
    operation_lock = asyncio.Lock()
    operation_state: dict[str, object] = {
        "active_mode": "standby",
        "ready": False,
        "steps": [],
        "last_error": None,
    }
    # The stock controller applies AACA movement selections on its own roughly
    # six-second animation cadence.  Select motion when listening begins so the
    # motors are already approaching that cadence when speech playback starts.
    pending_response_movement: Movement | None = None

    def apply_local_voice_settings(settings: ProviderSettings) -> None:
        configure = getattr(local_speech, "configure", None)
        if configure is not None:
            configure(
                voice=settings.local_voice,
                speed=settings.local_speed,
                pitch=settings.local_pitch,
                word_gap=settings.local_word_gap,
                speaker_preroll_seconds=settings.speaker_preroll_ms / 1000,
                jaw_activity_percent=settings.jaw_activity_percent,
            )

    apply_local_voice_settings(provider_store.load())

    def audio_route_state() -> dict[str, object]:
        settings = operation_store.load()
        skelly_snapshot = classic_audio.snapshot()
        external_snapshot = external_audio.snapshot()
        skelly_ready = bool(
            skelly_snapshot.connected
            and skelly_snapshot.sink_ready
            and (skelly_snapshot.sink_name or skelly_snapshot.sink_id)
        )
        external_ready = bool(
            external_snapshot.connected
            and (external_snapshot.sink_name or external_snapshot.sink_id)
        )
        preferred = settings.audio_output
        fallback_active = preferred == "external_bluetooth" and not external_ready and skelly_ready
        if preferred == "external_bluetooth":
            active = "external_bluetooth" if external_ready else ("skelly" if skelly_ready else "unavailable")
        elif preferred == "skelly":
            active = "skelly" if skelly_ready else "unavailable"
        else:
            active = "system"
        return {
            "preferred": preferred,
            "active": active,
            "fallback_active": fallback_active,
            "external_ready": external_ready,
            "skelly_ready": skelly_ready,
        }

    def apply_audio_output_settings() -> None:
        settings = operation_store.load()
        playback_target: str | None = None
        jaw_mirror_target: str | None = None
        playback_session = skelly_audio_session
        jaw_mirror_volume_target = None
        jaw_mirror_session = skelly_audio_session
        playback_target_required = False
        skelly_snapshot = classic_audio.snapshot()
        external_snapshot = external_audio.snapshot()
        route_state = audio_route_state()
        if settings.audio_output == "skelly":
            playback_target = skelly_snapshot.sink_name or skelly_snapshot.sink_id
        elif settings.audio_output == "external_bluetooth":
            # Keep the image's two-session topology; custom installations use
            # their actual service account for both speaker and external audio.
            # If the external speaker is unavailable, fail over to Skelly rather
            # than dropping speech.  The maintenance loop keeps retrying the
            # preferred external speaker and switches back only between speech
            # requests once its sink is ready again.
            external_target = external_snapshot.sink_name or external_snapshot.sink_id
            skelly_target = skelly_snapshot.sink_name or skelly_snapshot.sink_id
            if route_state["active"] == "external_bluetooth" and external_target:
                playback_session = primary_audio_session
                playback_target_required = True
                playback_target = external_target
                if settings.jaw_follow_speech:
                    jaw_mirror_target = skelly_target
                    jaw_mirror_volume_target = skelly_snapshot.sink_id
            else:
                playback_session = skelly_audio_session
                playback_target_required = False
                playback_target = skelly_target
        elif settings.jaw_follow_speech:
            jaw_mirror_target = skelly_snapshot.sink_name
            jaw_mirror_volume_target = skelly_snapshot.sink_id
        configure_output = getattr(local_speech, "configure_output", None)
        if configure_output is not None:
            configure_output(
                playback_target=playback_target,
                jaw_mirror_target=jaw_mirror_target,
                jaw_mirror_volume_target=jaw_mirror_volume_target,
                jaw_follow_speech=settings.jaw_follow_speech,
                jaw_sync_offset_ms=settings.jaw_sync_offset_ms,
                jaw_mirror_level_percent=settings.jaw_mirror_level_percent,
                playback_session=playback_session,
                jaw_mirror_session=jaw_mirror_session,
                playback_target_required=playback_target_required,
            )

    apply_audio_output_settings()

    async def apply_skelly_speaker_policy(
        settings: OperationSettings,
        *,
        previous: OperationSettings | None = None,
    ) -> OperationSettings:
        """Mute only Skelly's onboard speaker while external audio is selected.

        This uses the prop's BLE speaker-volume command, not PipeWire gain, so the
        full-strength A2DP jaw-mirror stream remains untouched. The user's last
        audible Skelly volume is persisted and restored when external audio is
        disabled.
        """
        status = hardware.media_status()
        current_volume = max(0, min(100, int(status.get("volume", settings.skelly_speaker_restore_volume) or 0)))
        route_state = audio_route_state()
        external_muted = (
            settings.audio_output == "external_bluetooth"
            and settings.mute_skelly_speaker_on_external
            and route_state["active"] == "external_bluetooth"
        )
        previous_external_muted = bool(
            previous
            and previous.audio_output == "external_bluetooth"
            and previous.mute_skelly_speaker_on_external
        )

        if external_muted:
            restore_volume = max(0, min(100, int(settings.skelly_speaker_restore_volume or 0)))
            if not previous_external_muted and current_volume > 0:
                restore_volume = current_volume
            if current_volume != 0:
                try:
                    await hardware.set_volume(0)
                except HardwareUnavailable:
                    return settings
            if restore_volume != settings.skelly_speaker_restore_volume:
                settings = operation_store.save(
                    settings.model_copy(update={"skelly_speaker_restore_volume": restore_volume})
                )
            return settings

        # Do not rely on the in-process hardware cache to prove the prop is
        # audible. The Skelly can remain internally muted at 0 even when the UI
        # and PipeWire both report 100%. Whenever external auto-mute is not
        # active, explicitly re-assert the saved BLE speaker volume.
        restore_volume = max(0, min(100, int(settings.skelly_speaker_restore_volume or 0)))
        if restore_volume <= 0:
            restore_volume = 100
            settings = operation_store.save(
                settings.model_copy(update={"skelly_speaker_restore_volume": restore_volume})
            )
        if previous_external_muted or settings.audio_output == "skelly" or not settings.mute_skelly_speaker_on_external:
            try:
                await hardware.set_volume(restore_volume)
            except HardwareUnavailable:
                pass
        return settings

    async def ensure_skelly_fallback_audio_ready(settings: OperationSettings) -> bool:
        """Establish a real Skelly A2DP fallback path, not just an audible BLE volume.

        External Bluetooth can disappear between background polls.  Fallback is only
        considered ready after the stock Skelly Live endpoint is connected and its
        dadtech PipeWire sink exists.  This deliberately reuses the proven
        Prepare/Connect sequence used by the Setup button.
        """
        if settings.audio_output != "external_bluetooth":
            return False

        restore_volume = max(0, min(100, int(settings.skelly_speaker_restore_volume or 0)))
        if restore_volume <= 0:
            restore_volume = 100
        try:
            await hardware.set_volume(restore_volume)
        except HardwareUnavailable:
            pass

        snapshot = await classic_audio.refresh()
        if snapshot.connected and snapshot.sink_ready and (snapshot.sink_name or snapshot.sink_id):
            apply_audio_output_settings()
            return True

        try:
            # A deliberate OFF -> ON edge wakes the Skelly BR/EDR audio radio on
            # cold boot and after the external speaker has owned the active route.
            await hardware.set_live_mode(False)
            await asyncio.sleep(0.8)
            await hardware.set_live_mode(True)
            await asyncio.sleep(1.5)
            prepare = getattr(classic_audio, "prepare", None)
            snapshot = (
                await prepare(effective_speaker_pin())
                if prepare is not None
                else await classic_audio.connect()
            )
            if snapshot.connected and not snapshot.sink_ready:
                snapshot = await classic_audio.refresh()
                if not snapshot.sink_ready:
                    snapshot = await classic_audio.connect()
            if snapshot.connected and snapshot.sink_ready:
                remember_speaker_connection()
                apply_audio_output_settings()
                return True
        except (HardwareUnavailable, ClassicAudioUnavailable):
            pass

        apply_audio_output_settings()
        return False

    async def restore_external_mute_policy(settings: OperationSettings) -> None:
        """Re-apply external auto-mute after the preferred speaker is truly ready."""
        if (
            settings.audio_output == "external_bluetooth"
            and settings.mute_skelly_speaker_on_external
            and audio_route_state()["active"] == "external_bluetooth"
        ):
            try:
                await hardware.set_volume(0)
            except HardwareUnavailable:
                pass

    async def respond_locally(
        transcript: str, history: list[dict[str, str]]
    ) -> dict[str, object]:
        nonlocal pending_response_movement
        settings = provider_store.load()
        operation_settings = operation_store.load()
        skelly_name = operation_settings.skelly_name
        configure_local_character = getattr(brain, "set_skelly_name", None)
        if configure_local_character is not None:
            configure_local_character(skelly_name)
        configure_groq_character = getattr(groq_brain, "set_skelly_name", None)
        if configure_groq_character is not None:
            configure_groq_character(skelly_name)
        personality_pool = list(operation_settings.personality_pool or ["classic"])
        effective_personality = random.choice(personality_pool)
        configure_local_personality = getattr(brain, "set_personality", None)
        if configure_local_personality is not None:
            configure_local_personality(
                effective_personality, operation_settings.custom_personality
            )
        configure_groq_personality = getattr(groq_brain, "set_personality", None)
        if configure_groq_personality is not None:
            configure_groq_personality(
                effective_personality, operation_settings.custom_personality
            )
        started = asyncio.get_running_loop().time()
        provider_used = settings.brain_provider
        fallback_reason: str | None = None
        if settings.brain_provider == "groq":
            try:
                credentials = credential_store.load()
                if credentials.groq_api_key is None:
                    raise BrainUnavailable(
                        "Save a Groq API key in Setup or choose Local Brain"
                    )
                reply = await groq_brain.respond(
                    credentials.groq_api_key, transcript, history
                )
            except (BrainUnavailable, BrainResponseError) as exc:
                reply = await brain.respond(transcript, history)
                provider_used = "local"
                fallback_reason = str(exc)
        else:
            reply = await brain.respond(transcript, history)
        generation_seconds = round(
            asyncio.get_running_loop().time() - started, 2
        )
        await hardware.set_eye(reply.eye_icon)
        selected_movement = pending_response_movement or choose_ai_response_movement()
        if pending_response_movement is None and hardware.snapshot().movement_armed:
            await hardware.set_movement(selected_movement)
        result = reply.to_dict()
        result["movement"] = selected_movement.value
        result["generation_seconds"] = generation_seconds
        result["brain_provider"] = provider_used
        result["brain_provider_selected"] = settings.brain_provider
        result["personality"] = effective_personality
        result["personality_pool"] = personality_pool
        if fallback_reason:
            result["brain_fallback_reason"] = fallback_reason
        return result

    async def speak_selected(
        text: str,
        *,
        allow_fallback: bool = True,
    ) -> dict[str, object]:
        settings = provider_store.load()
        apply_local_voice_settings(settings)
        # Fast path: use the already-known external PipeWire target when it is
        # healthy. Only perform the expensive live refresh/recovery path when
        # the cached route is not ready.
        operation_settings = operation_store.load()
        if operation_settings.audio_output == "external_bluetooth":
            external_snapshot = external_audio.snapshot()

            if not (
                external_snapshot.connected
                and (external_snapshot.sink_name or external_snapshot.sink_id)
            ):
                try:
                    external_snapshot = await external_audio.refresh()
                except AudioOutputUnavailable:
                    external_snapshot = external_audio.snapshot()

                if not (
                    external_snapshot.connected
                    and (external_snapshot.sink_name or external_snapshot.sink_id)
                ):
                    await ensure_skelly_fallback_audio_ready(operation_settings)
        # Re-apply the latest snapshots so every voice provider (including
        # ElevenLabs WAV playback) uses the same external/main and jaw targets.
        apply_audio_output_settings()
        voice_started = asyncio.get_running_loop().time()
        provider_used = settings.voice_provider
        fallback_reason: str | None = None
        if settings.voice_provider == "local":
            result = await local_speech.speak(text, dac)
        else:
            credentials = credential_store.load()
            try:
                if settings.voice_provider == "groq":
                    if credentials.groq_api_key is None:
                        raise CloudSpeechUnavailable(
                            "Save a Groq API key in Setup or choose Local Voice"
                        )
                    audio = await groq_voice.generate(
                        credentials.groq_api_key,
                        text,
                        settings.groq_voice,
                        settings.groq_voice_style,
                    )
                    engine = f"groq-orpheus:{settings.groq_voice}"
                else:
                    if credentials.api_key is None:
                        raise CloudSpeechUnavailable(
                            "Save an ElevenLabs API key in Setup or choose Local Voice"
                        )
                    # Buffer ElevenLabs PCM into a proper WAV before playback.
                    # The raw streaming path proved fragile on the dual-session
                    # Bluetooth topology (beep/static on some Pi runs), while the
                    # WAV path is already proven for both PipeWire sessions.
                    audio = await elevenlabs_voice.generate(
                        credentials.api_key,
                        text,
                        settings.elevenlabs_voice_id,
                        model=settings.elevenlabs_model,
                        speed=settings.elevenlabs_speed,
                        volume_percent=settings.elevenlabs_volume_percent,
                    )
                    engine = f"elevenlabs:{settings.elevenlabs_model}"
                    result = await local_speech.play_wav_bytes(
                        audio,
                        dac,
                        engine=engine,
                        cloud_used=True,
                    )
            except CloudSpeechUnavailable as exc:
                if not allow_fallback:
                    raise SpeechUnavailable(str(exc)) from exc
                fallback_reason = str(exc)
                provider_used = "local"
                result = await local_speech.speak(text, dac)
            else:
                if settings.voice_provider == "groq":
                    voice_generation_seconds = round(
                        asyncio.get_running_loop().time() - voice_started, 2
                    )
                    result = await local_speech.play_wav_bytes(
                        audio,
                        dac,
                        engine=engine,
                        cloud_used=True,
                    )
                else:
                    voice_generation_seconds = round(
                        asyncio.get_running_loop().time() - voice_started, 2
                    )
                result["voice_generation_seconds"] = voice_generation_seconds
                if settings.voice_provider == "elevenlabs":
                    result["voice_model"] = settings.elevenlabs_model
                    result["voice_speed"] = settings.elevenlabs_speed
                    result["voice_volume_percent"] = settings.elevenlabs_volume_percent
        result["voice_provider"] = provider_used
        result["voice_provider_selected"] = settings.voice_provider
        if fallback_reason:
            result["voice_fallback_reason"] = fallback_reason
        result["total_speech_seconds"] = round(
            asyncio.get_running_loop().time() - voice_started, 2
        )
        return result

    async def respond_automatically(
        transcript: str, history: list[dict[str, str]]
    ) -> dict[str, object]:
        nonlocal pending_response_movement
        try:
            result = await respond_locally(transcript, history)
            try:
                result["speech"] = await speak_selected(str(result["spoken_response"]))
            except SpeechUnavailable as exc:
                result["speech"] = {
                    "spoken": False,
                    "error": str(exc),
                    "elevenlabs_used": False,
                }
            return result
        finally:
            pending_response_movement = None
            try:
                await hardware.stop()
            except HardwareUnavailable:
                pass

    async def end_local_session() -> None:
        nonlocal pending_response_movement
        pending_response_movement = None
        try:
            await hardware.stop()
            await hardware.set_eye(EyeIcon.NORMAL)
        finally:
            if dac.snapshot().armed:
                try:
                    await dac.center()
                except DacUnavailable:
                    pass

    async def show_local_phase_cue(phase: str) -> None:
        nonlocal pending_response_movement
        cue_eye = {
            "listening": EyeIcon.GREEN,
            "thinking": EyeIcon.SPIRAL,
            "no_speech": EyeIcon.NORMAL,
        }.get(phase)
        if cue_eye is None or controller.snapshot().mode == Mode.SHOW_LOCKED:
            return

        if phase == "listening":
            pending_response_movement = None
            if hardware.snapshot().movement_armed:
                selected_movement = choose_ai_response_movement()
                try:
                    await hardware.set_movement(selected_movement)
                except HardwareUnavailable:
                    pass
                else:
                    pending_response_movement = selected_movement
                    # The stock controller can discard the first of two BLE
                    # writes sent in the same connection interval.  Give the
                    # movement selection time to clear, then make the visible
                    # listening eye cue the final command.
                    await asyncio.sleep(0.2)
        elif phase == "no_speech":
            pending_response_movement = None
            try:
                await hardware.stop()
            except HardwareUnavailable:
                pass
            else:
                await asyncio.sleep(0.2)

        try:
            await hardware.set_eye(cue_eye)
        except HardwareUnavailable:
            # The dashboard cue still works while the prop is disconnected.
            pass

        if not dac.snapshot().armed:
            return
        try:
            if phase == "listening":
                camera = sensors.status().get("camera", {})
                camera_status = camera if isinstance(camera, dict) else {}
                pose = _listening_head_pose(
                    camera_status,
                    yaw_center=app_settings.dac_yaw_center,
                    tilt_center=app_settings.dac_tilt_center,
                    yaw_range=app_settings.tracking_yaw_range,
                    dead_zone_percent=app_settings.tracking_dead_zone_percent,
                    tilt_offset=app_settings.tracking_listening_tilt_offset,
                    yaw_inverted=app_settings.tracking_yaw_inverted,
                )
                await dac.set_position(jaw=0, **pose)
            elif phase == "no_speech":
                await dac.center()
        except DacUnavailable:
            pass

    async def prepare_pi_media_audio_output() -> None:
        operation_settings = operation_store.load()
        if operation_settings.audio_output == "external_bluetooth":
            external_snapshot = external_audio.snapshot()
            if not (
                external_snapshot.connected
                and (external_snapshot.sink_name or external_snapshot.sink_id)
            ):
                try:
                    external_snapshot = await external_audio.refresh()
                except AudioOutputUnavailable:
                    external_snapshot = external_audio.snapshot()
                if not (
                    external_snapshot.connected
                    and (external_snapshot.sink_name or external_snapshot.sink_id)
                ):
                    await ensure_skelly_fallback_audio_ready(operation_settings)
        apply_audio_output_settings()

    def movement_for_pi_action(action: int) -> Movement:
        return {
            0: Movement.NONE,
            1: Movement.HEAD_ONLY,
            2: Movement.ARMS_ONLY,
            3: Movement.HEAD_AND_ARMS,
            4: Movement.TORSO_ONLY,
            5: Movement.HEAD_AND_TORSO,
            6: Movement.TORSO_AND_ARMS,
            7: Movement.ALL,
            255: Movement.ALL,
        }.get(int(action), Movement.ALL)

    def pi_media_movement_bits(action: int) -> int:
        return 7 if int(action) == 255 else int(action) & 7

    def movement_for_pi_bits(bits: int) -> Movement:
        return movement_for_pi_action(bits)

    async def run_pi_media_movement(
        action: int,
        activity: str,
    ) -> None:
        bits = pi_media_movement_bits(action)
        if bits == 0:
            return
        ranges = {
            "low": {1: (5.0, 9.0), 2: (15.0, 25.0), 4: (10.0, 18.0)},
            "normal": {1: (2.0, 5.0), 2: (8.0, 15.0), 4: (5.0, 10.0)},
            "high": {1: (1.5, 3.0), 2: (5.0, 9.0), 4: (3.0, 6.0)},
        }
        timing = ranges.get(activity, ranges["normal"])
        selected = [bit for bit in (1, 2, 4) if bits & bit]
        loop = asyncio.get_running_loop()

        # Preserve the familiar immediate opening motion, then keep scheduling
        # only the movement types selected for this Pi Media preset.
        await hardware.arm_movement(True)
        await hardware.set_movement(movement_for_pi_bits(bits))
        due = {
            bit: loop.time() + random.uniform(*timing[bit])
            for bit in selected
        }
        while True:
            next_time = min(due.values())
            await asyncio.sleep(max(0.0, next_time - loop.time()))
            now = loop.time()
            # Nearby triggers are combined so movement looks organic instead of
            # sending several motor commands back-to-back.
            firing = [
                bit for bit in selected
                if due[bit] <= now + 0.75
            ]
            firing_bits = 0
            for bit in firing:
                firing_bits |= bit
                due[bit] = now + random.uniform(*timing[bit])
            await hardware.set_movement(movement_for_pi_bits(firing_bits))

    async def run_pi_media(name: str) -> dict[str, object]:
        nonlocal pi_media_playing_name
        entry = pi_media.get(name)
        if entry.get("enabled", True) is False:
            raise PiMediaError("That Pi media preset is disabled")
        pi_media_playing_name = str(entry["name"])
        movement_task: asyncio.Task | None = None
        try:
            await hardware.set_eye_index(int(entry.get("eye", 1)))
            lights = entry.get("lights") or []
            torso = lights[0] if len(lights) > 0 else {}
            head = lights[1] if len(lights) > 1 else {}
            for channel, light in ((0, torso), (1, head)):
                await hardware.set_lighting(
                    channel,
                    int(light.get("brightness", 255)),
                    int(light.get("r", 255)),
                    int(light.get("g", 0)),
                    int(light.get("b", 0)),
                    int(light.get("effect_mode", 1)),
                    bool(light.get("cycle", False)),
                )
            action = int(entry.get("action", 255))
            if pi_media_movement_bits(action):
                movement_task = asyncio.create_task(
                    run_pi_media_movement(
                        action,
                        str(entry.get("movement_activity", "normal")),
                    )
                )
            else:
                await hardware.stop()
            await prepare_pi_media_audio_output()
            offset = int(entry.get('jaw_timing_offset_ms', 0))
            if offset > 0:
                await asyncio.sleep(offset / 1000)
            return await local_speech.play_audio_file(
                pi_media.path_for(name),
                dac,
                engine=f"pi-media:{name}",
                start_seconds=max(0.0, -offset / 1000),
                jaw_follow=bool(entry.get("jaw_sync", True)),
            )
        finally:
            if movement_task is not None:
                movement_task.cancel()
                try:
                    await movement_task
                except asyncio.CancelledError:
                    pass
            try:
                await hardware.stop()
            except HardwareUnavailable:
                pass
            pi_media_playing_name = None

    async def stop_pi_media() -> None:
        nonlocal pi_media_task, pi_media_playing_name
        task = pi_media_task
        pi_media_task = None
        pi_media_playing_name = None
        if task is not None and not task.done():
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass
        try:
            await hardware.stop()
        except HardwareUnavailable:
            pass

    interaction_snapshot_dir = app_settings.data_dir / "interaction-snapshots"
    interaction_snapshot_limit = 100

    async def save_interaction_snapshot(
        event_id: int, session_id: int, turn_number: int
    ) -> str | None:
        try:
            jpeg = await sensors.analyze_camera()
        except SensorUnavailable:
            return None
        interaction_snapshot_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
        filename = f"event-{event_id:06d}-session-{session_id:04d}-turn-{turn_number:03d}.jpg"
        path = interaction_snapshot_dir / filename
        path.write_bytes(jpeg)
        path.chmod(0o600)
        snapshots = sorted(
            interaction_snapshot_dir.glob("event-*.jpg"),
            key=lambda item: item.stat().st_mtime,
            reverse=True,
        )
        for stale in snapshots[interaction_snapshot_limit:]:
            try:
                stale.unlink()
            except OSError:
                pass
        return f"/api/perception/snapshots/{filename}"

    async def perform_lure(
        settings: OperationSettings, *, unattended: bool = False
    ) -> dict[str, object] | None:
        if settings.nag_mode == "disabled":
            return None

        if settings.nag_mode in {"media", "pi_media"}:
            eligible: list[dict[str, object]] = []
            if settings.nag_mode == "media":
                media_status = hardware.media_status()
                if not media_status.get("files"):
                    try:
                        media_status = await hardware.refresh_media_files()
                    except HardwareUnavailable:
                        media_status = {"files": []}
                eligible = [
                    {**item, "_source": "skelly"}
                    for item in enrich_media_status(media_status).get("files", [])
                    if isinstance(item, dict)
                    and item.get("nag_response") is True
                    and item.get("enabled", True) is not False
                ]
            else:
                eligible = [
                    {**item, "_source": "pi"}
                    for item in pi_media.status().get("files", [])
                    if isinstance(item, dict)
                    and item.get("nag_response") is True
                    and item.get("enabled", True) is not False
                ]
            if not eligible:
                return None
            previous = getattr(perform_visitor_nag, "_last_media_key", None)
            keyed = [
                (
                    f"pi:{item.get('name')}"
                    if item.get("_source") == "pi"
                    else f"skelly:{item.get('serial')}"
                )
                for item in eligible
            ]
            alternatives = [
                item for item, key in zip(eligible, keyed, strict=False)
                if key != previous
            ]
            selected = random.choice(alternatives or eligible)
            if selected.get("_source") == "pi":
                name = str(selected["name"])
                await run_pi_media(name)
                key = f"pi:{name}"
                setattr(perform_visitor_nag, "_last_media_key", key)
                return {"performed": True, "mode": "media", "source": "pi", "name": name}
            serial = int(selected["serial"])
            async with local_speech._lock:
                await hardware.play_media(serial, True)
            key = f"skelly:{serial}"
            setattr(perform_visitor_nag, "_last_media_key", key)
            return {"performed": True, "mode": "media", "source": "skelly", "serial": serial}

        prompt = (
            (
                "No visitor is currently interacting with you. "
                "Say one short playful Halloween line that advertises that passersby can talk "
                "to you and that you can hear them. Use at most 12 words. "
            )
            if unattended
            else (
                "A visitor is standing nearby but has not spoken to you. "
                "Get their attention and clearly tell them they can talk to you. "
                "Use one playful Halloween line of at most 12 words. "
            )
        )
        prompt += "Do not introduce yourself or say your name."
        result = await respond_automatically(prompt, [])
        return {"performed": True, "mode": "ai", "response": result.get("spoken_response")}

    async def perform_visitor_nag(
        nag_count: int, session_elapsed: float, since_last_nag: float | None
    ) -> dict[str, object] | None:
        settings = operation_store.load()
        if settings.nag_mode == "disabled":
            return None
        if nag_count >= settings.nag_max_per_visitor:
            return None
        if nag_count == 0 and session_elapsed < settings.nag_delay_seconds:
            return {
                "performed": False,
                "wait_seconds": round(
                    settings.nag_delay_seconds - session_elapsed, 2
                ),
            }
        if nag_count > 0 and (
            since_last_nag is None or since_last_nag < settings.nag_cooldown_seconds
        ):
            return None
        if settings.nag_require_presence:
            camera = sensors.status().get("camera", {})
            if not isinstance(camera, dict) or not bool(camera.get("presence_detected")):
                return None
        return await perform_lure(settings)

    async def perform_unattended_nag() -> dict[str, object] | None:
        settings = operation_store.load()
        if not settings.nag_unattended_enabled:
            return None
        return await perform_lure(settings, unattended=True)

    def unattended_lure_settings() -> dict[str, object]:
        settings = operation_store.load()
        return {
            "enabled": settings.nag_unattended_enabled
            and settings.nag_mode != "disabled",
            "interval_seconds": settings.nag_unattended_interval_seconds,
        }

    def perception_trigger_settings() -> dict[str, bool]:
        settings = operation_store.load()
        return {
            "audio": settings.trigger_on_audio,
            "face": settings.trigger_on_face,
            "motion": settings.trigger_on_motion,
            "camera_moves": settings.camera_mount == "moving",
        }

    perception = PerceptionEngine(
        sensors,
        show_locked=lambda: controller.snapshot().mode == Mode.SHOW_LOCKED,
        responder=respond_automatically,
        session_ended=end_local_session,
        phase_cue=show_local_phase_cue,
        nagger=perform_visitor_nag,
        # Retain stored legacy welcome fields, but never play an automatic greeting.
        welcomer=None,
        unattended_nagger=perform_unattended_nag,
        unattended_lure_settings=unattended_lure_settings,
        snapshotter=save_interaction_snapshot,
        trigger_settings=perception_trigger_settings,
        camera_motion_active=hardware.camera_motion_active,
        camera_interval_seconds=app_settings.perception_camera_interval_seconds,
        presence_confirmations=app_settings.perception_presence_confirmations,
        clear_confirmations=app_settings.perception_clear_confirmations,
        record_seconds=app_settings.perception_record_seconds,
        silence_seconds=app_settings.perception_silence_seconds,
        departure_motion_threshold=app_settings.perception_departure_motion_threshold,
    )
    credential_store = CredentialStore(
        app_settings.data_dir,
        defaults=ElevenLabsCredentials(
            api_key=app_settings.elevenlabs_api_key,
            groq_api_key=app_settings.groq_api_key,
        ),
    )
    def effective_speaker_pin() -> str:
        saved = credential_store.load().speaker_pin
        return saved.get_secret_value() if saved else app_settings.classic_audio_pin

    static_dir = Path(__file__).parent / "static"
    operator_gesture_lock = asyncio.Lock()
    operator_gesture_task: asyncio.Task[dict[str, object]] | None = None
    auto_start_task: asyncio.Task[None] | None = None
    external_audio_reconnect_task: asyncio.Task[None] | None = None

    async def auto_start_saved_mode() -> None:
        await asyncio.sleep(0.25)
        settings = operation_store.load()
        if not settings.device_configured or not settings.auto_start:
            return
        if settings.default_mode == "idle":
            return
        try:
            await start_operation_mode(settings.default_mode)
        except HTTPException:
            # The dashboard reports the ordered startup steps and the exact failure.
            return

    async def maintain_external_audio_connection() -> None:
        while True:
            await asyncio.sleep(15)
            if speaker_repair_lock.locked():
                continue
            settings = operation_store.load()
            if settings.audio_output == "skelly" and settings.device_configured and settings.speaker_address:
                try:
                    snapshot = await classic_audio.refresh()
                    if not snapshot.connected or not snapshot.sink_ready or not snapshot.sink_id:
                        snapshot = await classic_audio.connect(route=True)
                    if snapshot.connected and snapshot.sink_ready and snapshot.sink_id:
                        remember_speaker_connection()
                        apply_audio_output_settings()
                except ClassicAudioUnavailable:
                    # Do not reset a bond or change the selected output during
                    # unattended recovery. The existing status shows the error.
                    pass
                continue
            if settings.audio_output != "external_bluetooth" or not settings.external_bluetooth_address:
                continue
            try:
                snapshot = await external_audio.refresh()
                if not snapshot.connected or not snapshot.sink_id:
                    # Fail over immediately while the preferred speaker is off,
                    # out of range, or owned by the wrong PipeWire session.
                    await ensure_skelly_fallback_audio_ready(settings)
                    snapshot = await external_audio.connect(route=True)

                # External is now genuinely usable in skelly-ai's PipeWire
                # session.  Restore the user's auto-mute choice before future
                # speech, then repair jaw-follow if the temporary ownership
                # reservation caused dadtech's Skelly sink to disappear.
                await restore_external_mute_policy(settings)
                if settings.jaw_follow_speech and settings.hardware_profile != "dac":
                    skelly = await classic_audio.refresh()
                    if not skelly.connected or not skelly.sink_id:
                        try:
                            await classic_audio.connect(route=False)
                            remember_speaker_connection()
                        except ClassicAudioUnavailable:
                            pass
                apply_audio_output_settings()
            except AudioOutputUnavailable:
                await ensure_skelly_fallback_audio_ready(settings)
                # Keep retrying in the background when the speaker returns.
                continue

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        nonlocal auto_start_task, external_audio_reconnect_task
        nonlocal application_started
        application_started = True
        await configure_fpp()
        await controller.ready()
        if operation_store.load().device_configured:
            try:
                await hardware.connect()
                await apply_skelly_speaker_policy(operation_store.load())
            except HardwareUnavailable:
                # Keep the setup dashboard available when the prop is off or out of range.
                pass
            await classic_audio.refresh()
            try:
                await external_audio.refresh()
            except AudioOutputUnavailable:
                pass
            boot_settings = operation_store.load()
            if boot_settings.audio_output == "external_bluetooth":
                external_snapshot = external_audio.snapshot()
                if external_snapshot.connected and external_snapshot.sink_id:
                    await restore_external_mute_policy(boot_settings)
                else:
                    await ensure_skelly_fallback_audio_ready(boot_settings)
            apply_audio_output_settings()
        external_audio_reconnect_task = asyncio.create_task(maintain_external_audio_connection())
        startup_settings = operation_store.load()
        if startup_settings.auto_start and startup_settings.device_configured:
            auto_start_task = asyncio.create_task(auto_start_saved_mode())
        yield
        if auto_start_task is not None and not auto_start_task.done():
            auto_start_task.cancel()
            try:
                await auto_start_task
            except asyncio.CancelledError:
                pass
        if external_audio_reconnect_task is not None and not external_audio_reconnect_task.done():
            external_audio_reconnect_task.cancel()
            try:
                await external_audio_reconnect_task
            except asyncio.CancelledError:
                pass
        application_started = False
        await stop_fpp()
        await perception.stop()
        await dac.close()
        await hardware.disconnect()

    app = FastAPI(title="UltraSkellyAdvanced", version=__version__, lifespan=lifespan)

    @app.middleware("http")
    async def protect_speaker_repair(request: Request, call_next):
        path = request.url.path
        if speaker_repair_lock.locked() and request.method in {"POST", "PUT", "DELETE"} and (
            path.startswith(("/api/audio/", "/api/hardware/", "/api/mode/"))
            or path in {"/api/operation/start", "/api/operation/settings", "/api/setup/forget-skelly", "/api/perception/start"}
        ):
            return JSONResponse(status_code=409, content={"detail": "Wait for speaker repair to finish"})
        return await call_next(request)

    @app.middleware("http")
    async def protect_tts(request: Request, call_next):
        if request.url.path.startswith(("/api/pi-media/tts/", "/api/backup/")):
            # Match ordinary dashboard access: LAN clients and the local nginx
            # proxy do not need a second operator password. Forwarding headers
            # never turn a public direct peer into a trusted local client.
            client_host = request.client.host if request.client else ""
            try:
                local_network = ipaddress.ip_address(client_host).is_private
            except ValueError:
                local_network = client_host == "testclient"
            if not local_network:
                return JSONResponse(status_code=403, content={"detail": "Dashboard tools are available only from this controller's local network"})
            origin = request.headers.get("origin")
            if (origin and origin != str(request.base_url).rstrip("/")) or request.headers.get("sec-fetch-site") == "cross-site":
                return JSONResponse(status_code=403, content={"detail": "Cross-origin TTS access denied"})
        return await call_next(request)

    app.state.settings = app_settings
    app.state.controller = controller
    app.state.hardware = hardware
    app.state.sensors = sensors
    app.state.perception = perception
    app.state.brain = brain
    app.state.dac = dac
    app.state.local_speech = local_speech
    app.state.classic_audio = classic_audio
    app.state.external_audio = external_audio
    app.state.credential_store = credential_store
    app.state.provider_store = provider_store
    app.state.operation_store = operation_store
    app.state.onboarding = onboarding
    app.state.updates = updates

    def require_fpp_token(x_skelly_token: str | None) -> None:
        if not operation_store.load().allow_fpp_override:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="FPP override is disabled in Setup",
            )
        configured = app_settings.fpp_token
        if configured is None:
            return
        if x_skelly_token != configured.get_secret_value():
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)

    def state_response() -> dict[str, object]:
        credential_status = credential_store.status()
        groq_status = credential_store.groq_status()
        providers = provider_store.load()
        public_device = app_settings.public_dict()
        public_device["elevenlabs_configured"] = credential_status.key_configured
        public_device["elevenlabs_key_configured"] = credential_status.key_configured
        public_device["groq_key_configured"] = groq_status.key_configured
        public_device["brain_provider"] = providers.brain_provider
        public_device["voice_provider"] = providers.voice_provider
        return {
            "version": __version__,
            "device": public_device,
            "state": controller.snapshot().to_dict(),
            "hardware": hardware.snapshot().to_dict(),
            "audio": classic_audio.snapshot().to_dict(),
            "external_audio": external_audio.snapshot().to_dict(),
            "audio_route": audio_route_state(),
            "fpp_sync": fpp_sync_status(),
            "dac": dac.snapshot().to_dict(),
            "operation": {
                **operation_state,
                "settings": operation_store.load().model_dump(),
            },
        }

    def remember_control_connection() -> None:
        snapshot = hardware.snapshot()
        settings = operation_store.load()
        changes: dict[str, object] = {"device_configured": True}
        if snapshot.address:
            changes["control_address"] = snapshot.address
        try:
            operation_store.save(settings.model_copy(update=changes))
        except OSError:
            # A live connection should still work if its optional binding cannot persist.
            pass

    def remember_speaker_connection() -> None:
        snapshot = classic_audio.snapshot()
        if not snapshot.address:
            return
        settings = operation_store.load()
        try:
            operation_store.save(
                settings.model_copy(
                    update={
                        "device_configured": True,
                        "speaker_address": snapshot.address,
                    }
                )
            )
        except OSError:
            # Audio remains usable even if the binding cannot be persisted.
            pass

    def require_local_setup(request: Request) -> None:
        client_host = request.client.host if request.client else ""
        try:
            local_network = ipaddress.ip_address(client_host).is_private
        except ValueError:
            local_network = client_host == "testclient"
        if not local_network:
            raise HTTPException(
                status_code=403,
                detail="Setup changes are accepted only from this Pi's local network",
            )

    def require_manual_hardware_access() -> None:
        if speaker_repair_lock.locked():
            raise HTTPException(status_code=409, detail="Wait for speaker repair to finish")
        mode = controller.snapshot().mode
        if mode == Mode.SHOW_LOCKED:
            raise HTTPException(
                status_code=409,
                detail="Operator and AI hardware commands are blocked during a show",
            )
        if mode == Mode.FAULT:
            raise HTTPException(
                status_code=409,
                detail="Hardware commands are blocked while the controller is faulted",
            )

    def require_manual_conversation_access() -> None:
        require_manual_hardware_access()
        if perception.status()["enabled"]:
            raise HTTPException(
                status_code=409,
                detail="Stop AI Mode before using the Operator microphone",
            )

    def require_developer_mode() -> None:
        if not app_settings.developer_mode:
            raise HTTPException(status_code=404, detail="Not found")

    def require_operator_mode() -> None:
        require_manual_hardware_access()
        if operation_state["active_mode"] != "manual":
            raise HTTPException(
                status_code=409,
                detail="Start Operator Mode before using live operator controls",
            )

    @staticmethod
    def _axis_value(value: int) -> int:
        return max(1, min(255, value))

    async def _run_dac_gesture(gesture: str) -> dict[str, object]:
        before = dac.snapshot()
        if not before.armed:
            raise DacUnavailable(
                "Advanced head gestures require the DAC to be armed"
            )
        original = dict(before.values)
        yaw_left, yaw_right = (255, 1) if app_settings.tracking_yaw_inverted else (1, 255)
        direct_positions: dict[str, dict[str, int]] = {
            "look_up": {"pitch": 255},
            "look_down": {"pitch": 1},
            "look_left": {"yaw": yaw_left},
            "look_right": {"yaw": yaw_right},
            "center": {
                "jaw": 0,
                "tilt": app_settings.dac_tilt_center,
                "yaw": app_settings.dac_yaw_center,
                "pitch": app_settings.dac_pitch_center,
            },
            "tilt_left": {"tilt": 1},
            "tilt_right": {"tilt": 255},
            "listen": {
                "jaw": 0,
                "tilt": _axis_value(app_settings.dac_tilt_center + 45),
                "pitch": _axis_value(app_settings.dac_pitch_center + 22),
            },
        }
        if gesture in direct_positions:
            snapshot = await dac.set_position(**direct_positions[gesture])
            return {"gesture": gesture, "complete": True, "dac": snapshot.to_dict()}

        async def move(axis: str, value: int, delay: float) -> None:
            await dac.set_position(**{axis: _axis_value(value)})
            await asyncio.sleep(delay)

        try:
            if gesture == "yes":
                for _ in range(3):
                    await move("pitch", 225, 0.22)
                    await move("pitch", 35, 0.22)
            elif gesture == "no":
                for _ in range(3):
                    await move("yaw", yaw_left, 0.22)
                    await move("yaw", yaw_right, 0.22)
            elif gesture == "confused":
                await move("tilt", 210, 0.45)
                await move("tilt", 55, 0.45)
                await move("tilt", 195, 0.45)
            elif gesture == "laugh":
                for index in range(7):
                    await dac.set_position(
                        jaw=255 if index % 2 == 0 else 0,
                        tilt=165 if index % 2 == 0 else 105,
                    )
                    await asyncio.sleep(0.22)
            else:
                raise DacUnavailable(f"Unknown DAC gesture: {gesture}")
        finally:
            await dac.set_position(
                jaw=0,
                tilt=int(original["tilt"]),
                yaw=int(original["yaw"]),
                pitch=int(original["pitch"]),
            )
        return {"gesture": gesture, "complete": True, "dac": dac.snapshot().to_dict()}

    async def _perform_operator_gesture(gesture: str) -> dict[str, object]:
        if gesture != "laugh":
            return await _run_dac_gesture(gesture)

        settings = provider_store.load()
        media = hardware.media_status()
        files = media.get("files", [])
        laugh_file = next(
            (
                item
                for item in files
                if isinstance(item, dict)
                and any(word in str(item.get("name", "")).lower() for word in ("laugh", "cackle"))
            ),
            None,
        )
        dac_task = asyncio.create_task(_run_dac_gesture("laugh")) if dac.snapshot().armed else None
        audio_result: dict[str, object]
        try:
            if settings.voice_provider != "local":
                try:
                    audio_result = await speak_selected("Ha! Ha! Ha! Ha!", allow_fallback=False)
                    audio_result["source"] = f"cloud_{settings.voice_provider}"
                except SpeechUnavailable:
                    if laugh_file is not None:
                        async with local_speech._lock:
                            await hardware.play_media(int(laugh_file["serial"]), True)
                        audio_result = {"source": "skelly_media", "name": str(laugh_file.get("name") or "Laugh")}
                    else:
                        apply_local_voice_settings(settings)
                        audio_result = await local_speech.speak("Ha! Ha! Ha! Ha!", dac)
                        audio_result["source"] = "offline_local"
            elif laugh_file is not None:
                async with local_speech._lock:
                    await hardware.play_media(int(laugh_file["serial"]), True)
                audio_result = {
                    "source": "skelly_media",
                    "name": str(laugh_file.get("name") or "Laugh"),
                }
            else:
                apply_local_voice_settings(settings)
                audio_result = await local_speech.speak("Ha! Ha! Ha! Ha!", dac)
                audio_result["source"] = "offline_local"
            if dac_task is not None:
                await dac_task
        except BaseException:
            if dac_task is not None and not dac_task.done():
                dac_task.cancel()
                try:
                    await dac_task
                except asyncio.CancelledError:
                    pass
            raise
        return {
            "gesture": "laugh",
            "complete": True,
            "audio": audio_result,
            "dac_used": dac.snapshot().armed,
        }

    async def _cancel_operator_gesture() -> bool:
        nonlocal operator_gesture_task
        task = operator_gesture_task
        operator_gesture_task = None
        if task is None or task.done():
            return False
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass
        if dac.snapshot().armed:
            try:
                await dac.set_position(jaw=0)
            except DacUnavailable:
                pass
        return True

    async def recover_audio_for_mode(settings: OperationSettings) -> None:
        """Recover optional audio routes without delaying AI/Operator control startup."""
        try:
            if settings.audio_output == "skelly":
                await classic_audio.connect(route=True)
                remember_speaker_connection()
            elif settings.audio_output == "external_bluetooth":
                if settings.jaw_follow_speech and settings.hardware_profile != "dac":
                    try:
                        await classic_audio.connect(route=False)
                        remember_speaker_connection()
                    except ClassicAudioUnavailable:
                        pass
                try:
                    await external_audio.connect(route=True)
                except AudioOutputUnavailable:
                    pass
            elif settings.jaw_follow_speech and settings.hardware_profile != "dac":
                try:
                    await classic_audio.connect(route=False)
                    remember_speaker_connection()
                except ClassicAudioUnavailable:
                    pass
        finally:
            apply_audio_output_settings()

    async def start_operation_mode(selected_mode: str) -> dict[str, object]:
        """Prepare the selected operating mode in one ordered, explicit action."""

        async with operation_lock:
            settings = operation_store.load()
            steps: list[str] = []
            operation_state.update(
                active_mode="starting",
                ready=False,
                steps=steps,
                last_error=None,
            )
            try:
                await perception.stop()
                steps.append("Visitor listening reset")
                if not hardware.snapshot().connected:
                    await hardware.connect()
                remember_control_connection()
                settings = await apply_skelly_speaker_policy(settings)
                if settings.audio_output == "external_bluetooth" and settings.mute_skelly_speaker_on_external:
                    steps.append("Skelly speaker muted; jaw mirror remains active")
                steps.append("Prop BLE connected")
                await controller.set_interactive()
                steps.append("Local control enabled")
                await hardware.arm_movement(True)
                steps.append("Built-in motors armed")

                if settings.hardware_profile == "dac":
                    await dac.arm()
                    await dac.center()
                    steps.append("DAC armed; head centered; jaw closed")

                if selected_mode in {"ai", "manual"}:
                    await hardware.set_live_mode(True)
                    steps.append("Live Mode enabled")
                    await asyncio.sleep(0.8)
                    if settings.audio_output == "skelly":
                        steps.append("Skelly speaker recovery started in background")
                    elif settings.audio_output == "external_bluetooth":
                        steps.append("External audio and jaw mirror recovery started in background")
                    else:
                        steps.append("Pi / USB audio selected; jaw mirror recovery started in background")
                    asyncio.create_task(recover_audio_for_mode(settings))
                    apply_audio_output_settings()

                if selected_mode == "ai":
                    await perception.start()
                    steps.append("Camera and microphone visitor monitor started")

                operation_state.update(
                    active_mode=selected_mode,
                    ready=True,
                    steps=steps,
                    last_error=None,
                )
            except (
                HardwareUnavailable,
                ClassicAudioUnavailable,
                AudioOutputUnavailable,
                DacUnavailable,
                SensorUnavailable,
                InvalidTransition,
            ) as exc:
                operation_state.update(
                    active_mode="needs_attention",
                    ready=False,
                    steps=steps,
                    last_error=str(exc),
                )
                raise HTTPException(status_code=503, detail=str(exc)) from exc
            return state_response()

    async def stop_operation_mode() -> dict[str, object]:
        async with operation_lock:
            await _cancel_operator_gesture()
            await perception.stop()
            try:
                if hardware.snapshot().connected:
                    await hardware.arm_movement(False)
            except HardwareUnavailable:
                pass
            await dac.release()
            try:
                await controller.set_idle()
            except InvalidTransition as exc:
                raise HTTPException(status_code=409, detail=str(exc)) from exc
            operation_state.update(
                active_mode="standby",
                ready=False,
                steps=["Interaction stopped", "Motor outputs released"],
                last_error=None,
            )
            return state_response()

    @app.get("/api/health")
    async def health() -> dict[str, str]:
        return {"status": "ok", "version": __version__}

    @app.get("/api/onboarding/status")
    async def onboarding_status() -> dict[str, object]:
        return onboarding.public_status(
            prop_configured=operation_store.load().device_configured
        )

    @app.post("/api/onboarding/progress")
    async def onboarding_progress(request: Request):
        require_local_operator(request)
        body = await request.json()
        step = body.get("step") if isinstance(body, dict) else None
        if type(step) is not int or not 0 <= step <= 6:
            raise HTTPException(422, "Invalid setup step")
        state = onboarding.load()
        state.wizard_step = step
        state.wizard_complete = body.get("complete") is True
        if state.wizard_complete and step != 6:
            raise HTTPException(422, "Finish setup from the Ready screen")
        onboarding.save(state)
        return onboarding.public_status(prop_configured=operation_store.load().device_configured)

    @app.get("/api/onboarding/wifi")
    async def onboarding_wifi_scan(request: Request) -> dict[str, object]:
        require_local_setup(request)
        try:
            return {"networks": onboarding.scan_wifi(),
                    "rescan_warning": onboarding.wifi_rescan_warning()}
        except RuntimeError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc

    @app.get("/api/system/wifi")
    async def wifi_status(request: Request) -> dict[str, object]:
        require_local_setup(request)
        return onboarding.wifi_status()

    @app.post("/api/system/wifi/refresh")
    async def wifi_refresh(request: Request) -> dict[str, object]:
        require_local_setup(request)
        try:
            onboarding.refresh_wifi()
        except RuntimeError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        return {
            "accepted": True,
            "message": "WiFi rescan scheduled; the setup hotspot will briefly restart",
        }

    @app.post("/api/system/wifi/hotspot")
    async def wifi_hotspot(request: Request) -> dict[str, object]:
        require_local_setup(request)
        try:
            state = onboarding.use_hotspot()
        except RuntimeError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        return {
            "accepted": True,
            "network_mode": state.network_mode,
            "message": "USA setup hotspot is active",
        }

    @app.post("/api/onboarding/offline")
    async def onboarding_offline(request: Request) -> dict[str, object]:
        require_local_setup(request)
        onboarding.choose_offline()
        return onboarding.public_status(prop_configured=False)

    @app.post("/api/onboarding/wifi")
    async def onboarding_wifi(
        setup: WifiConnectRequest, request: Request
    ) -> dict[str, object]:
        require_local_setup(request)
        try:
            onboarding.connect_wifi(setup.ssid, setup.password.get_secret_value())
        except RuntimeError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        return onboarding.public_status(prop_configured=False)

    @app.post("/api/onboarding/disclaimer")
    async def onboarding_disclaimer(
        setup: DisclaimerRequest, request: Request
    ) -> dict[str, object]:
        require_local_setup(request)
        if not setup.accepted:
            raise HTTPException(status_code=400, detail="Acceptance is required")
        onboarding.accept_disclaimer()
        return onboarding.public_status(
            prop_configured=operation_store.load().device_configured
        )

    @app.get("/api/system/ssh")
    async def ssh_status(request: Request) -> dict[str, object]:
        require_local_setup(request)
        return onboarding.ssh_status()

    @app.post("/api/system/ssh/enable")
    async def ssh_enable(
        setup: SshEnableRequest, request: Request
    ) -> dict[str, object]:
        require_local_setup(request)
        try:
            return onboarding.enable_ssh(
                setup.password.get_secret_value(), persistent=setup.persistent
            )
        except RuntimeError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc

    @app.post("/api/system/ssh/disable")
    async def ssh_disable(request: Request) -> dict[str, object]:
        require_local_setup(request)
        try:
            return onboarding.disable_ssh()
        except RuntimeError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc

    @app.post("/api/system/service/restart")
    async def restart_service(request: Request) -> dict[str, object]:
        require_local_setup(request)
        try:
            onboarding.system_action("service-restart")
        except RuntimeError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        return {"accepted": True, "message": "USA service restart scheduled"}

    @app.post("/api/system/reboot")
    async def reboot_controller(request: Request) -> dict[str, object]:
        require_local_setup(request)
        try:
            onboarding.system_action("reboot")
        except RuntimeError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        return {"accepted": True, "message": "Raspberry Pi reboot scheduled"}

    @app.post("/api/system/shutdown")
    async def shutdown_controller(request: Request) -> dict[str, object]:
        require_local_setup(request)
        try:
            onboarding.system_action("shutdown")
        except RuntimeError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        return {"accepted": True, "message": "Raspberry Pi shutdown scheduled"}

    official_stable_manifest_url = (
        "https://raw.githubusercontent.com/TheDadTech/UltraSkellyAdvanced/"
        "main/releases/stable/latest.json"
    )
    official_beta_manifest_url = (
        "https://raw.githubusercontent.com/TheDadTech/UltraSkellyAdvanced/"
        "main/releases/testing/latest.json"
    )
    update_channel_path = app_settings.data_dir / "update-channel.json"

    def load_update_channel() -> str:
        try:
            payload = json.loads(update_channel_path.read_text("utf-8"))
        except (OSError, ValueError):
            return "stable"
        return "beta" if isinstance(payload, dict) and payload.get("channel") == "beta" else "stable"

    def save_update_channel(channel: str) -> str:
        normalized = "beta" if channel == "beta" else "stable"
        app_settings.data_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
        temporary = update_channel_path.with_suffix(".tmp")
        temporary.write_text(
            json.dumps({"channel": normalized}, separators=(",", ":")),
            encoding="utf-8",
        )
        os.chmod(temporary, 0o600)
        temporary.replace(update_channel_path)
        os.chmod(update_channel_path, 0o600)
        return normalized

    def manifest_url_for_channel(channel: str) -> str | None:
        if channel == "beta":
            return official_beta_manifest_url
        return app_settings.update_manifest_url

    def version_key(value: str) -> tuple[int, int, int, int, int]:
        match = re.fullmatch(
            r"(\d+)\.(\d+)\.(\d+)(?:[-.]?(?:beta|b|rc|dev)(\d*)?)?(?:\+.*)?",
            value.strip(),
            flags=re.IGNORECASE,
        )
        if not match:
            numbers = [int(number) for number in re.findall(r"\d+", value)[:3]]
            numbers.extend([0] * (3 - len(numbers)))
            return (*numbers[:3], 1, 0)
        major, minor, patch = (int(match.group(index)) for index in range(1, 4))
        prerelease_number = int(match.group(4) or 0)
        is_final = 0 if re.search(r"(?:beta|b|rc|dev)", value, flags=re.IGNORECASE) else 1
        return (major, minor, patch, is_final, prerelease_number)

    def is_prerelease(value: str) -> bool:
        return bool(re.search(r"(?:beta|b|rc|dev)", value, flags=re.IGNORECASE))

    def planned_stable_transition() -> str | None:
        # Explicit build metadata, not the selected feed or a broad downgrade
        # flag. Retained by the delivery candidate; cleared in stable packaging.
        return __stable_transition_target__ if __release_channel__ == "beta" else None

    def running_beta_build() -> bool:
        return __release_channel__ == "beta" or is_prerelease(__version__)

    connectivity_path = app_settings.data_dir / "update-connectivity.json"
    try:
        update_connectivity = json.loads(connectivity_path.read_text())
        if not isinstance(update_connectivity, dict):
            update_connectivity = {}
    except (OSError, ValueError):
        update_connectivity = {}

    def record_connectivity(channel: str, version: str | None = None, error: str | None = None):
        update_connectivity.update(reachable=error is None, error=error)
        if version:
            update_connectivity[channel] = version
            update_connectivity["last_success"] = datetime.now(UTC).isoformat()
        try:
            connectivity_path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            temporary = connectivity_path.with_suffix(".tmp")
            temporary.write_text(json.dumps(update_connectivity))
            temporary.chmod(0o600)
            temporary.replace(connectivity_path)
        except OSError:
            pass  # Connectivity display remains usable if persistence is unavailable.

    def update_status_payload(
        *,
        latest_version: str | None = None,
        download_url: str | None = None,
        release_notes_url: str | None = None,
        installable: bool = False,
        message: str | None = None,
    ) -> dict[str, object]:
        channel = load_update_channel()
        manifest_url = manifest_url_for_channel(channel)
        available = bool(
            latest_version
            and version_key(latest_version) > version_key(__version__)
        )
        return {
            "connectivity": dict(update_connectivity),
            "current_version": __version__,
            "channel": channel,
            "beta_enabled": channel == "beta",
            "running_beta": running_beta_build(),
            "channel_configured": bool(manifest_url),
            "update_available": available,
            "latest_version": latest_version,
            "download_url": download_url if available else None,
            "release_notes_url": release_notes_url,
            "installable": bool(available and installable),
            "installation": updates.status(),
            "rollback": updates.rollback_status(current_version=__version__),
            "return_to_stable_available": running_beta_build(),
            "message": message
            or (
                f"USA {channel} release channel ready. Check for updates when this Pi is online."
                if manifest_url
                else "No release channel is configured yet; install signed release packages manually."
            ),
        }

    @app.get("/api/update/status")
    async def update_status() -> dict[str, object]:
        return update_status_payload()

    async def read_update_manifest(
        channel: str | None = None,
        *,
        official_stable: bool = False,
    ) -> dict[str, object]:
        selected_channel = channel or load_update_channel()
        manifest_url = (
            official_stable_manifest_url
            if official_stable and selected_channel == "stable"
            else manifest_url_for_channel(selected_channel)
        )
        if not manifest_url:
            raise HTTPException(status_code=409, detail="No USA release channel is configured")
        separator = "&" if "?" in manifest_url else "?"
        request_url = f"{manifest_url}{separator}usa_cache_bust={time.time_ns()}"
        try:
            async with httpx.AsyncClient(timeout=12, follow_redirects=True) as client:
                response = await client.get(request_url)
                response.raise_for_status()
                manifest = response.json()
        except (httpx.HTTPError, ValueError) as exc:
            record_connectivity(selected_channel, error="Cannot reach the release service. Check Internet access, DNS and controller time; try again later.")
            raise HTTPException(
                status_code=503,
                detail="The Pi could not read the configured USA release channel",
            ) from exc
        if not isinstance(manifest, dict) or not isinstance(manifest.get("version"), str):
            record_connectivity(selected_channel, error="Release service returned an invalid manifest; try again later.")
            raise HTTPException(status_code=502, detail="The update manifest is invalid")
        record_connectivity(selected_channel, version=manifest["version"])
        return manifest

    @app.post("/api/update/check")
    async def check_for_update() -> dict[str, object]:
        channel = load_update_channel()
        if not manifest_url_for_channel(channel):
            return update_status_payload()
        manifest = await read_update_manifest(channel)
        if channel == "beta":
            try:
                await read_update_manifest("stable")
            except HTTPException:
                pass
        latest = str(manifest.get("version", "")).strip()
        if not latest:
            raise HTTPException(status_code=502, detail="The update manifest has no version")
        payload = update_status_payload(
            latest_version=latest,
            download_url=str(manifest.get("download_url") or "").strip() or None,
            release_notes_url=(
                str(manifest.get("release_notes_url") or "").strip() or None
            ),
            installable=bool(manifest.get("package_url") and manifest.get("sha256")),
        )
        if payload["update_available"]:
            payload["message"] = f"USA {latest} is available."
        else:
            payload["message"] = "This Pi is running the latest published version."
        return payload

    maintenance_lock = asyncio.Lock()
    backups = BackupManager(app_settings.data_dir)

    def maintenance_access(request: Request, *, idle: bool = False):
        if idle and speaker_repair_lock.locked():
            raise HTTPException(status_code=409, detail="Wait for speaker repair to finish")
        require_local_setup(request)
        origin = request.headers.get("origin")
        if (origin and origin != str(request.base_url).rstrip("/")) or request.headers.get("sec-fetch-site") == "cross-site":
            raise HTTPException(status_code=403, detail="Cross-origin maintenance access denied")
        if idle and (tts_generation_lock.locked() or pi_media._upload_lock.locked()):
            raise HTTPException(status_code=409, detail="Wait for current media transfers or generation to finish")
        if idle and (operation_state.get("active_mode") not in {None, "standby"} or controller.snapshot().mode == Mode.SHOW_LOCKED):
            raise HTTPException(status_code=409, detail="Stop the current operation before restoring or installing")
        if maintenance_lock.locked():
            raise HTTPException(status_code=409, detail="Another maintenance operation is running")

    async def bounded_upload(request: Request, limit: int, destination: Path):
        received = 0
        with destination.open("wb") as stream:
            destination.chmod(0o600)
            async for chunk in request.stream():
                received += len(chunk)
                if received > limit:
                    raise HTTPException(status_code=413, detail="Upload exceeds the size limit")
                stream.write(chunk)
        if not received:
            raise HTTPException(status_code=422, detail="Select a nonempty file")

    @app.get("/api/backup/inventory")
    async def backup_inventory(request: Request, media: bool = False, generated: bool | None = None):
        maintenance_access(request)
        try:
            return backups.inventory(media, generated)
        except BackupError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from None

    @app.get("/api/backup/recoveries")
    async def backup_recoveries(request: Request):
        maintenance_access(request)
        directory = app_settings.data_dir / "backups"
        if directory.is_symlink():
            raise HTTPException(status_code=422, detail="Recovery directory must not be linked")
        files = sorted((p for p in directory.glob("recovery-*.usabackup") if p.is_file() and not p.is_symlink()), key=lambda p: p.stat().st_mtime, reverse=True)
        return {"files": [{"name": p.name, "bytes": p.stat().st_size} for p in files[:20]]}

    @app.get("/api/backup/recovery/{name}")
    async def backup_recovery(request: Request, name: str):
        maintenance_access(request)
        if not re.fullmatch(r"recovery-[0-9a-f]{24}\.usabackup", name):
            raise HTTPException(status_code=404, detail="Recovery copy not found")
        path = app_settings.data_dir / "backups" / name
        if path.is_symlink() or path.parent.is_symlink() or not path.is_file():
            raise HTTPException(status_code=404, detail="Recovery copy not found")
        return FileResponse(path, filename=name, media_type="application/octet-stream", headers={"Cache-Control": "no-store"})

    def backup_password(request: Request) -> str:
        encoded = request.headers.get("x-backup-password-encoded")
        if encoded is None:
            return request.headers.get("x-backup-password", "")
        if len(encoded) > 2048:
            raise BackupError("Backup password is too long")
        try:
            return base64.b64decode(encoded, validate=True).decode("utf-8")
        except (ValueError, UnicodeError):
            raise BackupError("Invalid backup password encoding") from None

    def effective_backup_settings():
        credentials = credential_store.load()
        overrides = {
            "operation-settings.json": operation_store.load().model_dump_json().encode(),
            "provider-settings.json": provider_store.load().model_dump_json().encode(),
            "credentials.json": json.dumps({"speaker_pin": effective_speaker_pin(), "groq_api_key": credentials.groq_api_key.get_secret_value() if credentials.groq_api_key else "", "elevenlabs_api_key": credentials.api_key.get_secret_value() if credentials.api_key else ""}).encode(),
        }
        return overrides

    @app.post("/api/backup/download")
    async def backup_download(request: Request, media: bool = False, generated: bool | None = None):
        maintenance_access(request)
        async with maintenance_lock:
            try:
                overrides = effective_backup_settings()
                payload = await asyncio.to_thread(backups.create, backup_password(request), media, overrides, generated)
                return Response(payload, media_type="application/octet-stream", headers={"Content-Disposition": 'attachment; filename="usa-backup.usabackup"', "Cache-Control": "no-store"})
            except (BackupError, OSError):
                raise HTTPException(status_code=422, detail="Could not create backup. Check password length, size and storage.") from None

    @app.post("/api/backup/inspect")
    @app.post("/api/backup/restore")
    async def backup_restore(request: Request):
        restore = request.url.path.endswith("/restore")
        maintenance_access(request, idle=restore)
        async with maintenance_lock:
            try:
                with tempfile.TemporaryDirectory(prefix="usa-backup-") as directory:
                    upload = Path(directory) / "backup"
                    await bounded_upload(request, backups.MAX_BYTES, upload)
                    password = backup_password(request)
                    files = await asyncio.to_thread(backups.inspect, upload.read_bytes(), password)
                    if not restore:
                        return {"files": sorted(files), "bytes": sum(map(len, files.values())), "message": "Validated. Restore replaces the listed files. Existing different audio files are never overwritten."}
                    if request.headers.get("x-restore-confirm") != "replace":
                        raise HTTPException(status_code=409, detail="Review and confirm restore first")
                    recovery = await asyncio.to_thread(backups.restore, files, password, effective_backup_settings())
                    return {"message": "Backup restored. Restart USA to apply settings. Pair speakers and reconnect WiFi on a replacement controller.", "recovery": recovery}
            except BackupError as exc:
                raise HTTPException(status_code=422, detail=str(exc)) from None
            except OSError:
                raise HTTPException(status_code=422, detail="Backup storage operation failed") from None

    @app.post("/api/update/manual/verify")
    async def verify_manual_update(request: Request):
        maintenance_access(request)
        version = request.headers.get("x-usa-version", "")
        if len(version) > 80 or not re.fullmatch(r"\d{1,6}\.\d{1,6}\.\d{1,6}(?:[-+][A-Za-z0-9.-]{1,40})?", version):
            raise HTTPException(status_code=422, detail="Enter a valid release version")
        if version_key(version) <= version_key(__version__):
            raise HTTPException(status_code=409, detail="Manual updates must be newer than this installation. Use Roll back for recovery.")
        if is_prerelease(version) and load_update_channel() != "beta":
            raise HTTPException(status_code=409, detail="Enable Beta releases before uploading a beta package")
        async with maintenance_lock:
            try:
                with tempfile.TemporaryDirectory(prefix="usa-update-") as directory:
                    archive = Path(directory) / "release.zip"
                    await bounded_upload(request, updates.MAX_DOWNLOAD_BYTES, archive)
                    verified = await asyncio.to_thread(updates.verify_manual, archive, version, request.headers.get("x-usa-sha256", ""))
                    verified["installable"] = not app_settings.simulation
                    if app_settings.simulation:
                        verified["message"] += " Installation is disabled in simulation."
                    return verified
            except (UpdateError, ValueError, OSError, zipfile.BadZipFile):
                raise HTTPException(status_code=422, detail="ZIP verification failed. Check version, published checksum, package contents and storage.") from None

    @app.post("/api/update/manual/install")
    async def install_manual_update(request: Request):
        maintenance_access(request, idle=True)
        async with maintenance_lock:
            try:
                if int(request.headers.get("content-length", "0")) > 1024:
                    raise HTTPException(status_code=413, detail="Request is too large")
                body = await request.json()
                if not isinstance(body, dict):
                    raise ValueError()
                token = body.get("token", "")
                if not isinstance(token, str) or len(token) > 100:
                    raise ValueError()
                if app_settings.simulation:
                    raise HTTPException(status_code=409, detail="Installation is disabled in simulation. The package can be verified here.")
                return await asyncio.to_thread(updates.install_manual, token, current_version=__version__)
            except (UpdateError, ValueError) as exc:
                raise HTTPException(status_code=422, detail="Manual install could not start; verify the package again or check System Health") from None

    @app.get("/api/update/install-status")
    async def update_install_status() -> dict[str, object]:
        return updates.status()

    @app.post("/api/update/install")
    async def install_update(request: Request) -> dict[str, object]:
        require_local_setup(request)
        manifest = await read_update_manifest()
        latest = str(manifest.get("version") or "").strip()
        availability = update_status_payload(latest_version=latest)
        if not availability["update_available"]:
            raise HTTPException(status_code=409, detail="This Pi is already up to date")
        try:
            return await updates.stage_and_start(manifest, current_version=__version__)
        except UpdateError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    @app.post("/api/update/rollback")
    async def rollback_update(request: Request) -> dict[str, object]:
        require_local_setup(request)
        try:
            return updates.start_rollback(current_version=__version__)
        except UpdateError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    @app.post("/api/update/channel")
    async def set_update_channel(
        setup: UpdateChannelRequest, request: Request
    ) -> dict[str, object]:
        require_local_setup(request)
        if setup.channel == "beta" and not setup.acknowledged:
            raise HTTPException(
                status_code=422,
                detail="Beta releases require explicit acknowledgement",
            )
        save_update_channel(setup.channel)
        return update_status_payload(
            message=(
                "Beta releases enabled. Check for updates to see test builds."
                if setup.channel == "beta"
                else "Stable releases selected."
            )
        )

    @app.post("/api/update/return-stable")
    async def return_to_stable(request: Request) -> dict[str, object]:
        maintenance_access(request, idle=True)
        if not running_beta_build():
            raise HTTPException(
                status_code=409,
                detail="This Pi is already running a stable release",
            )
        manifest = await read_update_manifest("stable", official_stable=True)
        stable_version = str(manifest.get("version") or "").strip()
        if not stable_version:
            raise HTTPException(status_code=502, detail="The stable manifest has no version")
        if planned_stable_transition():
            expected_package = "https://github.com/TheDadTech/UltraSkellyAdvanced/releases/download/v0.28.0/UltraSkellyAdvanced-0.28.0.zip"
            if planned_stable_transition() != "0.28.0" or stable_version != "0.28.0" or manifest.get("channel") != "stable":
                raise HTTPException(status_code=409, detail="The 0.28.0 stable transition is not available yet. Nothing was installed.")
            if manifest.get("package_url") != expected_package:
                raise HTTPException(status_code=502, detail="The stable transition requires the official 0.28.0 release package")
        if is_prerelease(stable_version):
            raise HTTPException(status_code=502, detail="The official stable manifest must identify a stable release")
        if not manifest.get("package_url") or not manifest.get("sha256"):
            raise HTTPException(
                status_code=502,
                detail="The stable release is not installable",
            )
        previous_channel = load_update_channel()
        save_update_channel("stable")
        try:
            return await updates.stage_and_start(
                manifest,
                current_version=__version__,
            )
        except UpdateError as exc:
            save_update_channel(previous_channel)
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    @app.get("/api/status")
    async def get_status() -> dict[str, object]:
        return state_response()

    def require_local_operator(request: Request) -> None:
        require_local_setup(request)
        if request.headers.get("X-USA-Interactive-Auth") != "1":
            raise HTTPException(status_code=403, detail="Use the USA operator interface")
        origin = request.headers.get("origin")
        if origin and origin.rstrip("/") != str(request.base_url).rstrip("/"):
            raise HTTPException(status_code=403, detail="Cross-origin changes are not allowed")

    @app.post("/api/fpp/resolve")
    async def resolve_fpp(request: Request):
        require_local_operator(request)
        body = await request.json()
        host = body.get("host", "") if isinstance(body, dict) else ""
        if not isinstance(host, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.-]{0,252}", host):
            raise HTTPException(422, "Enter an FPP IP address or hostname without a URL or port")
        import socket
        try:
            answers = await asyncio.wait_for(asyncio.to_thread(socket.getaddrinfo, host, None, socket.AF_INET, socket.SOCK_DGRAM), timeout=4)
            addresses = sorted({str(ipaddress.IPv4Address(a[4][0])) for a in answers})
            addresses = [a for a in addresses if ipaddress.IPv4Address(a).is_private and not ipaddress.IPv4Address(a).is_loopback and not ipaddress.IPv4Address(a).is_unspecified and not ipaddress.IPv4Address(a).is_multicast]
            if len(addresses) != 1:
                raise ValueError()
            return {"address": addresses[0]}
        except (OSError, ValueError, asyncio.TimeoutError):
            raise HTTPException(422, "Could not resolve one local FPP IPv4 address; enter its IP address") from None

    @app.get("/api/fpp/discover")
    async def discover_fpp(request: Request):
        require_local_operator(request)
        async with fpp_config_lock:
            temporary = None
            listener = fpp_listener
            try:
                if listener is None or listener.transport is None:
                    temporary = MultiSyncListener(MediaTimeline(app_settings.data_dir / "media", "127.0.0.1"))
                    listener = temporary
                    await listener.start()
                return {"players": await listener.discover()}
            except (OSError, RuntimeError) as exc:
                raise HTTPException(503, "FPP discovery unavailable; enter the address manually") from exc
            finally:
                if temporary:
                    temporary.close()

    @app.get("/api/fpp/settings")
    async def get_fpp_settings(request: Request) -> dict[str, object]:
        require_local_setup(request)
        return fpp_settings.model_dump(mode="json")

    @app.post("/api/fpp/settings")
    async def set_fpp_settings(settings: FppSettings, request: Request) -> dict[str, object]:
        nonlocal fpp_settings
        require_local_operator(request)
        if settings.enabled and not settings.play_audio and operation_store.load().hardware_profile != 'dac':
            raise HTTPException(422, "Silent stock FPP singing failed hardware validation. Enable audible playback for stock Skelly.")
        async with fpp_config_lock:
            reconfigure = settings.model_dump(exclude={'override_ai'}) != fpp_settings.model_dump(exclude={'override_ai'})
            fpp_store.save(settings)
            fpp_settings = settings
            if reconfigure:
                await configure_fpp()
            return fpp_settings.model_dump(mode="json")

    @app.get("/api/fpp/status")
    async def get_fpp_status() -> dict[str, object]:
        return fpp_sync_status()

    async def sequence_body(request: Request):
        raw = bytearray()
        async for chunk in request.stream():
            raw.extend(chunk)
            if len(raw) > 65536:
                raise ValueError("Sequence settings request is too large")
        try:
            result = json.loads(raw)
        except (ValueError, UnicodeError) as exc:
            raise ValueError("Invalid sequence settings JSON") from exc
        if not isinstance(result, dict):
            raise ValueError("Sequence settings must be an object")
        return result

    def sequence_change_allowed():
        if sequence_import_lock.locked():
            raise HTTPException(409, "Another sequence import or preparation is already running")

    @app.get("/api/fpp/sequences")
    async def list_fpp_sequences(request: Request):
        require_local_setup(request)
        if not fpp_settings.master_ip:
            raise HTTPException(422, "Set the Main FPP address first")
        try:
            async with httpx.AsyncClient(timeout=15, follow_redirects=False) as client:
                async with client.stream('GET', f"http://{fpp_settings.master_ip}/api/files/sequences?nameOnly=1") as response:
                    response.raise_for_status()
                    raw = bytearray()
                    async with asyncio.timeout(20):
                        async for chunk in response.aiter_bytes():
                            raw.extend(chunk)
                            if len(raw) > 1024 * 1024:
                                raise ValueError("FPP sequence list exceeds its supported size")
                    data = json.loads(raw)
            if not isinstance(data, list):
                raise ValueError("FPP did not return a sequence list")
            return {"files": [n for n in data if isinstance(n, str) and n.lower().endswith('.fseq') and '/' not in n and chr(92) not in n]}
        except (httpx.HTTPError, ValueError, TimeoutError) as exc:
            raise HTTPException(422, "Unable to list sequences from Main FPP") from exc

    @app.post("/api/fpp/sequence/import")
    async def import_fpp_sequence(request: Request, filename: str | None = None):
        require_local_operator(request)
        sequence_change_allowed()
        async with sequence_import_lock:
            try:
                if filename is None:
                    async with asyncio.timeout(120):
                        return await sequence_library.receive(request.stream())
                sequence_basename(filename)
                if not filename.lower().endswith('.fseq') or not fpp_settings.master_ip:
                    raise ValueError("Choose an FSEQ from the configured Main FPP")
                from urllib.parse import quote
                async with httpx.AsyncClient(timeout=120, follow_redirects=False) as client:
                    async with client.stream('GET', f"http://{fpp_settings.master_ip}/api/file/sequences/{quote(filename, safe='')}") as response:
                        response.raise_for_status()
                        async with asyncio.timeout(120):
                            return await sequence_library.receive(response.aiter_bytes())
            except (ValueError, httpx.HTTPError, TimeoutError, OSError) as exc:
                raise HTTPException(422, str(exc) or "Sequence import timed out or storage is unavailable") from exc

    @app.get("/api/fpp/sequence/links")
    async def sequence_links(request: Request):
        require_local_setup(request)
        try:
            return sequence_library.mapping()
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc

    @app.post("/api/fpp/sequence/prepare")
    async def prepare_fpp_sequence(request: Request):
        require_local_operator(request)
        sequence_change_allowed()
        async with sequence_import_lock:
            temporary = None
            try:
                body = await sequence_body(request)
                if fpp_sync_status().get('playing'):
                    raise ValueError('Stop FPP playback before preparing a different singing part')
                info = sequence_library.load(body.get('id', ''))
                media = sequence_basename(body.get('media_name', ''))
                if Path(media).suffix.lower() not in {'.mp3', '.wav', '.ogg', '.flac', '.m4a', '.aac'}:
                    raise ValueError("Enter the audio filename played by FPP, including its extension")
                track = body.get('track', '')
                offset = body.get('offset_ms', 0)
                if not isinstance(track, str) or not any(t['name'] == track for t in info['tracks']):
                    raise ValueError("Choose one of the available phoneme tracks")
                if type(offset) is not int or not -5000 <= offset <= 5000:
                    raise ValueError("Timing adjustment must be between -5000 and 5000 ms")
                import hashlib
                identity = json.dumps({'version': 1, 'info': info, 'track': track, 'offset': offset}, sort_keys=True)
                name = 'fseq-' + hashlib.sha256(identity.encode()).hexdigest()[:32] + '.wav'
                from .fseq_worker import run_worker
                created = False
                try:
                    pi_media.path_for(name)
                except PiMediaError:
                    space = pi_media.status()
                    output_bytes = round(info['duration_ms'] * 44.1) + 44
                    if output_bytes > space['quota_remaining_bytes'] or output_bytes * 2 > space['safe_upload_bytes']:
                        raise ValueError("Not enough Pi Media space to prepare this track")
                    temporary = sequence_library.root / (name + '.tmp')
                    await run_worker('render', str(sequence_library.info_path(body['id'])), track, str(offset), str(temporary))
                    async def chunks():
                        with temporary.open('rb') as source:
                            while chunk := source.read(65536):
                                yield chunk
                    await pi_media.add_stream(name, chunks(), display_name=(Path(media).stem + ' — ' + track)[:120])
                    created = True
                try:
                    if fpp_sync_status().get('playing'):
                        raise ValueError("FPP started during preparation; stop it and prepare again")
                    sequence_library.link(media, name, track)
                except BaseException:
                    if created:
                        pi_media.delete(name)
                    raise
                return {"media_name": media, "track": track, "file": name, "offset_ms": offset}
            except (ValueError, PiMediaError, OSError, TimeoutError) as exc:
                raise HTTPException(422, str(exc) or "Sequence processing timed out or storage is unavailable") from exc
            finally:
                if temporary is not None:
                    temporary.unlink(missing_ok=True)

    @app.post("/api/fpp/sequence/source")
    async def choose_fpp_source(request: Request):
        require_local_operator(request)
        sequence_change_allowed()
        async with sequence_import_lock:
            try:
                body = await sequence_body(request)
                if fpp_sync_status().get('playing'):
                    raise ValueError("Stop FPP before changing the singing source")
                media = sequence_basename(body.get('media_name', ''))
                mapping = sequence_library.mapping()
                previous = mapping.get(media)
                if not previous:
                    raise ValueError("Prepare a singing track for this song first")
                if body.get('source') == 'sequence':
                    name = previous.get('sequence_file') or previous['file']
                    entry = pi_media.get(name)
                    if not entry.get('generated_fseq'):
                        raise ValueError("The original sequence track is unavailable; prepare it again")
                    mapping[media] = {'file': name, 'track': previous.get('sequence_track') or previous['track'], 'source': 'sequence'}
                elif body.get('source') == 'audio':
                    name = sequence_basename(body.get('file', ''))
                    entry = pi_media.get(name)
                    if entry.get('generated_fseq') or not entry.get('enabled', True):
                        raise ValueError("Choose an enabled vocal recording from Pi Media")
                    mapping[media] = {'file': name, 'track': entry.get('display_name') or name, 'source': 'audio', 'sequence_file': previous.get('sequence_file') or previous['file'], 'sequence_track': previous.get('sequence_track') or previous['track']}
                else:
                    raise ValueError("Choose a recording or the sequence track")
                sequence_library.save_mapping(mapping)
                return mapping[media]
            except (ValueError, PiMediaError, OSError) as exc:
                raise HTTPException(422, str(exc)) from exc

    @app.post("/api/fpp/sequence/unlink")
    async def unlink_fpp_sequence(request: Request):
        require_local_operator(request)
        sequence_change_allowed()
        async with sequence_import_lock:
            try:
                body = await sequence_body(request)
                if fpp_sync_status().get('playing'):
                    raise ValueError("Stop FPP before changing the singing source")
                media = sequence_basename(body.get('media_name', ''))
                sequence_library.unlink(media)
                return {"media_name": media, "source": "audio"}
            except (ValueError, AttributeError, OSError) as exc:
                raise HTTPException(422, str(exc)) from exc

    @app.get("/api/config/public")
    async def public_config() -> dict[str, object]:
        result = app_settings.public_dict()
        credential_status = credential_store.status()
        result["elevenlabs_configured"] = credential_status.key_configured
        result["elevenlabs_key_configured"] = credential_status.key_configured
        result["groq_key_configured"] = credential_store.groq_status().key_configured
        result["providers"] = provider_store.load().model_dump()
        return result

    @app.get("/api/providers/status")
    async def provider_status() -> dict[str, object]:
        settings = provider_store.load()
        return {
            "settings": settings.model_dump(),
            "groq": credential_store.groq_status().to_dict(),
            "elevenlabs": credential_store.status().to_dict(),
            "local_voice": local_speech.status(),
            "local_voices": [
                "en-us+m1",
                "en-us+m2",
                "en-us+m3",
                "en-us+m4",
                "en-us+m5",
                "en-us+m6",
                "en-us+m7",
                "en-us+croak",
                "en-us+whisper",
                "en-gb+m3",
            ],
            "groq_voices": ["troy", "daniel", "austin", "hannah", "diana", "autumn"],
            "cloud_usage_warning": (
                "Cloud voice previews and spoken responses may consume provider quota."
            ),
        }

    @app.post("/api/providers/settings")
    async def save_provider_settings(
        setup: ProviderSettings,
    ) -> dict[str, object]:
        saved = provider_store.save(setup)
        apply_local_voice_settings(saved)
        # Provider changes are hot-applied and must never change physical audio
        # routing or Skelly speaker policy. Re-assert the current output/jaw
        # mirror configuration without reconnecting or restarting either audio session.
        apply_audio_output_settings()
        return saved.model_dump()

    @app.get("/api/operation/status")
    async def operation_status() -> dict[str, object]:
        return {
            **operation_state,
            "settings": operation_store.load().model_dump(),
        }

    @app.post("/api/operation/settings")
    async def save_operation_settings(
        setup: OperationSettings,
    ) -> dict[str, object]:
        previous = operation_store.load()
        # The restore volume is internal state; older/newer UIs may omit it.
        # Preserve the server-side value unless this request explicitly carries
        # a different value.
        if setup.skelly_speaker_restore_volume == OperationSettings().skelly_speaker_restore_volume:
            setup = setup.model_copy(
                update={"skelly_speaker_restore_volume": previous.skelly_speaker_restore_volume}
            )
        saved = operation_store.save(setup)
        external_audio.set_saved_target(
            saved.external_bluetooth_address,
            saved.external_bluetooth_name,
        )
        sensors.voice_threshold_dbfs = listening_sensitivity_to_dbfs(
            saved.listening_sensitivity
        )
        saved = await apply_skelly_speaker_policy(saved, previous=previous)
        apply_audio_output_settings()
        return saved.model_dump()

    @app.post("/api/operation/start")
    async def start_operation(request: OperationStartRequest) -> dict[str, object]:
        require_manual_hardware_access()
        if speaker_repair_lock.locked():
            raise HTTPException(status_code=409, detail="Wait for speaker repair to finish")
        return await start_operation_mode(request.mode)

    @app.post("/api/operation/stop")
    async def stop_operation() -> dict[str, object]:
        return await stop_operation_mode()

    @app.post("/api/setup/forget-skelly")
    async def forget_skelly() -> dict[str, object]:
        """Release this prop and remove its saved control and speaker bindings."""

        async with operation_lock:
            warnings: list[str] = []
            steps = ["Visitor interaction stopped"]
            await _cancel_operator_gesture()
            await perception.stop()
            try:
                if hardware.snapshot().connected:
                    await hardware.arm_movement(False)
            except HardwareUnavailable:
                pass
            await dac.release()
            steps.append("Motor outputs released")

            forget_audio = getattr(classic_audio, "forget", None)
            try:
                if forget_audio is not None:
                    await forget_audio()
                else:
                    await classic_audio.disconnect()
                steps.append("Speaker disconnected and pairing removed")
            except ClassicAudioUnavailable as exc:
                clear_audio_target = getattr(classic_audio, "clear_saved_target", None)
                if clear_audio_target is not None:
                    clear_audio_target()
                warnings.append(str(exc))
                steps.append("Saved speaker target cleared")

            forget_hardware = getattr(hardware, "forget", None)
            if forget_hardware is not None:
                await forget_hardware()
            else:
                await hardware.disconnect()
            steps.append("Prop control disconnected and forgotten")

            settings = operation_store.load()
            operation_store.save(
                settings.model_copy(
                    update={
                        "auto_start": False,
                        "device_configured": False,
                        "control_address": None,
                        "speaker_address": None,
                    }
                )
            )
            try:
                await controller.set_idle()
            except InvalidTransition:
                pass
            operation_state.update(
                active_mode="standby",
                ready=False,
                steps=steps,
                last_error="; ".join(warnings) if warnings else None,
            )
            response = state_response()
            response["forgotten"] = True
            response["warnings"] = warnings
            return response

    @app.get("/api/setup/groq/status")
    async def groq_status() -> dict[str, object]:
        return credential_store.groq_status().to_dict()

    @app.post("/api/setup/groq")
    async def configure_groq(
        setup: GroqSetupRequest,
        request: Request,
    ) -> dict[str, object]:
        require_local_setup(request)
        try:
            await groq_credential_validator(setup.api_key)
            return credential_store.save_groq(setup.api_key).to_dict()
        except CredentialValidationError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        except CredentialStoreError as exc:
            raise HTTPException(status_code=500, detail=str(exc)) from exc

    @app.post("/api/voice/preview")
    async def preview_voice(setup: VoicePreviewRequest) -> dict[str, object]:
        require_manual_conversation_access()
        try:
            return await speak_selected(setup.text, allow_fallback=False)
        except SpeechUnavailable as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc

    @app.get("/api/setup/elevenlabs/status")
    async def elevenlabs_status() -> dict[str, object]:
        return credential_store.status().to_dict()

    @app.get("/api/providers/elevenlabs/account")
    async def elevenlabs_account() -> dict[str, object]:
        credentials = credential_store.load()
        cached = load_elevenlabs_cache()
        if credentials.api_key is None:
            return {**cached, "available": False, "cached": bool(cached.get("voices")), "error": "ElevenLabs key not saved"}
        try:
            payload = await fetch_elevenlabs_account(credentials.api_key)
            save_elevenlabs_cache(payload)
            return {**payload, "available": True, "cached": False}
        except CredentialValidationError as exc:
            return {**cached, "available": False, "cached": bool(cached.get("voices")), "error": str(exc)}

    @app.get("/api/providers/groq/quota")
    async def groq_quota() -> dict[str, object]:
        credentials = credential_store.load()
        if credentials.groq_api_key is None:
            return {"limit": None, "remaining": None, "remaining_percent": None, "available": False, "error": "Groq key not saved"}
        try:
            payload = await fetch_groq_quota(credentials.groq_api_key)
            return {**payload, "available": True}
        except CredentialValidationError as exc:
            return {"limit": None, "remaining": None, "remaining_percent": None, "available": False, "error": str(exc)}

    @app.post("/api/setup/elevenlabs")
    async def configure_elevenlabs(
        setup: ElevenLabsSetupRequest,
        request: Request,
    ) -> dict[str, object]:
        require_local_setup(request)
        try:
            await credential_validator(setup.api_key)
            saved = credential_store.save_elevenlabs(setup.api_key)
        except CredentialValidationError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        except CredentialStoreError as exc:
            raise HTTPException(status_code=500, detail=str(exc)) from exc
        return saved.to_dict()

    @app.post("/api/mode/idle")
    async def set_idle() -> dict[str, object]:
        try:
            await dac.release()
            await controller.set_idle()
            await hardware.stop()
        except InvalidTransition as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc
        return state_response()

    @app.post("/api/mode/interactive")
    async def set_interactive() -> dict[str, object]:
        try:
            await controller.set_interactive()
        except InvalidTransition as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc
        return state_response()

    @app.post("/api/show/start")
    async def begin_show(
        request: ShowRequest,
        x_skelly_token: str | None = Header(default=None),
    ) -> dict[str, object]:
        require_fpp_token(x_skelly_token)
        try:
            await dac.release()
            await hardware.stop()
            await controller.begin_show(request.name)
            operation_state.update(
                active_mode="show",
                ready=True,
                steps=["Local output released", "FPP/xLights has control"],
                last_error=None,
            )
        except InvalidTransition as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc
        return state_response()

    @app.post("/api/show/end")
    async def end_show(
        x_skelly_token: str | None = Header(default=None),
    ) -> dict[str, object]:
        require_fpp_token(x_skelly_token)
        await controller.end_show()
        operation_state.update(
            active_mode="standby",
            ready=False,
            steps=["Show ended", "Select an operating mode to resume"],
            last_error=None,
        )
        return state_response()

    @app.get("/api/system/health")
    async def system_health():
        disk = shutil.disk_usage(app_settings.data_dir if app_settings.data_dir.exists() else app_settings.data_dir.parent)
        checks = []
        def check(name, ok, detail, next_step):
            checks.append({"name": name, "ok": ok, "detail": detail, "next_step": next_step})
        check("Application", True, f"USA {__version__} is responding" + (" (simulation)" if app_settings.simulation else ""), "No action needed.")
        check("Storage", disk.free >= 10 * 1024**3, f"{disk.free / 1024**3:.1f} GiB available", "Free disk space or remove unneeded media if below the reserve.")
        media = pi_media.status()
        check("Pi Media", int(media["quota_remaining_bytes"]) > 0, f"{media['file_count']} clips; {int(media['usage_bytes']) / 1048576:.1f} MiB used", "Remove unused clips or increase Media limit if storage permits.")
        check("Release service", update_connectivity.get("reachable"), update_connectivity.get("error") or ("Release service was reachable at the last check." if update_connectivity.get("reachable") else "Use Check for updates to test connectivity."), "Check Internet access, DNS and controller time; retry Check for updates.")
        check("Skelly control", hardware.snapshot().connected, "Simulated connection" if app_settings.simulation else "Saved controller connection status", "Check prop power, proximity, and Setup → Skelly connections.")
        check("Skelly Speaker", bool(classic_audio.snapshot().connected and classic_audio.snapshot().sink_ready and classic_audio.snapshot().sink_id), "Saved speaker connection status", "Use Setup → Prepare and connect speaker; confirm Live Mode.")
        check("External audio", external_audio.snapshot().connected if operation_store.load().audio_output == "external_bluetooth" else None, "External speaker needed only when selected", "Confirm the selected audio output and external speaker pairing.")
        check("Offline speech", bool(shutil.which("espeak-ng")), "espeak-ng " + ("available" if shutil.which("espeak-ng") else "missing"), "Reinstall the USA package if offline speech is unavailable.")
        credentials = credential_store.load()
        check("Cloud configuration", None, f"Groq: {'configured' if credentials.groq_api_key else 'not configured'}; ElevenLabs: {'configured' if credentials.api_key else 'not configured'}", "Use Voice Tuning to configure a provider. This check does not spend credits.")
        return {"version": __version__, "simulation": app_settings.simulation, "checks": checks, "connectivity": dict(update_connectivity), "recent_error": operation_state.get("last_error")}

    @app.get("/api/diagnostics")
    async def diagnostics() -> dict[str, object]:
        if app_settings.simulation:
            return {"system": {"simulation": True}, "probes": {name: {"available": False, "ok": None, "detail": "Simulation; physical hardware not probed"} for name in ("bluetooth", "audio", "microphones", "camera", "network", "usa_service", "nginx")}}
        return await collect_diagnostics()

    @app.get("/api/sensors/status")
    async def sensor_status() -> dict[str, object]:
        return sensors.status()

    @app.get("/api/perception/status")
    async def perception_status() -> dict[str, object]:
        return perception.status()

    @app.get("/api/brain/status")
    async def brain_status() -> dict[str, object]:
        settings = provider_store.load()
        if settings.brain_provider == "groq":
            result = groq_brain.status(credential_store.load().groq_api_key)
        else:
            result = await brain.status()
            result["provider"] = "local"
        result["local_speech"] = local_speech.status()
        result["voice_provider"] = settings.voice_provider
        return result

    @app.get("/api/audio/output/status")
    async def audio_output_status() -> dict[str, object]:
        settings = operation_store.load()
        external = await external_audio.refresh()
        skelly = await classic_audio.refresh()
        apply_audio_output_settings()
        return {
            "selected": settings.audio_output,
            "route": audio_route_state(),
            "jaw_follow_speech": settings.jaw_follow_speech,
            "jaw_sync_offset_ms": settings.jaw_sync_offset_ms,
            "skelly": skelly.to_dict(),
            "external_bluetooth": external.to_dict(),
        }

    @app.post("/api/audio/external/scan")
    async def external_audio_scan() -> dict[str, object]:
        require_manual_hardware_access()
        try:
            devices = await external_audio.scan()
        except AudioOutputUnavailable as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        # Skelly's own Classic endpoint has dedicated pairing controls; omit it here.
        skelly_name_filter = app_settings.classic_audio_name.casefold()
        devices = [
            device for device in devices
            if skelly_name_filter not in str(device.get("name", "")).casefold()
        ]
        return {"devices": devices}

    @app.post("/api/audio/external/select")
    async def external_audio_select(setup: ExternalBluetoothSelectRequest) -> dict[str, object]:
        require_manual_hardware_access()
        try:
            snapshot = await external_audio.prepare(setup.address)
        except AudioOutputUnavailable as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        settings = operation_store.load()
        saved = operation_store.save(
            settings.model_copy(
                update={
                    "audio_output": "external_bluetooth",
                    "external_bluetooth_address": snapshot.address,
                    "external_bluetooth_name": snapshot.device_name,
                }
            )
        )
        external_audio.set_saved_target(snapshot.address, snapshot.device_name)
        if saved.jaw_follow_speech and saved.hardware_profile != "dac":
            try:
                await classic_audio.connect(route=False)
                remember_speaker_connection()
            except ClassicAudioUnavailable:
                pass
        saved = await apply_skelly_speaker_policy(saved, previous=settings)
        apply_audio_output_settings()
        return {
            "settings": saved.model_dump(),
            "external_bluetooth": snapshot.to_dict(),
        }

    @app.post("/api/audio/external/connect")
    async def external_audio_connect() -> dict[str, object]:
        require_manual_hardware_access()
        settings = operation_store.load()

        # Reconnect must work after a restart even when the in-memory target was
        # lost. First restore the persisted target. If older settings lost the
        # address but BlueZ still has exactly one paired non-Skelly speaker,
        # recover it automatically instead of forcing Scan + Pair again.
        if not external_audio.snapshot().address:
            if settings.external_bluetooth_address:
                external_audio.set_saved_target(
                    settings.external_bluetooth_address,
                    settings.external_bluetooth_name,
                )
            else:
                try:
                    paired = await external_audio.paired_devices()
                except AudioOutputUnavailable as exc:
                    raise HTTPException(status_code=503, detail=str(exc)) from exc
                skelly_name_filter = app_settings.classic_audio_name.casefold()
                candidates = [
                    device for device in paired
                    if skelly_name_filter not in str(device.get("name", "")).casefold()
                ]
                if len(candidates) == 1:
                    candidate = candidates[0]
                    address = str(candidate["address"])
                    name = str(candidate.get("name") or "External Bluetooth speaker")
                    external_audio.set_saved_target(address, name)
                    settings = operation_store.save(
                        settings.model_copy(
                            update={
                                "external_bluetooth_address": address,
                                "external_bluetooth_name": name,
                            }
                        )
                    )
                elif len(candidates) > 1:
                    raise HTTPException(
                        status_code=409,
                        detail="Multiple paired external speakers were found. Select the one you want once; Reconnect will remember it afterward.",
                    )
                else:
                    raise HTTPException(
                        status_code=503,
                        detail="No saved or paired external Bluetooth speaker was found. Pair a speaker once, then Reconnect will work without scanning.",
                    )

        try:
            snapshot = await external_audio.connect(route=True)
        except AudioOutputUnavailable as exc:
            await ensure_skelly_fallback_audio_ready(settings)
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        if settings.jaw_follow_speech and settings.hardware_profile != "dac":
            try:
                skelly = await classic_audio.refresh()
                if not skelly.connected or not skelly.sink_id:
                    await classic_audio.connect(route=False)
                    remember_speaker_connection()
            except ClassicAudioUnavailable:
                pass
        await restore_external_mute_policy(settings)
        apply_audio_output_settings()
        return snapshot.to_dict()

    @app.post("/api/audio/external/disconnect")
    async def external_audio_disconnect() -> dict[str, object]:
        require_manual_hardware_access()
        try:
            snapshot = await external_audio.disconnect()
        except AudioOutputUnavailable as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        apply_audio_output_settings()
        return snapshot.to_dict()

    @app.post("/api/audio/external/forget")
    async def external_audio_forget() -> dict[str, object]:
        require_manual_hardware_access()
        try:
            snapshot = await external_audio.forget()
        except AudioOutputUnavailable as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        settings = operation_store.load()
        saved = operation_store.save(
            settings.model_copy(
                update={
                    "audio_output": "skelly",
                    "external_bluetooth_address": None,
                    "external_bluetooth_name": None,
                }
            )
        )
        saved = await apply_skelly_speaker_policy(saved, previous=settings)
        apply_audio_output_settings()
        return {"settings": saved.model_dump(), "external_bluetooth": snapshot.to_dict()}

    @app.get("/api/system/network-info")
    async def network_info(request: Request):
        require_local_setup(request)
        if app_settings.simulation:
            return {"hostname":"usa-controller (simulated)","simulation":True,
                    "primary_interface":"eth0","selection":"simulated example","gateway":"192.0.2.1",
                    "interfaces":[{"name":"eth0","ip_addresses":["192.0.2.20"],"mac_address":"02:00:00:00:00:20","primary":True}]}
        from .network_info import collect_network_info
        return await collect_network_info(request.client.host if request.client else None)

    @app.get("/api/audio/speaker-management")
    async def speaker_management(request: Request):
        require_local_setup(request)
        snapshot = classic_audio.snapshot() if speaker_repair_lock.locked() else await classic_audio.refresh()
        return {"speaker": snapshot.to_dict(), "repair": dict(speaker_repair_state),
                "selected_output": operation_store.load().audio_output, "routing": audio_route_state()}

    @app.post("/api/audio/repair-speaker")
    async def repair_skelly_speaker(request: Request):
        maintenance_access(request, idle=True)
        require_manual_hardware_access()
        try:
            body = await request.json()
        except ValueError:
            raise HTTPException(status_code=422, detail="Invalid speaker repair confirmation") from None
        if not isinstance(body, dict) or body.get("confirm") != "repair-speaker":
            raise HTTPException(status_code=409, detail="Confirm that only the Skelly speaker pairing will be reset")
        if speaker_repair_lock.locked():
            raise HTTPException(status_code=409, detail="Speaker repair is already running")
        async with speaker_repair_lock:
            speaker_repair_state.update(state="repairing", message="Repairing only the Skelly speaker pairing…")
            settings = operation_store.load()
            forbidden = {address for address in (hardware.snapshot().address, settings.control_address) if address}
            try:
                snapshot = await asyncio.wait_for(classic_audio.repair(effective_speaker_pin(),
                    forbidden_addresses=forbidden, route=settings.audio_output == "skelly"), timeout=150)
                if not (snapshot.paired and snapshot.trusted and snapshot.connected and snapshot.sink_ready and snapshot.sink_id):
                    raise ClassicAudioUnavailable("Speaker audio route is not ready; refresh status and retry")
                remember_speaker_connection()
                apply_audio_output_settings()
                speaker_repair_state.update(state="succeeded", message="Speaker pairing repaired; audio sink is ready. Selected output preserved.")
                return {"speaker": snapshot.to_dict(), "repair": dict(speaker_repair_state),
                        "selected_output": settings.audio_output, "routing": audio_route_state()}
            except (TimeoutError, ClassicAudioUnavailable) as exc:
                message = str(exc) or "Speaker repair timed out. Keep the speaker in Live Mode and retry. BLE control was preserved."
                speaker_repair_state.update(state="failed", message=message)
                raise HTTPException(status_code=503, detail=message) from None
            except asyncio.CancelledError:
                speaker_repair_state.update(state="failed", message="Repair interrupted. Refresh status before retrying.")
                raise

    @app.get("/api/audio/status")
    async def classic_audio_status() -> dict[str, object]:
        return (classic_audio.snapshot() if speaker_repair_lock.locked() else await classic_audio.refresh()).to_dict()

    @app.post("/api/audio/connect")
    async def classic_audio_connect() -> dict[str, object]:
        require_manual_hardware_access()
        try:
            snapshot = await classic_audio.connect()
            remember_speaker_connection()
            return snapshot.to_dict()
        except ClassicAudioUnavailable as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc

    @app.get("/api/audio/speaker-pin")
    async def speaker_pin_status():
        return {"configured": credential_store.load().speaker_pin is not None}

    @app.post("/api/audio/speaker-pin")
    async def save_speaker_pin(request: Request):
        maintenance_access(request, idle=True)
        try:
            body = await request.json()
        except ValueError:
            raise HTTPException(status_code=422, detail="Enter a valid speaker pairing PIN") from None
        pin = body.get("pin") if isinstance(body, dict) else None
        if not isinstance(pin, str) or not (4 <= len(pin) <= 16 and pin.isascii() and pin.isdecimal()):
            raise HTTPException(status_code=422, detail="Use 4–16 digits for the speaker pairing PIN")
        try:
            credential_store.save_speaker_pin(pin)
        except CredentialStoreError:
            raise HTTPException(status_code=503, detail="Unable to save speaker pairing PIN") from None
        return {"configured": True}

    @app.post("/api/audio/prepare-connect")
    async def prepare_and_connect_classic_audio() -> dict[str, object]:
        """Enable Live Mode, pair when needed, then route the Classic speaker."""

        require_manual_hardware_access()
        try:
            # A single Live-Mode ON command is not reliable after a prop reset or
            # cold boot. A deliberate OFF -> ON edge wakes the BR/EDR audio radio
            # before BlueZ begins discovery/connection.
            await hardware.set_live_mode(False)
            await asyncio.sleep(0.8)
            await hardware.set_live_mode(True)
            await asyncio.sleep(1.5)
            prepare = getattr(classic_audio, "prepare", None)
            snapshot = (
                await prepare(effective_speaker_pin())
                if prepare is not None
                else await classic_audio.connect()
            )
            if snapshot.connected and not snapshot.sink_ready:
                # On a fresh Classic connection BlueZ can report connected
                # before WirePlumber publishes the A2DP sink.  Releasing the
                # prepare lock and beginning a second routing pass is the same
                # transition owners previously achieved with a second button
                # click, so keep it inside this one request.
                snapshot = await classic_audio.refresh()
                if not snapshot.sink_ready:
                    snapshot = await classic_audio.connect()
            remember_speaker_connection()
            return snapshot.to_dict()
        except (HardwareUnavailable, ClassicAudioUnavailable) as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc

    @app.post("/api/audio/disconnect")
    async def classic_audio_disconnect() -> dict[str, object]:
        require_manual_hardware_access()
        try:
            return (await classic_audio.disconnect()).to_dict()
        except ClassicAudioUnavailable as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc

    @app.post("/api/operator/speak")
    async def operator_speak(request: OperatorSpeakRequest) -> dict[str, object]:
        require_operator_mode()
        try:
            speech = await speak_selected(request.text)
        except SpeechUnavailable as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        return {
            "spoken_text": request.text,
            "spoken_response": request.text,
            "speech": speech,
        }

    @app.post("/api/operator/gesture")
    async def operator_gesture(
        request: OperatorGestureRequest,
    ) -> dict[str, object]:
        nonlocal operator_gesture_task
        require_operator_mode()
        settings = operation_store.load()
        if request.gesture != "laugh" and settings.hardware_profile != "dac":
            raise HTTPException(
                status_code=409,
                detail="This precise head gesture requires the Advanced DAC profile",
            )
        async with operator_gesture_lock:
            await _cancel_operator_gesture()
            task = asyncio.create_task(_perform_operator_gesture(request.gesture))
            operator_gesture_task = task
        try:
            return await task
        except (DacUnavailable, HardwareUnavailable, SpeechUnavailable) as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc
        finally:
            async with operator_gesture_lock:
                if operator_gesture_task is task:
                    operator_gesture_task = None

    @app.post("/api/operator/gesture/stop")
    async def stop_operator_gesture() -> dict[str, object]:
        require_operator_mode()
        async with operator_gesture_lock:
            cancelled = await _cancel_operator_gesture()
        try:
            await hardware.stop()
        except HardwareUnavailable:
            pass
        return {"stopped": True, "gesture_cancelled": cancelled}

    @app.post("/api/perception/start")
    async def perception_start() -> dict[str, object]:
        try:
            return await perception.start()
        except SensorUnavailable as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc

    @app.post("/api/perception/stop")
    async def perception_stop() -> dict[str, object]:
        return await perception.stop()

    @app.post("/api/perception/events/clear")
    async def perception_clear_events() -> dict[str, object]:
        return perception.clear_events()

    @app.get("/api/perception/snapshots/{filename}")
    async def perception_snapshot(filename: str) -> FileResponse:
        if not re.fullmatch(r"event-\d{6}-session-\d{4}-turn-\d{3}\.jpg", filename):
            raise HTTPException(status_code=404, detail="Snapshot not found")
        path = interaction_snapshot_dir / filename
        if not path.is_file():
            raise HTTPException(status_code=404, detail="Snapshot not found")
        return FileResponse(
            path,
            media_type="image/jpeg",
            headers={"Cache-Control": "private, max-age=86400"},
        )

    @app.get("/api/sensors/camera/frame.jpg")
    async def camera_frame() -> Response:
        try:
            jpeg = await sensors.analyze_camera()
        except SensorUnavailable as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        return Response(
            content=jpeg,
            media_type="image/jpeg",
            headers={"Cache-Control": "no-store"},
        )

    @app.post("/api/sensors/microphone/sample")
    async def microphone_sample() -> dict[str, object]:
        try:
            return await sensors.sample_microphone()
        except SensorUnavailable as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc

    @app.post("/api/sensors/microphone/transcribe")
    async def microphone_transcribe(
        request: MicrophoneTranscriptionRequest,
    ) -> dict[str, object]:
        try:
            return await sensors.transcribe_microphone(request.duration_seconds)
        except SensorUnavailable as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc

    @app.get("/api/sensors/microphone/last.wav")
    async def microphone_last_sample() -> Response:
        audio = sensors.last_audio_wav()
        if audio is None:
            raise HTTPException(status_code=404, detail="No microphone sample exists yet")
        return Response(
            content=audio,
            media_type="audio/wav",
            headers={"Cache-Control": "no-store"},
        )

    @app.get("/api/hardware/status")
    async def hardware_status() -> dict[str, object]:
        return hardware.snapshot().to_dict()

    @app.get("/api/hardware/events")
    async def hardware_events(limit: int = 50) -> dict[str, object]:
        safe_limit = max(1, min(100, limit))
        return {
            "events": hardware.recent_events(safe_limit),
            "count": len(hardware.recent_events(safe_limit)),
        }

    @app.get("/api/media/status")
    async def media_status() -> dict[str, object]:
        return enrich_media_status(hardware.media_status())

    @app.post("/api/media/refresh")
    async def media_refresh() -> dict[str, object]:
        require_manual_hardware_access()
        try:
            return enrich_media_status(await hardware.refresh_media_files())
        except HardwareUnavailable as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc

    @app.post("/api/media/play")
    async def media_play(request: MediaPlayRequest) -> dict[str, object]:
        require_manual_hardware_access()
        try:
            async with local_speech._lock:
                return enrich_media_status(await hardware.play_media(request.serial, request.enabled))
        except HardwareUnavailable as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc

    @app.post("/api/media/volume")
    async def media_volume(request: MediaVolumeRequest) -> dict[str, object]:
        require_manual_hardware_access()
        async with local_speech._lock:
            settings = operation_store.load()
            try:
                if settings.audio_output == "external_bluetooth" and settings.mute_skelly_speaker_on_external:
                    operation_store.save(
                        settings.model_copy(update={"skelly_speaker_restore_volume": request.volume})
                    )
                    status = hardware.media_status()
                    if int(status.get("volume", 0) or 0) != 0:
                        status = await hardware.set_volume(0)
                    result = enrich_media_status(status)
                    result["external_auto_muted"] = True
                    result["restore_volume"] = request.volume
                    return result
                status = await hardware.set_volume(request.volume)
                if request.volume > 0:
                    operation_store.save(
                        settings.model_copy(update={"skelly_speaker_restore_volume": request.volume})
                    )
                return enrich_media_status(status)
            except HardwareUnavailable as exc:
                raise HTTPException(status_code=503, detail=str(exc)) from exc

    @app.post("/api/hardware/lighting")
    async def hardware_lighting(request: LightingRequest) -> dict[str, object]:
        require_manual_hardware_access()
        try:
            return await hardware.set_lighting(
                request.channel,
                request.brightness,
                request.r,
                request.g,
                request.b,
                request.effect_mode,
                request.cycle,
            )
        except (HardwareUnavailable, ValueError) as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc

    @app.post("/api/media/edit")
    async def media_edit(request: MediaEditRequest) -> dict[str, object]:
        require_manual_hardware_access()
        try:
            status = await hardware.edit_media(
                request.serial,
                request.action,
                request.eye,
                request.head_light.model_dump(),
                request.torso_light.model_dump(),
            )
            serials = load_nag_media_serials()
            if request.nag_response:
                serials.add(request.serial)
            else:
                serials.discard(request.serial)
            save_nag_media_serials(serials)
            return enrich_media_status(status)
        except (HardwareUnavailable, ValueError) as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc

    @app.post("/api/media/enabled")
    async def media_enabled(request: MediaEnabledRequest) -> dict[str, object]:
        require_manual_hardware_access()
        try:
            return enrich_media_status(await hardware.set_media_enabled(request.serial, request.enabled))
        except HardwareUnavailable as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc

    @app.post("/api/media/delete")
    async def media_delete(request: MediaDeleteRequest) -> dict[str, object]:
        require_manual_hardware_access()
        if request.serial <= 6:
            raise HTTPException(
                status_code=409,
                detail="Factory media files cannot be deleted",
            )
        try:
            status = await hardware.delete_media(request.serial)
            serials = load_nag_media_serials()
            serials.discard(request.serial)
            save_nag_media_serials(serials)
            return enrich_media_status(status)
        except HardwareUnavailable as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc

    @app.post("/api/media/upload")
    async def media_upload(request: Request, filename: str) -> dict[str, object]:
        require_manual_hardware_access()
        clean_name = Path(filename).name.strip()
        if not clean_name or len(clean_name) > 120:
            raise HTTPException(status_code=422, detail="Choose a valid audio filename")
        data = await request.body()
        if len(data) > 8 * 1024 * 1024:
            raise HTTPException(status_code=413, detail="Audio files must be 8 MB or smaller")
        try:
            return await hardware.upload_media(clean_name, data)
        except HardwareUnavailable as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc

    @app.get("/api/pi-media/status")
    async def pi_media_status() -> dict[str, object]:
        return pi_media.status(playing_name=pi_media_playing_name)

    @app.delete("/api/pi-media/tts/preview/{preview_id}")
    async def pi_media_tts_discard(preview_id: str) -> dict[str, bool]:
        try:
            # Validate the ID and require the preview to exist. An expired
            # preview is treated as not found, matching the GET endpoint.
            tts_previews.get(preview_id)
            tts_previews.discard(preview_id)
        except TTSPreviewError as exc:
            raise HTTPException(
                status_code=404,
                detail="TTS preview not found or expired",
            ) from exc
        return {"discarded": True}

    @app.get("/api/pi-media/tts/preview/{preview_id}")
    async def pi_media_tts_preview(preview_id: str) -> FileResponse:
        try:
            audio_path = tts_previews.get(preview_id)
        except TTSPreviewError as exc:
            raise HTTPException(
                status_code=404,
                detail="TTS preview not found or expired",
            ) from exc

        return FileResponse(
            audio_path,
            media_type="audio/wav",
            filename="skelly-preview.wav",
            content_disposition_type="inline",
            headers={
                "Cache-Control": "no-store",
                "X-Content-Type-Options": "nosniff",
            },
        )

    @app.post("/api/pi-media/tts/save")
    async def pi_media_tts_save(
        request: PiMediaTTSSaveRequest,
    ) -> dict[str, object]:
        require_manual_hardware_access()
        try:
            await tts_previews.save(
                request.preview_id,
                request.filename,
                request.display_name,
                pi_media,
            )
            return pi_media.status(
                playing_name=pi_media_playing_name
            )
        except TTSPreviewError as exc:
            raise HTTPException(
                status_code=404 if "expired or not found" in str(exc)
                else 422,
                detail=str(exc),
            ) from exc
        except PiMediaError as exc:
            detail = str(exc)
            code = (
                409 if "already exists" in detail
                else 413 if "exceed" in detail or "reserve" in detail
                else 422
            )
            raise HTTPException(
                status_code=code,
                detail=detail,
            ) from exc

    @app.post("/api/pi-media/tts/generate")
    async def pi_media_tts_generate(
        request: PiMediaTTSGenerateRequest,
    ) -> dict[str, object]:
        require_manual_hardware_access()

        clean_text = " ".join(request.text.split())
        if not clean_text:
            raise HTTPException(status_code=422, detail="Enter speech text")

        if tts_generation_lock.locked():
            raise HTTPException(
                status_code=429,
                detail="Speech generation is already in progress",
            )

        async with tts_generation_lock:
            try:
                tts_previews.check_capacity(tts_previews.MAX_AUDIO_BYTES)
            except TTSPreviewError as exc:
                raise HTTPException(status_code=429, detail=str(exc)) from exc
            settings = provider_store.load()
            provider = settings.voice_provider

            try:
                if provider == "local":
                    apply_local_voice_settings(settings)
                    descriptor, filename = tempfile.mkstemp(
                        prefix=".tts-generating-",
                        suffix=".wav",
                        dir=tts_previews.directory,
                    )
                    os.close(descriptor)
                    destination = Path(filename)
                    try:
                        await local_speech.generate_wav(
                            clean_text, destination
                        )
                        audio = destination.read_bytes()
                    finally:
                        destination.unlink(missing_ok=True)

                elif provider == "groq":
                    credentials = credential_store.load()
                    if credentials.groq_api_key is None:
                        raise CloudSpeechUnavailable(
                            "Configure a Groq API key first"
                        )
                    audio = await groq_voice.generate(
                        credentials.groq_api_key,
                        clean_text,
                        settings.groq_voice,
                        settings.groq_voice_style,
                    )

                elif provider == "elevenlabs":
                    credentials = credential_store.load()
                    if credentials.api_key is None:
                        raise CloudSpeechUnavailable(
                            "Configure an ElevenLabs API key first"
                        )
                    audio = await elevenlabs_voice.generate(
                        credentials.api_key,
                        clean_text,
                        settings.elevenlabs_voice_id,
                        model=settings.elevenlabs_model,
                        speed=settings.elevenlabs_speed,
                        volume_percent=settings.elevenlabs_volume_percent,
                    )
                else:
                    raise HTTPException(
                        status_code=422,
                        detail="Unsupported voice provider",
                    )

                preview_id = tts_previews.create(audio)

            except (SpeechUnavailable, CloudSpeechUnavailable) as exc:
                raise HTTPException(
                    status_code=503,
                    detail=str(exc),
                ) from exc
            except TTSPreviewError as exc:
                raise HTTPException(
                    status_code=422,
                    detail=str(exc),
                ) from exc

        return {
            "preview_id": preview_id,
            "provider": provider,
            "format": "wav",
            "size_bytes": len(audio),
        }

    @app.post("/api/pi-media/upload")
    async def pi_media_upload(request: Request, filename: str) -> dict[str, object]:
        require_manual_hardware_access()
        try:
            await pi_media.add_stream(filename, request.stream())
            return pi_media.status(playing_name=pi_media_playing_name)
        except PiMediaError as exc:
            detail = str(exc)
            status_code = 409 if "already exists" in detail else 413 if "exceed" in detail or "512 MB" in detail or "reserve" in detail else 422
            raise HTTPException(status_code=status_code, detail=detail) from exc

    @app.post("/api/pi-media/play")
    async def pi_media_play(request: PiMediaPlayRequest) -> dict[str, object]:
        nonlocal pi_media_task
        require_manual_hardware_access()
        await stop_pi_media()
        if request.enabled:
            try:
                pi_media.get(request.name)
            except PiMediaError as exc:
                raise HTTPException(status_code=404, detail=str(exc)) from exc
            pi_media_task = asyncio.create_task(run_pi_media(request.name))
            pi_media_task.add_done_callback(
                lambda task: task.exception()
                if not task.cancelled() and task.exception() is not None
                else None
            )
        return pi_media.status(playing_name=request.name if request.enabled else None)

    @app.post("/api/pi-media/edit")
    async def pi_media_edit(request: PiMediaEditRequest) -> dict[str, object]:
        require_manual_hardware_access()
        try:
            pi_media.update(
                request.name,
                {
                    "enabled": request.enabled,
                    "action": request.action,
                    "eye": request.eye,
                    "lights": [
                        request.torso_light.model_dump(),
                        request.head_light.model_dump(),
                    ],
                    "jaw_sync": request.jaw_sync,
                    "jaw_timing_offset_ms": request.jaw_timing_offset_ms,
                    "movement_activity": request.movement_activity,
                    **({"display_name": request.display_name} if request.display_name is not None else {}),
                    "nag_response": request.nag_response,
                },
            )
            return pi_media.status(playing_name=pi_media_playing_name)
        except PiMediaError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    @app.post("/api/pi-media/delete")
    async def pi_media_delete(request: PiMediaDeleteRequest) -> dict[str, object]:
        require_manual_hardware_access()
        if pi_media_playing_name == request.name:
            await stop_pi_media()
        try:
            pi_media.delete(request.name)
            return pi_media.status(playing_name=pi_media_playing_name)
        except PiMediaError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    @app.post("/api/pi-media/quota")
    async def pi_media_quota(request: PiMediaQuotaRequest) -> dict[str, object]:
        require_manual_hardware_access()
        try:
            return pi_media.set_quota_gb(request.quota_gb)
        except PiMediaError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    @app.get("/api/dac/status")
    async def dac_status() -> dict[str, object]:
        return dac.snapshot().to_dict()

    @app.post("/api/dac/arm")
    async def arm_dac(request: DacArmRequest) -> dict[str, object]:
        if not request.enabled:
            return (await dac.release()).to_dict()
        require_manual_hardware_access()
        return (await dac.arm()).to_dict()

    @app.post("/api/dac/position")
    async def set_dac_position(request: DacPositionRequest) -> dict[str, object]:
        require_manual_hardware_access()
        if all(
            value is None
            for value in (request.jaw, request.tilt, request.yaw, request.pitch)
        ):
            raise HTTPException(
                status_code=422,
                detail="Supply at least one jaw or head position",
            )
        try:
            snapshot = await dac.set_position(**request.model_dump())
        except (DacUnavailable, ValueError) as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc
        return snapshot.to_dict()

    @app.post("/api/dac/center")
    async def center_dac() -> dict[str, object]:
        require_manual_hardware_access()
        try:
            snapshot = await dac.center()
        except DacUnavailable as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc
        return snapshot.to_dict()

    @app.post("/api/dac/release")
    async def release_dac() -> dict[str, object]:
        return (await dac.release()).to_dict()

    @app.post("/api/hardware/discover")
    async def discover_hardware() -> dict[str, object]:
        if app_settings.onboarding_required and not onboarding.load().disclaimer_accepted:
            raise HTTPException(status_code=409, detail="Complete the safety disclosure first")
        try:
            if app_settings.onboarding_required:
                onboarding.prepare_bluetooth()
            devices = await discover_skelly_devices(timeout=8.0)
        except Exception as exc:
            raise HTTPException(
                status_code=503, detail=f"BLE discovery failed: {exc}"
            ) from exc
        return {"devices": devices}

    @app.post("/api/hardware/connect")
    async def connect_hardware(
        request: HardwareConnectRequest,
    ) -> dict[str, object]:
        if app_settings.onboarding_required and not onboarding.load().disclaimer_accepted:
            raise HTTPException(status_code=409, detail="Complete the safety disclosure first")
        try:
            snapshot = await hardware.connect(request.address)
            remember_control_connection()
            await apply_skelly_speaker_policy(operation_store.load())
        except HardwareUnavailable as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        return snapshot.to_dict()

    @app.post("/api/hardware/disconnect")
    async def disconnect_hardware() -> dict[str, object]:
        return (await hardware.disconnect()).to_dict()

    @app.post("/api/hardware/eye")
    async def set_eye(request: EyeRequest) -> dict[str, object]:
        require_manual_hardware_access()
        try:
            snapshot = await hardware.set_eye(request.icon)
        except HardwareUnavailable as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        return snapshot.to_dict()

    @app.post("/api/hardware/eye-index")
    async def set_eye_index(request: EyeIndexRequest) -> dict[str, object]:
        require_manual_hardware_access()
        try:
            snapshot = await hardware.set_eye_index(request.index)
        except HardwareUnavailable as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        return snapshot.to_dict()

    @app.post("/api/hardware/movement")
    async def set_movement(request: MovementRequest) -> dict[str, object]:
        require_manual_hardware_access()
        try:
            snapshot = await hardware.set_movement(request.movement)
        except HardwareUnavailable as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        return snapshot.to_dict()

    @app.post("/api/hardware/movement-arm")
    async def arm_movement(request: MovementArmRequest) -> dict[str, object]:
        require_manual_hardware_access()
        try:
            snapshot = await hardware.arm_movement(request.enabled)
        except HardwareUnavailable as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        return snapshot.to_dict()

    @app.post("/api/diagnostics/ble-movement-probe")
    async def probe_ble_movement(
        request: MovementProbeRequest,
    ) -> dict[str, object]:
        require_developer_mode()
        require_manual_hardware_access()
        if not request.acknowledged:
            raise HTTPException(
                status_code=409,
                detail=(
                    "Confirm the prop is clear and the power switch is within reach"
                ),
            )
        try:
            snapshot = await hardware.probe_movement_bit(
                request.action, request.duration_ms
            )
        except (HardwareUnavailable, ValueError) as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        return {
            "probe": f"0x{request.action:02X}",
            "duration_ms": request.duration_ms,
            "stopped": True,
            "hardware": snapshot.to_dict(),
        }

    @app.post("/api/hardware/live-mode")
    async def set_live_mode(request: LiveModeRequest) -> dict[str, object]:
        require_manual_hardware_access()
        try:
            snapshot = await hardware.set_live_mode(request.enabled)
        except HardwareUnavailable as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        return snapshot.to_dict()

    @app.post("/api/hardware/stop")
    async def stop_hardware() -> dict[str, object]:
        try:
            snapshot = await hardware.stop()
        except HardwareUnavailable as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        return snapshot.to_dict()

    app.mount("/static", StaticFiles(directory=static_dir), name="static")

    @app.get("/", include_in_schema=False)
    async def index() -> FileResponse:
        return FileResponse(static_dir / "index.html")

    @app.get("/generate_204", include_in_schema=False)
    @app.get("/gen_204", include_in_schema=False)
    @app.get("/hotspot-detect.html", include_in_schema=False)
    @app.get("/library/test/success.html", include_in_schema=False)
    @app.get("/ncsi.txt", include_in_schema=False)
    @app.get("/connecttest.txt", include_in_schema=False)
    @app.get("/canonical.html", include_in_schema=False)
    @app.get("/success.txt", include_in_schema=False)
    @app.get("/redirect", include_in_schema=False)
    async def captive_portal_probe() -> RedirectResponse:
        return RedirectResponse(url="http://192.168.4.1/", status_code=302)

    return app


app = create_app()
