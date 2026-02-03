import os
import re
import time
from typing import Dict, Optional, Tuple

from utils import SteamPathFinder, VdfParser

# Steam Docs
STATE_UPDATE_RUNNING = 256
STATE_UPDATE_PAUSED = 512
STATE_UPDATE_STARTED = 1024
STATE_UNINSTALLING = 2048
STATE_DOWNLOADING = 1048576


class DownloadMonitor:
    def __init__(self) -> None:
        self.steam_path: str = SteamPathFinder.get_steam_path()
        self.log_path: str = SteamPathFinder.get_log_path(self.steam_path)
        self.library_folders: list[str] = SteamPathFinder.get_library_folders(self.steam_path)

    def _find_downloading_apps(self) -> Dict[str, Dict[str, str]]:
        downloading_apps: Dict[str, Dict[str, str]] = {}

        for folder in self.library_folders:
            for file in os.listdir(folder):
                if file.startswith("appmanifest_") and file.endswith(".acf"):
                    acf_path = os.path.join(folder, file)
                    data = VdfParser.parse(acf_path)
                    app_state = data.get("AppState", {})

                    appid = app_state.get("appid")
                    name = app_state.get("name")
                    state_flags = int(app_state.get("StateFlags", "0"))

                    if appid and name:
                        status = "Not downloading"

                        if state_flags & STATE_UPDATE_RUNNING:
                            status = "Updating"
                        elif state_flags & STATE_UPDATE_PAUSED:
                            status = "On pause"
                        elif state_flags & STATE_UPDATE_STARTED:
                            status = "Update started"
                        elif state_flags & STATE_UNINSTALLING:
                            status = "Uninstalling"
                        elif state_flags & STATE_DOWNLOADING:
                            status = "Downloading"

                        if status != "Not downloading":
                            downloading_apps[appid] = {"name": name, "status": status}

        return downloading_apps

    def _get_download_speed(self) -> Optional[float]:
        if not os.path.exists(self.log_path):
            return None

        with open(self.log_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()[-100:]
        for line in reversed(lines):
            match = re.search(r"Current download rate: (\d+\.\d+) Mbps", line)
            if match:
                return float(match.group(1))

        return None

    def monitor(self, duration_minutes: int = 5, interval_seconds: int = 60) -> None:
        for _ in range(duration_minutes):
            apps = self._find_downloading_apps()
            speed = self._get_download_speed()

            if not apps:
                print("No active downloads.")
            else:
                for appid, info in apps.items():
                    status = info['status']
                    name = info['name']
                    speed_str = f"{speed:.2f} Mbps" if speed is not None else "Unknown"
                    print(f"Game: {name} (AppID: {appid}) | Status: {status} | Speed: {speed_str}")

            time.sleep(interval_seconds)