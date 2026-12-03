#!/usr/bin/env python3
"""Root-only allowlisted system actions for a USA Raspberry Pi image."""

from __future__ import annotations

import json
import fcntl
import os
import pathlib
import pwd
import re
import shutil
import stat
import subprocess
import sys
import time
import urllib.request


MODEL_FILE = pathlib.Path("/proc/device-tree/model")
HOTSPOT = "USA-Setup"
HOME = "USA-Home"
HOTSPOT_SSID = "UltraSkellyAdvanced-Setup"
SUPPORT_USER = "dadtech"
DATA_DIR = pathlib.Path("/var/lib/skelly-ai")
ENV_FILE = pathlib.Path("/etc/skelly-ai/skelly-ai.env")
STATE = DATA_DIR / "onboarding.json"
WIFI_CACHE = DATA_DIR / "wifi-scan.json"
WIFI_RESULT = DATA_DIR / "wifi-result.json"
RECOVERY_STATE = DATA_DIR / "network-recovery.json"
SELF = pathlib.Path(__file__).resolve()
UPDATE_ROOT = DATA_DIR / "updates"
UPDATE_STATUS = DATA_DIR / "update-status.json"
ROLLBACK_STATE = DATA_DIR / "update-rollback.json"


def run(
    *args: str,
    input_text: str | None = None,
    check: bool = True,
    timeout: float = 45,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        args, input=input_text, text=True, capture_output=True,
        check=check, timeout=timeout, env={**os.environ, "LC_ALL": "C"},
    )


def error_text(result: subprocess.CompletedProcess[str]) -> str:
    return (result.stderr or result.stdout or "The system request failed").strip()


def write_json(path: pathlib.Path, payload: object) -> None:
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    os.chmod(temporary, 0o600)
    try:
        owner = DATA_DIR.stat()
        os.chown(temporary, owner.st_uid, owner.st_gid)
    except OSError:
        pass
    temporary.replace(path)
    os.chmod(path, 0o600)


def hotspot_pmf_options() -> tuple[str, ...]:
    """Avoid the Trixie AP management-key failure on Pi 3B/3B+."""
    try:
        model = MODEL_FILE.read_text().rstrip("\x00\n")
    except OSError:
        return ()
    if re.fullmatch(r"Raspberry Pi 3 Model B(?: Plus|\+)? Rev [0-9.]+", model):
        return ("wifi-sec.pmf", "1")  # Disable PMF; WPA-PSK remains enabled.
    return ()


def ensure_hotspot(device: str = "wlan0") -> None:
    existing = run("nmcli", "-g", "connection.uuid", "con", "show", HOTSPOT, check=False)
    if existing.returncode:
        run(
            "nmcli", "con", "add", "type", "wifi", "ifname", device,
            "con-name", HOTSPOT, "ssid", HOTSPOT_SSID,
            "wifi-sec.key-mgmt", "wpa-psk", "wifi-sec.psk", "dadtech1",
        )
    run(
        "nmcli", "con", "modify", HOTSPOT,
        "802-11-wireless.mode", "ap", "802-11-wireless.band", "bg",
        "802-11-wireless.powersave", "2", "ipv4.method", "shared",
        "ipv4.addresses", "192.168.4.1/24", "ipv6.method", "disabled",
        "wifi-sec.key-mgmt", "wpa-psk",
        "wifi-sec.wps-method", "disabled",
        *hotspot_pmf_options(),
        "connection.autoconnect", "yes", "connection.autoconnect-priority", "-20",
    )


def prepare_wifi() -> str:
    run("rfkill", "unblock", "wifi", check=False)
    run("nmcli", "radio", "wifi", "on", check=False)
    deadline = time.monotonic() + 45
    while time.monotonic() < deadline:
        status = run("nmcli", "-t", "-f", "DEVICE,TYPE", "device", "status", check=False)
        for line in status.stdout.splitlines():
            device, _, device_type = line.partition(":")
            if device and device_type == "wifi":
                run("nmcli", "device", "set", device, "managed", "yes", check=False)
                return device
        time.sleep(1)
    raise SystemExit("No onboard WiFi interface appeared within 45 seconds")


def prepare_bluetooth() -> None:
    run("rfkill", "unblock", "bluetooth", check=False)
    run("systemctl", "start", "hciuart.service", check=False)
    run("systemctl", "start", "bluetooth.service", check=False)
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline:
        if pathlib.Path("/sys/class/bluetooth/hci0").exists():
            powered = run("bluetoothctl", "power", "on", check=False, timeout=10)
            if powered.returncode == 0:
                print("ready")
                return
        time.sleep(1)
    details = run("rfkill", "list", "bluetooth", check=False).stdout.strip()
    raise SystemExit(
        "The onboard Bluetooth adapter did not become ready"
        + (f": {details}" if details else "")
    )


def parse_wifi_scan(output: str) -> list[dict[str, object]]:
    networks: dict[str, int] = {}
    for raw in output.splitlines():
        if ":" not in raw:
            continue
        ssid, signal = raw.rsplit(":", 1)
        ssid = ssid.replace(r"\:", ":").replace(r"\\", "\\").strip()
        if not ssid or ssid == HOTSPOT_SSID:
            continue
        try:
            strength = int(signal)
        except ValueError:
            strength = 0
        networks[ssid] = max(networks.get(ssid, 0), strength)
    return [
        {"ssid": ssid, "signal": signal}
        for ssid, signal in sorted(networks.items(), key=lambda item: item[1], reverse=True)
    ]


def scan_and_cache(device: str, attempts: int = 5) -> list[dict[str, object]]:
    """Scan with retries while the single WiFi radio settles after boot/AP use."""
    networks: list[dict[str, object]] = []
    for _ in range(attempts):
        run("nmcli", "device", "wifi", "rescan", "ifname", device, check=False, timeout=5)
        time.sleep(2)
        result = run(
            "nmcli", "-t", "--escape", "yes", "-f", "SSID,SIGNAL",
            "device", "wifi", "list", "ifname", device, "--rescan", "no",
            check=False, timeout=5,
        )
        networks = parse_wifi_scan(result.stdout)
        if networks:
            break
    write_json(WIFI_CACHE, networks)
    return networks


def cached_networks() -> list[dict[str, object]]:
    try:
        payload = json.loads(WIFI_CACHE.read_text("utf-8"))
        return payload if isinstance(payload, list) else []
    except (OSError, ValueError):
        return []


def hotspot_active() -> bool:
    result = run("nmcli", "-t", "-f", "NAME", "con", "show", "--active", check=False)
    return HOTSPOT in result.stdout.splitlines()


def start_hotspot(device: str, attempts: int = 5) -> None:
    if hotspot_active():
        return
    ensure_hotspot(device)
    last_error = "unknown NetworkManager error"
    for _ in range(attempts):
        try:
            result = run("nmcli", "--wait", "20", "con", "up", HOTSPOT,
                         check=False, timeout=25)
        except subprocess.TimeoutExpired:
            # A killed nmcli client may have left NM activating the AP.
            if hotspot_active():
                return
            last_error = "NetworkManager hotspot activation timed out"
            time.sleep(2)
            continue
        if result.returncode == 0:
            return
        last_error = error_text(result)
        time.sleep(2)
    raise SystemExit(f"USA hotspot could not start: {last_error}")


def network_boot() -> None:
    mode = "hotspot"
    if STATE.exists():
        try:
            state = json.loads(STATE.read_text("utf-8"))
            if isinstance(state, dict):
                mode = state.get("network_mode", "hotspot")
        except (OSError, ValueError):
            pass
    # Ethernet/default-route state must not decide whether setup is available.
    # Once the owner selects home WiFi, leave the existing handoff in control.
    if hotspot_active() and mode != "home":
        return
    if mode == "home":
        active = run("nmcli", "-t", "-f", "NAME", "con", "show", "--active", check=False)
        if HOME in active.stdout.splitlines():
            return
    identity = network_identity()
    if any(i["type"] == "wifi" and i["connected"] and not i["hotspot"]
           for i in identity["interfaces"]):
        return
    device = prepare_wifi()
    # Bluetooth starts independently; it cannot hold up setup networking.
    if mode == "home":
        try:
            result = run("nmcli", "--wait", "20", "con", "up", HOME,
                         check=False, timeout=25)
            if result.returncode == 0:
                return
        except subprocess.SubprocessError:
            print("Home WiFi activation failed; restoring setup hotspot", file=sys.stderr)
        try:
            run("nmcli", "--wait", "3", "con", "down", HOME, check=False, timeout=5)
        except subprocess.SubprocessError:
            pass
        state.update({"network_choice_made": False, "network_mode": "hotspot"})
        write_json(STATE, state)
    # Scan before starting the single-radio access point. The Pi radio cannot
    # reliably rescan while it is serving the setup hotspot.
    try:
        scan_and_cache(device, attempts=1)
    except (OSError, subprocess.SubprocessError):
        print("WiFi scan unavailable; continuing with setup hotspot", file=sys.stderr)
    start_hotspot(device)


def network_identity():
    from usa_network import status
    return status(run)


def maintain_setup_hotspot() -> None:
    """Restore setup without cycling a healthy AP or treating no internet as failure."""
    try:
        state = json.loads(STATE.read_text("utf-8"))
    except FileNotFoundError:
        state = {}
    except (OSError, ValueError):
        print("Setup hotspot check skipped: onboarding state unavailable", file=sys.stderr)
        return
    if not isinstance(state, dict):
        return
    mode = state.get("network_mode", "hotspot")
    if mode not in {"hotspot", "home"} or hotspot_active():
        return
    if mode == "home":
        identity = network_identity()
        if any(i["type"] == "wifi" and i["connected"] and not i["hotspot"]
               for i in identity["interfaces"]):
            RECOVERY_STATE.unlink(missing_ok=True)
            return
        # Give brief link loss / an in-progress reconnect one minute to settle.
        now = time.monotonic()
        boot_id = pathlib.Path("/proc/sys/kernel/random/boot_id").read_text().strip()
        try:
            recovery = json.loads(RECOVERY_STATE.read_text())
        except (OSError, ValueError):
            recovery = {}
        if not isinstance(recovery, dict):
            recovery = {}
        first = recovery.get("first_failure", now)
        if (not isinstance(first, (int, float)) or first > now
                or recovery.get("boot_id") != boot_id):
            first = now
        write_json(RECOVERY_STATE, {"first_failure": first, "boot_id": boot_id})
        if now - first < 60:
            return
        state.update({"network_choice_made": False, "network_mode": "hotspot"})
        write_json(STATE, state)
        write_json(WIFI_RESULT, {"ok": False, "message": "Home WiFi unavailable; restoring setup hotspot"})
    device = prepare_wifi()
    print(f"Restoring setup hotspot on {device}; Ethernet remains unchanged")
    start_hotspot(device)


def wifi_list() -> None:
    device = prepare_wifi()
    networks = cached_networks() if hotspot_active() else scan_and_cache(device)
    for network in networks:
        print(json.dumps(network, separators=(",", ":")))


def schedule_helper(unit: str, action: str, delay: str = "3s") -> None:
    run(
        "systemd-run", f"--unit={unit}", f"--on-active={delay}",
        str(SELF), action,
    )


def wifi_refresh() -> None:
    schedule_helper(f"usa-wifi-rescan-{os.getpid()}", "wifi-rescan-worker", "2s")


def wifi_rescan_worker() -> None:
    device = prepare_wifi()
    was_hotspot = hotspot_active()
    if was_hotspot:
        run("nmcli", "con", "down", HOTSPOT, check=False)
    try:
        networks = scan_and_cache(device)
        write_json(WIFI_RESULT, {"ok": True, "message": f"Found {len(networks)} networks"})
    finally:
        if was_hotspot:
            start_hotspot(device)


def wifi_connect(ssid: str, password: str) -> None:
    if (not ssid or len(ssid.encode("utf-8")) > 32 or len(password) < 8
            or (len(password) > 63 and not re.fullmatch(r"[0-9a-fA-F]{64}", password))):
        raise SystemExit("Enter a WiFi network name and a password of at least 8 characters")
    if any(character in ssid + password for character in "\r\n\0"):
        raise SystemExit("WiFi details contain unsupported characters")
    run("nmcli", "con", "delete", HOME, check=False)
    run("nmcli", "con", "add", "type", "wifi", "ifname", prepare_wifi(), "con-name", HOME, "ssid", ssid)
    run(
        "nmcli", "con", "modify", HOME,
        "wifi-sec.key-mgmt", "wpa-psk", "wifi-sec.psk", password,
        "connection.autoconnect", "yes", "connection.autoconnect-priority", "20",
    )
    write_json(WIFI_RESULT, {"ok": None, "message": "Home WiFi connection scheduled"})
    schedule_helper(f"usa-wifi-switch-{os.getpid()}", "wifi-switch-worker")


def wifi_switch_worker() -> None:
    device = prepare_wifi()
    try:
        run("nmcli", "--wait", "3", "con", "down", HOTSPOT, check=False, timeout=5)
        result = run("nmcli", "--wait", "20", "con", "up", HOME, check=False, timeout=25)
        if result.returncode == 0:
            write_json(WIFI_RESULT, {"ok": True, "message": "Connected to home WiFi"})
            return
        detail = error_text(result)
    except (OSError, subprocess.SubprocessError) as exc:
        detail = f"Home WiFi activation failed ({type(exc).__name__})"
    try:
        state = json.loads(STATE.read_text("utf-8"))
        if not isinstance(state, dict):
            state = {}
    except (OSError, ValueError):
        state = {}
    # Persist fallback intent before activation so the timer can retry even if
    # this worker is killed or the first AP activation also fails.
    state.update({"network_choice_made": False, "network_mode": "hotspot"})
    write_json(STATE, state)
    write_json(WIFI_RESULT, {"ok": False, "message": "Home WiFi failed; restoring setup hotspot"})
    try:
        run("nmcli", "--wait", "3", "con", "down", HOME, check=False, timeout=5)
    except subprocess.SubprocessError:
        pass
    start_hotspot(device)
    write_json(WIFI_RESULT, {"ok": False, "message": f"Setup hotspot restored. {detail}"})


def wifi_status() -> None:
    mode = "hotspot" if hotspot_active() else "home"
    payload: dict[str, object] = {
        "mode": mode,
        "hotspot_ssid": HOTSPOT_SSID,
        "ssid": None,
        "signal_percent": None,
        "interface": None,
        "transport": "offline",
        "connectivity": "none",
        "internet": False,
    }

    default_route = run("ip", "-4", "route", "show", "default", check=False, timeout=5)
    for raw in default_route.stdout.splitlines():
        fields = raw.split()
        if "dev" not in fields:
            continue
        try:
            interface = fields[fields.index("dev") + 1]
        except (ValueError, IndexError):
            continue
        payload["interface"] = interface
        if interface.startswith(("eth", "en")):
            payload["transport"] = "ethernet"
        elif interface.startswith(("wlan", "wl")):
            payload["transport"] = "wifi"
        else:
            payload["transport"] = "network"
        break

    connectivity = run(
        "nmcli", "networking", "connectivity", "check",
        check=False, timeout=6,
    )
    connectivity_state = connectivity.stdout.strip().lower()
    if connectivity_state in {"full", "limited", "portal", "none", "unknown"}:
        payload["connectivity"] = connectivity_state
        payload["internet"] = connectivity_state == "full"

    if payload["transport"] == "wifi":
        wifi_device = str(payload["interface"] or "wlan0")
        result = run(
            "nmcli", "-t", "--escape", "yes",
            "-f", "IN-USE,SSID,SIGNAL",
            "device", "wifi", "list", "ifname", wifi_device, "--rescan", "no",
            check=False,
        )
        for raw in result.stdout.splitlines():
            if not raw.startswith("*:"):
                continue
            try:
                left, signal_text = raw.rsplit(":", 1)
                _, ssid = left.split(":", 1)
                payload["ssid"] = ssid.replace(r"\:", ":").replace(r"\\", "\\")
                payload["signal_percent"] = max(0, min(100, int(signal_text)))
            except (ValueError, TypeError):
                pass
            break
    elif mode == "home":
        # Keep the saved WiFi details useful in Setup even when Ethernet owns
        # the default route.
        result = run(
            "nmcli", "-t", "--escape", "yes",
            "-f", "IN-USE,SSID,SIGNAL",
            "device", "wifi", "list", "ifname", "wlan0", "--rescan", "no",
            check=False,
        )
        for raw in result.stdout.splitlines():
            if not raw.startswith("*:"):
                continue
            try:
                left, signal_text = raw.rsplit(":", 1)
                _, ssid = left.split(":", 1)
                payload["ssid"] = ssid.replace(r"\:", ":").replace(r"\\", "\\")
                payload["signal_percent"] = max(0, min(100, int(signal_text)))
            except (ValueError, TypeError):
                pass
            break

    try:
        payload["last_result"] = json.loads(WIFI_RESULT.read_text("utf-8"))
    except (OSError, ValueError):
        payload["last_result"] = None
    print(json.dumps(payload, separators=(",", ":")))


def wifi_hotspot() -> None:
    schedule_helper(f"usa-wifi-hotspot-{os.getpid()}", "wifi-hotspot-worker", "3s")


def wifi_hotspot_worker() -> None:
    device = prepare_wifi()
    run("nmcli", "con", "down", HOME, check=False)
    start_hotspot(device)
    try:
        state = json.loads(STATE.read_text("utf-8"))
    except (OSError, ValueError):
        state = {}
    state.update({"network_choice_made": True, "network_mode": "hotspot"})
    write_json(STATE, state)
    write_json(WIFI_RESULT, {"ok": True, "message": "USA setup hotspot active"})


def ensure_support_user() -> None:
    if run("id", SUPPORT_USER, check=False).returncode != 0:
        run("useradd", "--create-home", "--shell", "/bin/bash", SUPPORT_USER)
    run("usermod", "--shell", "/bin/bash", SUPPORT_USER)


def ssh_enable(mode: str, password: str) -> None:
    if len(password) < 10 or password.lower() in {"dadtech", "dadtech1"}:
        raise SystemExit("Use a unique support password of at least 10 characters")
    if any(character in password for character in ":\r\n\0"):
        raise SystemExit("The support password contains unsupported characters")
    ensure_support_user()
    run("chpasswd", input_text=f"{SUPPORT_USER}:{password}\n")
    run("usermod", "--unlock", SUPPORT_USER, check=False)
    run("systemctl", "enable", "--now", "ssh.service")
    run("systemctl", "stop", "usa-ssh-timeout.timer", check=False)
    run("systemctl", "reset-failed", "usa-ssh-timeout.timer", check=False)
    if mode != "persistent":
        schedule_helper("usa-ssh-timeout", "ssh-disable", "30m")


def ssh_disable() -> None:
    run("systemctl", "disable", "--now", "ssh.service", check=False)
    if run("id", SUPPORT_USER, check=False).returncode == 0:
        run("usermod", "--lock", SUPPORT_USER, check=False)


def first_boot_reset() -> None:
    schedule_helper(f"usa-first-boot-reset-{os.getpid()}", "first-boot-reset-worker", "3s")


def first_boot_reset_worker() -> None:
    run("systemctl", "stop", "skelly-ai.service", check=False)
    if ENV_FILE.exists():
        lines = ENV_FILE.read_text("utf-8").splitlines()
        replacements = {
            "SKELLY_ONBOARDING_REQUIRED": "true",
            "SKELLY_SIMULATION": "false",
        }
        output: list[str] = []
        found: set[str] = set()
        for line in lines:
            key, separator, _ = line.partition("=")
            if separator and key in replacements:
                output.append(f"{key}={replacements[key]}")
                found.add(key)
            else:
                output.append(line)
        output.extend(f"{key}={value}" for key, value in replacements.items() if key not in found)
        ENV_FILE.write_text("\n".join(output) + "\n", encoding="utf-8")
    run("hostnamectl", "set-hostname", "usa-controller", check=False)
    for path in DATA_DIR.glob("*.json"):
        path.unlink(missing_ok=True)
    for path in DATA_DIR.glob(".*.tmp"):
        path.unlink(missing_ok=True)
    run("nmcli", "con", "delete", HOME, check=False)
    paired = run("bluetoothctl", "devices", "Paired", check=False)
    for line in paired.stdout.splitlines():
        fields = line.split()
        if len(fields) >= 2 and fields[0] == "Device":
            run("bluetoothctl", "remove", fields[1], check=False)
    ssh_disable()
    device = prepare_wifi()
    run("nmcli", "con", "down", HOTSPOT, check=False)
    scan_and_cache(device)
    start_hotspot(device)
    run("systemctl", "reboot")


def update_status(state: str, message: str, version: str) -> None:
    write_json(UPDATE_STATUS, {"state": state, "message": message, "version": version})


def update_clean_stage(version: str) -> None:
    if not re.fullmatch(r"\d+\.\d+\.\d+(?:[-+][A-Za-z0-9.-]+)?", version):
        raise SystemExit("Invalid update version")
    stage = (UPDATE_ROOT / version).resolve()
    if stage.parent != UPDATE_ROOT.resolve():
        raise SystemExit("The update staging path is not permitted")
    if stage.exists():
        shutil.rmtree(stage)


def update_install(version: str, source_text: str, current_version: str) -> None:
    if not re.fullmatch(r"\d+\.\d+\.\d+(?:[-+][A-Za-z0-9.-]+)?", version):
        raise SystemExit("Invalid update version")
    source = pathlib.Path(source_text).resolve()
    expected_parent = (UPDATE_ROOT / version / "source").resolve()
    if source != expected_parent and expected_parent not in source.parents:
        raise SystemExit("The staged update path is not permitted")
    if not (source / "pyproject.toml").is_file() or not (
        source / "deploy" / "bootstrap-pi.sh"
    ).is_file():
        raise SystemExit("The staged USA installer is incomplete")
    update_status("installing", f"Installing USA {version}. The dashboard will restart…", version)
    unit_version = re.sub(r"[^A-Za-z0-9_-]", "-", version)
    run(
        "systemd-run", f"--unit=usa-update-{unit_version}", "--collect",
        str(SELF), "update-install-worker", version, str(source), current_version,
    )


def snapshot_hotspot_timer(backup_dir: pathlib.Path) -> None:
    if pathlib.Path("/etc/systemd/system/usa-setup-hotspot.timer").is_file():
        enabled = run("systemctl", "is-enabled", "--quiet", "usa-setup-hotspot.timer", check=False)
        if enabled.returncode == 0:
            (backup_dir / "setup-hotspot-enabled").touch()


def restore_hotspot_timer(backup_dir: pathlib.Path) -> None:
    # Remove newly introduced units when rolling back to a release without them.
    # Otherwise the new timer would keep invoking the restored old helper.
    run("systemctl", "disable", "--now", "usa-setup-hotspot.timer", check=False)
    run("systemctl", "stop", "usa-setup-hotspot.service", check=False)
    for name in ("usa-setup-hotspot.service", "usa-setup-hotspot.timer"):
        path = pathlib.Path("/etc/systemd/system") / name
        if not (backup_dir / path.relative_to("/")).is_file():
            if name.endswith(".timer"):
                run("systemctl", "disable", name, check=False)
            path.unlink(missing_ok=True)
    run("systemctl", "daemon-reload", check=False)
    if (backup_dir / "setup-hotspot-enabled").is_file():
        run("systemctl", "enable", "--now", "usa-setup-hotspot.timer", check=False)


def update_install_worker(version: str, source_text: str, current_version: str) -> None:
    source = pathlib.Path(source_text).resolve()
    active_venv = pathlib.Path("/opt/skelly-ai/venv")
    rollback_venv = pathlib.Path("/opt/skelly-ai/venv.usa-rollback")
    backup_dir = DATA_DIR / "update-backup"
    backup_files = (
        pathlib.Path("/usr/local/libexec/usa-system-helper"),
        pathlib.Path("/etc/systemd/system/skelly-ai.service"),
        pathlib.Path("/etc/systemd/system/usa-network.service"),
        pathlib.Path("/etc/systemd/system/usa-setup-hotspot.service"),
        pathlib.Path("/etc/systemd/system/usa-setup-hotspot.timer"),
        pathlib.Path("/etc/nginx/sites-available/usa"),
    )
    backup_complete = False
    try:
        if rollback_venv.exists():
            shutil.rmtree(rollback_venv)
        shutil.copytree(active_venv, rollback_venv, symlinks=True)
        if backup_dir.exists():
            shutil.rmtree(backup_dir)
        backup_dir.mkdir(mode=0o700)
        for path in backup_files:
            if path.is_file():
                target = backup_dir / path.relative_to("/")
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(path, target)
        snapshot_hotspot_timer(backup_dir)
        backup_complete = True

        environment = dict(os.environ)
        environment["USA_UPDATE_INSTALL"] = "1"
        service_user = run(
            "systemctl", "show", "skelly-ai.service", "-p", "User", "--value",
            check=False,
        ).stdout.strip()
        if service_user:
            environment["USA_INSTALLING_USER"] = service_user
        result = subprocess.run(
            ["bash", str(source / "deploy" / "bootstrap-pi.sh")],
            cwd=source,
            env=environment,
            text=True,
            capture_output=True,
            timeout=1800,
            check=False,
        )
        if result.returncode:
            raise RuntimeError((result.stderr or result.stdout)[-2000:].strip())

        deadline = time.monotonic() + 60
        observed = ""
        while time.monotonic() < deadline:
            try:
                with urllib.request.urlopen("http://127.0.0.1:8787/api/health", timeout=3) as response:
                    payload = json.loads(response.read().decode("utf-8"))
                    observed = str(payload.get("version") or "")
                    if observed == version:
                        # Verify nginx configuration and the public dashboard
                        # before marking the update successful.
                        nginx_check = run(
                            "nginx", "-t",
                            check=False,
                            timeout=10,
                        )
                        if nginx_check.returncode != 0:
                            raise RuntimeError(
                                "nginx configuration validation failed: "
                                + error_text(nginx_check)
                            )

                        with urllib.request.urlopen(
                            "http://127.0.0.1/",
                            timeout=5,
                        ) as dashboard_response:
                            dashboard_html = dashboard_response.read(262144)
                            if (
                                dashboard_response.status != 200
                                or b"<!doctype html" not in dashboard_html.lower()
                            ):
                                raise RuntimeError(
                                    "nginx dashboard health check failed"
                                )

                        write_json(ROLLBACK_STATE, {
                            "available": True,
                            "previous_version": current_version,
                            "installed_version": version,
                            "created_at": int(time.time()),
                        })
                        update_status(
                            "succeeded",
                            f"USA {version} installed successfully. Previous app files are retained for rollback.",
                            version,
                        )
                        return
            except (OSError, ValueError):
                pass
            time.sleep(2)
        raise RuntimeError(f"The updated service did not report USA {version} (reported {observed or 'nothing'})")
    except Exception as exc:
        run("systemctl", "stop", "skelly-ai.service", check=False)
        if backup_complete and rollback_venv.exists():
            failed_venv = pathlib.Path("/opt/skelly-ai/venv.usa-failed")
            if failed_venv.exists():
                shutil.rmtree(failed_venv)
            if active_venv.exists():
                active_venv.rename(failed_venv)
            rollback_venv.rename(active_venv)
        for path in backup_files:
            backup = backup_dir / path.relative_to("/")
            if backup.is_file():
                path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(backup, path)
        if backup_complete:
            restore_hotspot_timer(backup_dir)
        else:
            run("systemctl", "daemon-reload", check=False)
        run("systemctl", "restart", "nginx.service", check=False)
        run("systemctl", "restart", "skelly-ai.service", check=False)
        update_status(
            "failed",
            f"USA {version} failed to install; USA {current_version} was restored. {str(exc)[:500]}",
            version,
        )


def update_rollback(current_version: str) -> None:
    try:
        payload = json.loads(ROLLBACK_STATE.read_text("utf-8"))
    except (OSError, ValueError) as exc:
        raise SystemExit("No rollback information is available") from exc
    previous = str(payload.get("previous_version") or "").strip()
    installed = str(payload.get("installed_version") or "").strip()
    if not payload.get("available") or installed != current_version or not re.fullmatch(r"\d+\.\d+\.\d+(?:[-+][A-Za-z0-9.-]+)?", previous):
        raise SystemExit("No previous USA version is available for rollback")
    rollback_venv = pathlib.Path("/opt/skelly-ai/venv.usa-rollback")
    backup_dir = DATA_DIR / "update-backup"
    if not rollback_venv.is_dir() or not backup_dir.is_dir():
        raise SystemExit("The retained rollback files are incomplete")
    update_status("rolling_back", f"Rolling back USA {current_version} to {previous}. The dashboard will restart…", previous)
    unit_version = re.sub(r"[^A-Za-z0-9_-]", "-", previous)
    run(
        "systemd-run", f"--unit=usa-rollback-{unit_version}", "--collect",
        str(SELF), "update-rollback-worker", current_version, previous,
    )


def update_rollback_worker(current_version: str, previous_version: str) -> None:
    active_venv = pathlib.Path("/opt/skelly-ai/venv")
    rollback_venv = pathlib.Path("/opt/skelly-ai/venv.usa-rollback")
    forward_venv = pathlib.Path("/opt/skelly-ai/venv.usa-forward")
    backup_dir = DATA_DIR / "update-backup"
    forward_backup = DATA_DIR / "update-forward-backup"
    backup_files = (
        pathlib.Path("/usr/local/libexec/usa-system-helper"),
        pathlib.Path("/etc/systemd/system/skelly-ai.service"),
        pathlib.Path("/etc/systemd/system/usa-network.service"),
        pathlib.Path("/etc/systemd/system/usa-setup-hotspot.service"),
        pathlib.Path("/etc/systemd/system/usa-setup-hotspot.timer"),
        pathlib.Path("/etc/nginx/sites-available/usa"),
    )
    swapped = False
    try:
        if forward_venv.exists():
            shutil.rmtree(forward_venv)
        if forward_backup.exists():
            shutil.rmtree(forward_backup)
        forward_backup.mkdir(mode=0o700)
        for path in backup_files:
            if path.is_file():
                target = forward_backup / path.relative_to("/")
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(path, target)

        snapshot_hotspot_timer(forward_backup)
        run("systemctl", "stop", "skelly-ai.service", check=False)
        active_venv.rename(forward_venv)
        rollback_venv.rename(active_venv)
        swapped = True
        for path in backup_files:
            backup = backup_dir / path.relative_to("/")
            if backup.is_file():
                path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(backup, path)
        restore_hotspot_timer(backup_dir)
        run("systemctl", "restart", "nginx.service", check=False)
        run("systemctl", "restart", "skelly-ai.service", check=False)

        deadline = time.monotonic() + 60
        observed = ""
        while time.monotonic() < deadline:
            try:
                with urllib.request.urlopen("http://127.0.0.1:8787/api/health", timeout=3) as response:
                    payload = json.loads(response.read().decode("utf-8"))
                    observed = str(payload.get("version") or "")
                    if observed == previous_version:
                        write_json(ROLLBACK_STATE, {
                            "available": False,
                            "previous_version": None,
                            "installed_version": previous_version,
                            "rolled_back_from": current_version,
                            "rolled_back_at": int(time.time()),
                        })
                        update_status(
                            "rolled_back",
                            f"USA rolled back successfully from {current_version} to {previous_version}. Saved settings and credentials were preserved.",
                            previous_version,
                        )
                        shutil.rmtree(forward_venv, ignore_errors=True)
                        shutil.rmtree(forward_backup, ignore_errors=True)
                        return
            except (OSError, ValueError):
                pass
            time.sleep(2)
        raise RuntimeError(f"The restored service did not report USA {previous_version} (reported {observed or 'nothing'})")
    except Exception as exc:
        run("systemctl", "stop", "skelly-ai.service", check=False)
        if swapped:
            failed_rollback = pathlib.Path("/opt/skelly-ai/venv.usa-rollback-failed")
            if failed_rollback.exists():
                shutil.rmtree(failed_rollback)
            if active_venv.exists():
                active_venv.rename(failed_rollback)
            if forward_venv.exists():
                forward_venv.rename(active_venv)
            if failed_rollback.exists() and not rollback_venv.exists():
                failed_rollback.rename(rollback_venv)
        for path in backup_files:
            forward = forward_backup / path.relative_to("/")
            if forward.is_file():
                path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(forward, path)
        if swapped:
            restore_hotspot_timer(forward_backup)
        else:
            run("systemctl", "daemon-reload", check=False)
        run("systemctl", "restart", "nginx.service", check=False)
        run("systemctl", "restart", "skelly-ai.service", check=False)
        update_status(
            "failed",
            f"Rollback to USA {previous_version} failed; USA {current_version} was restored. {str(exc)[:500]}",
            current_version,
        )





def _configured_audio_service_user() -> str:
    # Authorization comes from systemd's root-owned unit, never SUDO_USER/USER/HOME.
    result = run("systemctl", "show", "skelly-ai.service", "-p", "User", "--value", check=False)
    user = result.stdout.strip()
    if result.returncode or not user or "\n" in user or "\x00" in user:
        raise SystemExit("Configured USA audio service user is unavailable")
    try:
        account = pwd.getpwuid(int(user)) if user.isdecimal() else pwd.getpwnam(user)
    except (KeyError, ValueError):
        raise SystemExit("Configured USA audio service user is unavailable") from None
    if account.pw_uid == 0:
        raise SystemExit("USA audio service must use a non-root account")
    return account.pw_name


def _audio_role_users() -> tuple[str, set[str]]:
    service = _configured_audio_service_user()
    return service, {service}


def _authorize_audio_session(user: str) -> None:
    if user not in _audio_role_users()[1]:
        raise SystemExit("Unsupported audio session")


def _audio_competitor(target: str) -> str | None:
    _, users = _audio_role_users()
    if target not in users:
        raise SystemExit("Unsupported audio session")
    return next((user for user in users if user != target), None)


def audio_session_prepare(session_user: str | None = None) -> None:
    """Start only configured sessions; policy installation belongs to bootstrap."""
    session_user = session_user or _configured_audio_service_user()
    uid, env = _audio_session_env(session_user, require_runtime=False)
    run("loginctl", "enable-linger", session_user, check=False)
    run("systemctl", "start", f"user@{uid}.service", check=False)
    bus = pathlib.Path(f"/run/user/{uid}/bus")
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline and not bus.exists():
        time.sleep(0.25)
    if not bus.exists():
        raise SystemExit("USA audio runtime is unavailable; check the service user manager and lingering")
    _audio_session_env(session_user)
    # Bootstrap installs headless policy as part of the application update.
    # Do not write root-owned configuration through user-controlled home paths.
    run(
        "runuser", "-u", session_user, "--", *env,
        "systemctl", "--user", "enable", "--now",
        "pipewire.socket", "pipewire-pulse.socket", "wireplumber.service",
        check=True, timeout=20,
    )

def _audio_session_env(session_user: str, *, require_runtime: bool = True) -> tuple[str, list[str]]:
    _authorize_audio_session(session_user)
    try:
        account = pwd.getpwnam(session_user)
    except KeyError:
        raise SystemExit("Audio session user is unavailable") from None
    if account.pw_uid == 0:
        raise SystemExit("Root audio sessions are not supported")
    uid = str(account.pw_uid)
    runtime = f"/run/user/{uid}"
    runtime_path = pathlib.Path(runtime)
    if require_runtime and not runtime_path.exists():
        raise SystemExit("USA audio runtime is unavailable; prepare the service user session first")
    if runtime_path.exists():
        info = runtime_path.lstat()
        if info.st_uid != account.pw_uid or not stat.S_ISDIR(info.st_mode) or info.st_mode & 0o077:
            raise SystemExit("Audio runtime directory has unsafe ownership or permissions")
        for name in ("bus", "pipewire-0", "pulse/native"):
            socket = runtime_path / name
            if socket.exists():
                info = socket.lstat()
                if info.st_uid != account.pw_uid or not stat.S_ISSOCK(info.st_mode):
                    raise SystemExit("Audio session socket has unsafe ownership or type")
    return uid, [
        "env", f"HOME={account.pw_dir}", f"USER={session_user}", f"LOGNAME={session_user}",
        f"XDG_RUNTIME_DIR={runtime}", f"DBUS_SESSION_BUS_ADDRESS=unix:path={runtime}/bus",
        f"PULSE_SERVER=unix:{runtime}/pulse/native",
    ]


def audio_session_pause_competitor(target_session: str) -> None:
    """Compatibility action: prepare only USA; never stop another user."""
    audio_session_prepare(target_session)


def audio_session_resume_competitor(target_session: str) -> None:
    _authorize_audio_session(target_session)
    # No other account was stopped. Restarting another Bluetooth monitor would
    # recreate the ownership race this compatibility action used to introduce.


def audio_session_recover(target_session: str) -> None:
    audio_session_prepare(target_session)
    _, env = _audio_session_env(target_session)
    result = run("runuser", "-u", target_session, "--", *env,
                 "systemctl", "--user", "restart", "wireplumber.service",
                 check=False, timeout=20)
    if result.returncode:
        raise SystemExit("USA WirePlumber could not restart; check the service user audio session")


def audio_session_diagnose(target_session: str) -> None:
    uid, _ = _audio_session_env(target_session)
    result = run("ps", "-eo", "uid=,comm=", check=False, timeout=10)
    if result.returncode:
        raise SystemExit("Unable to inspect audio ownership; check USA WirePlumber and Bluetooth monitor configuration")
    competing = {fields[0] for line in result.stdout.splitlines()
                 if len(fields := line.split()) == 2 and fields[1] == "wireplumber"
                 and fields[0].isdigit() and fields[0] != uid}
    if competing:
        # Process presence is evidence of possible contention, not proof of
        # ownership. Do not name accounts or stop unrelated audio services.
        raise SystemExit("Speaker is connected but USA has no Bluetooth audio sink. Another account runs WirePlumber; possible audio ownership conflict. Review the other account's Bluetooth monitor policy; its services were left running.")
    raise SystemExit("Speaker is connected but USA has no Bluetooth audio sink. Check USA WirePlumber Bluetooth monitor, libspa Bluetooth support and speaker audio profile.")


def audio_session_exec(program: str, arguments: list[str]) -> None:
    """Execute an allowlisted PipeWire client in an explicitly allowlisted user session."""
    session_user = _configured_audio_service_user()
    if len(arguments) >= 2 and arguments[0] == "--session":
        session_user = arguments[1]
        arguments = arguments[2:]
    _authorize_audio_session(session_user)
    if program not in {"wpctl", "pw-play"}:
        raise SystemExit("Unsupported audio program")
    if program == "wpctl":
        if not arguments or arguments[0] not in {"status", "inspect", "set-default", "set-volume", "get-volume", "set-mute"}:
            raise SystemExit("Unsupported wpctl action")
    else:
        allowed_flags = {"--target", "--raw", "--rate", "--channels", "--format"}
        index = 0
        while index < len(arguments):
            item = arguments[index]
            if item == "-" or item.startswith("/tmp/skelly-"):
                index += 1
                continue
            if item not in allowed_flags:
                raise SystemExit("Unsupported pw-play argument")
            if item == "--raw":
                index += 1
                continue
            if index + 1 >= len(arguments):
                raise SystemExit("Missing pw-play argument value")
            value = arguments[index + 1]
            if item == "--target" and not re.fullmatch(r"[A-Za-z0-9_.:-]+", value):
                raise SystemExit("Invalid PipeWire target")
            if item in {"--rate", "--channels"} and not value.isdigit():
                raise SystemExit("Invalid numeric pw-play argument")
            if item == "--format" and value not in {"s16", "s16le"}:
                raise SystemExit("Unsupported pw-play format")
            index += 2
    # Ensure the selected session exists.  Only dadtech receives USA's custom
    # WirePlumber policy; skelly-ai is merely started/enabled so its existing
    # Soundcore ownership is preserved.
    audio_session_prepare(session_user)
    _, env = _audio_session_env(session_user)
    env += [program, *arguments]
    os.execvp("runuser", ["runuser", "-u", session_user, "--", *env])

def dispatch_action() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Missing action")
    action = sys.argv[1]
    if action == "audio-session-prepare":
        args = sys.argv[2:]
        session_user = _configured_audio_service_user()
        if len(args) == 2 and args[0] == "--session":
            session_user = args[1]
        elif args:
            raise SystemExit("Unsupported audio-session-prepare arguments")
        audio_session_prepare(session_user)
    elif action in {"audio-session-recover", "audio-session-diagnose"}:
        args = sys.argv[2:]
        if len(args) != 2 or args[0] != "--session":
            raise SystemExit("Unsupported audio session recovery arguments")
        if action == "audio-session-recover":
            audio_session_recover(args[1])
        else:
            audio_session_diagnose(args[1])
    elif action in {"audio-session-pause-competitor", "audio-session-resume-competitor"}:
        args = sys.argv[2:]
        if len(args) != 2 or args[0] != "--session":
            raise SystemExit("Unsupported audio session ownership arguments")
        if action == "audio-session-pause-competitor":
            audio_session_pause_competitor(args[1])
        else:
            audio_session_resume_competitor(args[1])
    elif action == "audio-wpctl": audio_session_exec("wpctl", sys.argv[2:])
    elif action == "audio-pw-play": audio_session_exec("pw-play", sys.argv[2:])
    elif action == "console-network-status" and len(sys.argv) == 2:
        from usa_network import status
        payload = status(run)
        try:
            state = json.loads(STATE.read_text("utf-8"))
        except (OSError, ValueError):
            state = {}
        payload["setup_complete"] = isinstance(state, dict) and state.get("wizard_complete") is True
        payload["networks"] = cached_networks()
        print(json.dumps(payload))
    elif action in {"console-wifi-scan", "console-wifi-connect"} and len(sys.argv) == 2:
        try:
            state = json.loads(STATE.read_text("utf-8"))
        except (OSError, ValueError):
            state = {}
        if not isinstance(state, dict):
            raise SystemExit("Setup state unavailable; use the dashboard")
        if state.get("wizard_complete") is True:
            raise SystemExit("Setup is complete; use the dashboard to change networking")
        if action == "console-wifi-scan":
            device = prepare_wifi()
            was_hotspot = hotspot_active()
            try:
                if was_hotspot:
                    run("nmcli", "--wait", "3", "con", "down", HOTSPOT, check=False, timeout=5)
                networks = scan_and_cache(device, attempts=1)
            finally:
                if was_hotspot:
                    start_hotspot(device, attempts=1)
            print(json.dumps({"networks": networks}))
        else:
            payload = json.loads(sys.stdin.readline(2048))
            if not isinstance(payload, dict) or not isinstance(payload.get("ssid"), str) or not isinstance(payload.get("password"), str):
                raise SystemExit("Invalid Wi-Fi setup request")
            wifi_connect(payload["ssid"], payload["password"])
            state.update({"network_choice_made": True, "network_mode": "home"})
            write_json(STATE, state)
            print(json.dumps({"scheduled": True}))
    elif action == "network-boot": network_boot()
    elif action == "network-setup-check" and len(sys.argv) == 2: maintain_setup_hotspot()
    elif action == "bluetooth-prepare": prepare_bluetooth()
    elif action == "wifi-list": wifi_list()
    elif action == "wifi-refresh": wifi_refresh()
    elif action == "wifi-rescan-worker": wifi_rescan_worker()
    elif action == "wifi-connect" and len(sys.argv) == 3: wifi_connect(sys.argv[2], sys.stdin.readline().rstrip("\n"))
    elif action == "wifi-switch-worker": wifi_switch_worker()
    elif action == "wifi-status": wifi_status()
    elif action == "wifi-hotspot": wifi_hotspot()
    elif action == "wifi-hotspot-worker": wifi_hotspot_worker()
    elif action == "ssh-status":
        active = run("systemctl", "is-active", "--quiet", "ssh.service", check=False).returncode == 0
        print("enabled" if active else "disabled")
    elif action == "ssh-enable" and len(sys.argv) == 3 and sys.argv[2] in {"temporary", "persistent"}:
        ssh_enable(sys.argv[2], sys.stdin.readline().rstrip("\n"))
    elif action == "ssh-disable": ssh_disable()
    elif action == "first-boot-reset": first_boot_reset()
    elif action == "first-boot-reset-worker": first_boot_reset_worker()
    elif action == "update-clean-stage" and len(sys.argv) == 3:
        update_clean_stage(sys.argv[2])
    elif action == "update-install" and len(sys.argv) == 5:
        update_install(sys.argv[2], sys.argv[3], sys.argv[4])
    elif action == "update-install-worker" and len(sys.argv) == 5:
        update_install_worker(sys.argv[2], sys.argv[3], sys.argv[4])
    elif action == "update-rollback" and len(sys.argv) == 3:
        update_rollback(sys.argv[2])
    elif action == "update-rollback-worker" and len(sys.argv) == 4:
        update_rollback_worker(sys.argv[2], sys.argv[3])
    elif action in {"service-restart", "reboot", "shutdown"}:
        command = {
            "service-restart": ["systemctl", "restart", "skelly-ai.service"],
            "reboot": ["systemctl", "reboot"],
            "shutdown": ["systemctl", "poweroff"],
        }[action]
        run("systemd-run", f"--unit=usa-dashboard-{action}-{os.getpid()}", "--on-active=2s", *command)
    else:
        raise SystemExit("Unsupported action")


def main() -> None:
    network_actions = {
        "network-boot", "network-setup-check", "console-wifi-connect", "console-wifi-scan",
        "wifi-connect", "wifi-switch-worker",
        "wifi-hotspot-worker", "wifi-rescan-worker", "first-boot-reset-worker",
    }
    action = sys.argv[1] if len(sys.argv) > 1 else ""
    if action not in network_actions:
        dispatch_action()
        return
    # Serialize the timer with intentional handoffs/rescans on the single radio.
    with open("/run/lock/usa-network.lock", "a") as lock:
        deadline = time.monotonic() + 10
        while True:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if action == "network-setup-check":
                    return
                if time.monotonic() >= deadline:
                    raise SystemExit("Network setup is busy; retry shortly")
                time.sleep(0.1)
        dispatch_action()


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as exc:
        raise SystemExit(error_text(exc)) from None
    except subprocess.TimeoutExpired as exc:
        raise SystemExit("System command timed out; retry or inspect the beta report") from None
