"""Download the dictionaries of rime-ice and the LXGW WenKai font.

Usage: python scripts/update_assets.py [DICT_REF] [FONT_TAG]

DICT_REF is a branch, tag or commit of https://github.com/iDvel/rime-ice
(default: main). FONT_TAG is a release tag of
https://github.com/lxgw/LxgwWenkai (default: latest release).
"""

import json
import sys
import urllib.request
from pathlib import Path

DICT_REPO = "iDvel/rime-ice"
DICTS = [
    "cn_dicts/8105",
    "cn_dicts/base",
    "cn_dicts/ext",
    "cn_dicts/tencent",
    "cn_dicts/others",
    "en_dicts/en",
    "en_dicts/en_ext",
]
FONT_REPO = "lxgw/LxgwWenkai"
FONT_FILE = "LXGWWenKai-Medium.ttf"
ROOT = Path(__file__).resolve().parent.parent


def download(url: str, target: Path) -> None:
    print(f"{url} -> {target}")
    target.parent.mkdir(exist_ok=True)
    with urllib.request.urlopen(url) as resp:
        target.write_bytes(resp.read())


def latest_font_tag() -> str:
    url = f"https://api.github.com/repos/{FONT_REPO}/releases/latest"
    with urllib.request.urlopen(url) as resp:
        return json.load(resp)["tag_name"]


def main() -> None:
    dict_ref = sys.argv[1] if len(sys.argv) > 1 else "main"
    font_tag = sys.argv[2] if len(sys.argv) > 2 else latest_font_tag()
    for name in DICTS:
        download(
            f"https://raw.githubusercontent.com/{DICT_REPO}/{dict_ref}/{name}.dict.yaml",
            ROOT / f"{name}.dict.yaml",
        )
    download(
        f"https://github.com/{FONT_REPO}/releases/download/{font_tag}/{FONT_FILE}",
        ROOT / "fonts" / FONT_FILE,
    )
    download(
        f"https://raw.githubusercontent.com/{FONT_REPO}/{font_tag}/OFL.txt",
        ROOT / "fonts" / "OFL.txt",
    )


if __name__ == "__main__":
    main()
