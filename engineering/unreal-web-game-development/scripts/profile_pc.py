#!/usr/bin/env python3
"""Inspect a native Windows development PC; optionally refresh a private local JSON profile."""
import argparse
from datetime import datetime, timezone
import json
import os
import platform
import re
import shutil
import subprocess
import tempfile
import time
import xml.etree.ElementTree as ET
from pathlib import Path

PS = r"""
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$os = Get-CimInstance Win32_OperatingSystem
$cs = Get-CimInstance Win32_ComputerSystem
$cpu = @(Get-CimInstance Win32_Processor | Select-Object Name,NumberOfCores,NumberOfLogicalProcessors,MaxClockSpeed)
$gpu = @(Get-CimInstance Win32_VideoController | Select-Object Name,DriverVersion,DriverDate,VideoProcessor,Status)
[pscustomobject]@{
  os = [pscustomobject]@{caption=$os.Caption;version=$os.Version;build=$os.BuildNumber;architecture=$os.OSArchitecture}
  memory = [pscustomobject]@{total_bytes=$cs.TotalPhysicalMemory;available_kib=$os.FreePhysicalMemory}
  cpu = $cpu
  adapters_cim = $gpu
} | ConvertTo-Json -Depth 6 -Compress
"""

def error_kind(exc):
    return type(exc).__name__

def read_dxdiag(root):
    fields = {
        "CardName": "name", "Manufacturer": "manufacturer",
        "ChipType": "chip", "DedicatedMemory": "dedicated_memory_reported",
        "SharedMemory": "shared_memory_reported", "DisplayMemory": "display_memory_reported",
        "DriverVersion": "driver_version", "DriverModel": "driver_model",
        "FeatureLevels": "feature_levels", "DDIVersion": "ddi_version",
        "CurrentMode": "current_mode"
    }
    # Namespace stripping allows both plain and namespaced XML.
    for element in root.iter():
        element.tag = element.tag.rsplit("}", 1)[-1]
    adapters = []
    for display in root.findall(".//DisplayDevice"):
        record = {key: (display.findtext(tag) or "").strip() or None
                  for tag, key in fields.items()}
        for name in ("dedicated", "shared"):
            # Normalize only clearly marked MB/GB/MiB/GiB numbers.
            value = record[name + "_memory_reported"] or ""
            match = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*(MB|GB|MiB|GiB)\s*", value, re.I)
            if match:
                unit = match.group(2).lower()
                record[name + "_mib_approx"] = round(float(match.group(1)) * (1024 if unit in ("gb", "gib") else 1))
            else:
                record[name + "_mib_approx"] = None
        adapters.append(record)
    return adapters

def dxdiag_probe():
    # dxdiag may background itself; wait for valid XML instead of trusting exit time.
    with tempfile.TemporaryDirectory(prefix="ue-profile-") as temporary:
        target = Path(temporary) / "dxdiag.xml"
        exe = shutil.which("dxdiag.exe") or str(Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "dxdiag.exe")
        result = subprocess.run([exe, "/whql:off", "/x", str(target)],
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
        deadline = time.monotonic() + 45
        while time.monotonic() < deadline:
            try:
                if target.exists():
                    data = read_dxdiag(ET.parse(target).getroot())
                    if data:
                        return data, None
            except (OSError, ET.ParseError):
                pass
            time.sleep(1)
        return [], f"No complete adapter report (dxdiag exit code {result.returncode})"

def disk_stats(path):
    usage = shutil.disk_usage(path)
    return {"total_bytes": usage.total, "free_bytes": usage.free}

def profile(project_dir, skip_dxdiag=False):
    if platform.system() != "Windows":
        return {
            "status": "unsupported_host",
            "host_os": platform.system(),
            "message": "Run on the native Windows development PC; do not substitute cloud/WSL specs."
        }
    data = {"status": "partial", "source": "native Windows", "errors": [],
            "project_volume": None, "system_volume": None, "cim": None,
            "adapters_dxdiag": [], "dxdiag_status": "not_run"}
    try:
        data["project_volume"] = disk_stats(project_dir)
    except OSError as exc:
        data["errors"].append("project disk: " + error_kind(exc))
    try:
        data["system_volume"] = disk_stats(os.environ.get("SystemDrive", "C:") + "\\")
    except OSError as exc:
        data["errors"].append("system disk: " + error_kind(exc))
    try:
        ps = shutil.which("powershell.exe") or shutil.which("pwsh.exe")
        if not ps:
            raise FileNotFoundError("PowerShell not available")
        completed = subprocess.run([ps, "-NoProfile", "-NonInteractive", "-Command",
                                    "[Console]::OutputEncoding = [System.Text.Encoding]::UTF8; " + PS],
                                   capture_output=True, timeout=45, check=True)
        data["cim"] = json.loads(completed.stdout.decode("utf-8-sig"))
    except (OSError, subprocess.SubprocessError, UnicodeError, ValueError) as exc:
        data["errors"].append("CIM: " + error_kind(exc))
    if not skip_dxdiag:
        try:
            data["adapters_dxdiag"], error = dxdiag_probe()
            data["dxdiag_status"] = "reported" if data["adapters_dxdiag"] else "unavailable"
            if error:
                data["errors"].append(error)
        except (OSError, subprocess.SubprocessError) as exc:
            data["dxdiag_status"] = "unavailable"
            data["errors"].append("DXDiag: " + error_kind(exc))
    if data["cim"] and data["project_volume"] and data["adapters_dxdiag"]:
        data["status"] = "reported"
    data["notes"] = [
        "Reported capabilities are not a live editor or browser compatibility test.",
        "DXDiag memory units are approximate. Confirm GPU dedicated memory and actual Editor adapter; shared memory is not dedicated VRAM.",
        "Inspect engine Build.version, Visual Studio toolchain and SDK separately using the hardware/editor reference."
    ]
    return data

def default_profile_path():
    if platform.system() == "Windows":
        root = Path(os.environ.get("LOCALAPPDATA") or (Path.home() / "AppData" / "Local"))
    else:
        root = Path(os.environ.get("XDG_CONFIG_HOME") or (Path.home() / ".config"))
    return root / "AgentSkills" / "unreal-web-game-development" / "environment-profile.json"

def save_profile(report, path, observed_at=None):
    # Only save a real Windows observation; never overwrite a developer's
    # Windows profile with a cloud/WSL report. Tests use synthetic Windows reports.
    if report.get("source") != "native Windows" or report.get("status") not in ("reported", "partial"):
        raise ValueError("Only native Windows hardware observations may be saved.")
    path = Path(path).expanduser().resolve()
    if any((parent / ".git").is_file() or (parent / ".git" / "HEAD").is_file() for parent in path.parents):
        raise ValueError("Profile must live outside a Git checkout.")
    if path.exists() and not path.is_file():
        raise ValueError("Profile target must be a file.")
    original = path.read_bytes() if path.exists() else None
    if original is None:
        data = {"schema_version": 1, "hardware": {}, "toolchain": {},
                "preferences": {}, "projects": {}}
    else:
        data = json.loads(original.decode("utf-8-sig"))
        if not isinstance(data, dict) or data.get("schema_version") != 1:
            raise ValueError("Unrecognized environment profile schema; preserve it and reconcile manually.")
        for section in ("hardware", "toolchain", "preferences", "projects"):
            if not isinstance(data.setdefault(section, {}), dict):
                raise ValueError("Invalid profile section; preserve original and reconcile manually.")
    observed_at = observed_at or datetime.now(timezone.utc).isoformat()
    observation = {"observed_at_utc": observed_at, "report": report}
    data["hardware"]["latest_observation"] = observation
    if report["status"] == "reported":
        data["hardware"]["last_complete_observation"] = observation
    data["updated_at_utc"] = observed_at
    path.parent.mkdir(parents=True, exist_ok=True)
    # Atomic replacement in the same directory. Existing settings are preserved;
    # malformed data or a changed source is never silently overwritten.
    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n",
                                         dir=path.parent, prefix=".profile-", suffix=".tmp",
                                         delete=False) as handle:
            temporary_path = Path(handle.name)
            json.dump(data, handle, indent=2, ensure_ascii=False)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        if path.exists() != (original is not None) or (original is not None and path.read_bytes() != original):
            raise ValueError("Profile changed while saving; reread and retry.")
        os.replace(temporary_path, path)
        temporary_path = None
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
    return path

def self_test():
    xml = """<DxDiag><DisplayDevices>
        <DisplayDevice><CardName>Integrated</CardName><DedicatedMemory>128 MB</DedicatedMemory>
         <SharedMemory>7999 MB</SharedMemory><FeatureLevels>12_1, 12_0</FeatureLevels></DisplayDevice>
        <DisplayDevice><CardName>Discrete</CardName><DedicatedMemory>8 GB</DedicatedMemory>
         <DriverModel>WDDM 3.0</DriverModel></DisplayDevice>
        <DisplayDevice><CardName>Unknown</CardName><DedicatedMemory>n/a</DedicatedMemory></DisplayDevice>
        </DisplayDevices></DxDiag>"""
    devices = read_dxdiag(ET.fromstring(xml))
    assert len(devices) == 3
    assert devices[0]["dedicated_mib_approx"] == 128 and devices[0]["shared_mib_approx"] == 7999
    assert devices[0]["feature_levels"] == "12_1, 12_0"
    assert devices[1]["dedicated_mib_approx"] == 8192
    assert devices[1]["driver_model"] == "WDDM 3.0"
    assert devices[2]["dedicated_mib_approx"] is None
    assert read_dxdiag(ET.fromstring("<DxDiag/>")) == []
    if platform.system() != "Windows":
        assert profile(".")["status"] == "unsupported_host"
    with tempfile.TemporaryDirectory(prefix="ue-profile-test-") as temporary:
        target = Path(temporary) / "private" / "environment-profile.json"
        full = {"source": "native Windows", "status": "reported", "adapters_dxdiag": devices}
        save_profile(full, target, "2026-01-01T00:00:00+00:00")
        stored = json.loads(target.read_text(encoding="utf-8"))
        assert stored["hardware"]["last_complete_observation"]["report"] == full
        stored["preferences"]["target_fps"] = 30
        stored["projects"]["sample"] = {"tracker": "Jira"}
        stored["toolchain"]["engine_version"] = "example"
        target.write_text(json.dumps(stored), encoding="utf-8")
        partial = {"source": "native Windows", "status": "partial", "adapters_dxdiag": []}
        save_profile(partial, target, "2026-01-02T00:00:00+00:00")
        refreshed = json.loads(target.read_text(encoding="utf-8"))
        assert refreshed["hardware"]["latest_observation"]["report"] == partial
        assert refreshed["hardware"]["last_complete_observation"]["report"] == full
        assert refreshed["preferences"]["target_fps"] == 30
        assert refreshed["projects"]["sample"]["tracker"] == "Jira"
        assert refreshed["toolchain"]["engine_version"] == "example"
        old = target.read_bytes()
        try:
            save_profile({"status": "unsupported_host"}, target)
        except ValueError:
            pass
        else:
            raise AssertionError("unsupported host was saved")
        assert target.read_bytes() == old
        target.write_text("not valid json", encoding="utf-8")
        try:
            save_profile(full, target)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid profile was overwritten")
        assert target.read_text(encoding="utf-8") == "not valid json"
        repo = Path(temporary) / "repo"
        (repo / ".git").mkdir(parents=True)
        (repo / ".git" / "HEAD").write_text("ref: refs/heads/main", encoding="utf-8")
        try:
            save_profile(full, repo / "profile.json")
        except ValueError:
            pass
        else:
            raise AssertionError("Git checkout accepted private profile")
    print("Profile parser, host discrimination, and private profile persistence tests passed.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-dir", default=".", help="Existing project/build volume directory")
    parser.add_argument("--skip-dxdiag", action="store_true", help="Fast CIM-only query; VRAM/feature levels may remain unknown")
    parser.add_argument("--save", action="store_true", help="Refresh private local environment profile")
    parser.add_argument("--profile-path", type=Path, default=None, help="Approved private local profile path outside any Git checkout")
    parser.add_argument("--show-profile-path", action="store_true", help="Print profile path without probing hardware")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
    elif args.show_profile_path:
        print(args.profile_path or default_profile_path())
    else:
        report = profile(args.project_dir, args.skip_dxdiag)
        if args.save:
            try:
                path = save_profile(report, args.profile_path or default_profile_path())
                report["profile_save"] = {"status": "saved", "path": str(path)}
            except (OSError, ValueError) as exc:
                report["profile_save"] = {"status": "not_saved", "error": error_kind(exc)}
                print(json.dumps(report, indent=2, default=str))
                raise SystemExit(2)
        print(json.dumps(report, indent=2, default=str))
