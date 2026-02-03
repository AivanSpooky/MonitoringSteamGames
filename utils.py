import os
import re
import winreg
from typing import Dict, List, Optional, Any


class SteamPathFinder:
    @staticmethod
    def get_steam_path() -> str:
        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam")
            steam_path, _ = winreg.QueryValueEx(key, "SteamPath")
            winreg.CloseKey(key)
            return steam_path.replace('/', '\\')
        except FileNotFoundError:
            raise RuntimeError("Steam not downloaded or path was not found")

    @staticmethod
    def get_log_path(steam_path: str) -> str:
        return os.path.join(steam_path, "logs", "content_log.txt")

    @staticmethod
    def get_library_folders(steam_path: str) -> List[str]:
        vdf_path = os.path.join(steam_path, "steamapps", "libraryfolders.vdf")
        if not os.path.exists(vdf_path):
            raise FileNotFoundError("libraryfolders.vdf not found.")

        data = VdfParser.parse(vdf_path)
        library_folders = [os.path.join(steam_path, "steamapps")]

        library_data = data.get("libraryfolders", {})
        for key in library_data:
            if key.isdigit():
                path = library_data[key].get("path")
                if path:
                    library_folders.append(os.path.join(path.replace('/', '\\'), "steamapps"))

        return library_folders


class VdfParser:
    @staticmethod
    def parse(file_path: str) -> Dict[str, Any]:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        data: Dict[str, Any] = {}
        stack: List[Dict[str, Any]] = [data]
        key = None

        for line in lines:
            line = line.strip()
            if not line or line.startswith('//'):
                continue
            match = re.match(r'"([^"]+)"\s+"([^"]+)"', line)
            if match:
                key, value = match.groups()
                stack[-1][key] = value
                key = None
                continue
            else:
                match_key = re.match(r'"([^"]+)"', line)
                if match_key:
                    key = match_key.group(1)
                    continue
            if line == '{':
                if key:
                    new_dict: Dict[str, Any] = {}
                    stack[-1][key] = new_dict
                    stack.append(new_dict)
                    key = None
            elif line == '}':
                if stack:
                    stack.pop()
                else:
                    print(f"Extra close-bracket in file {file_path}")

        return data