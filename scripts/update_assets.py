"""Download the dictionaries and the mixed Chinese-English word list of
rime-ice and the LXGW WenKai font, and build the rare-character table
cn_dicts/rare.dict.yaml.

Usage: python scripts/update_assets.py [DICT_REF] [FONT_TAG]

DICT_REF is a branch, tag or commit of https://github.com/iDvel/rime-ice
(default: main). FONT_TAG is a release tag of
https://github.com/lxgw/LxgwWenkai (default: latest release).

The rare-character table holds the characters of rime-ice's large table
(cn_dicts/41448) that the Xiandai Hanyu Cidian (1983) lists (Unihan field
kXHC1983), less those in cn_dicts/8105 and the traditional forms (characters
whose kSimplifiedVariant is another character), with the readings of the
large table and no weights.
"""

import io
import json
import sys
import urllib.request
import zipfile
from pathlib import Path

DICT_REPO = "iDvel/rime-ice"
DICTS = [
    "cn_dicts/8105.dict.yaml",
    "cn_dicts/base.dict.yaml",
    "cn_dicts/ext.dict.yaml",
    "cn_dicts/tencent.dict.yaml",
    "cn_dicts/others.dict.yaml",
    "en_dicts/en.dict.yaml",
    "en_dicts/en_ext.dict.yaml",
    "en_dicts/cn_en_double_pinyin.txt",
]
LARGE_TABLE = "cn_dicts/41448"
UNIHAN_URL = "https://www.unicode.org/Public/UCD/latest/ucd/Unihan.zip"
RARE_TABLE = "cn_dicts/rare"
FONT_REPO = "lxgw/LxgwWenkai"
FONT_FILE = "LXGWWenKai-Medium.ttf"
ROOT = Path(__file__).resolve().parent.parent

RARE_HEADER = """\
# Rime dictionary
# encoding: utf-8
#
# 生僻字表：《现代汉语词典》（1983）收录、但不在 8105 字表中的字（不含繁体字）。
# 由 scripts/update_assets.py 生成，不要手动修改。
# 字和读音来自雾凇拼音大字表 cn_dicts/41448.dict.yaml（{version}），
# 《现代汉语词典》收字和繁体字来自 Unicode Unihan 数据库（kXHC1983、kSimplifiedVariant）。
# 没有权重，候选排在其他字之后。

---
name: rare
version: "{version}"
sort: by_weight
...
"""


def fetch(url: str) -> bytes:
    print(url)
    with urllib.request.urlopen(url) as resp:
        return resp.read()


def download(url: str, target: Path) -> None:
    print(f"{url} -> {target}")
    target.parent.mkdir(exist_ok=True)
    with urllib.request.urlopen(url) as resp:
        target.write_bytes(resp.read())


def latest_font_tag() -> str:
    url = f"https://api.github.com/repos/{FONT_REPO}/releases/latest"
    with urllib.request.urlopen(url) as resp:
        return json.load(resp)["tag_name"]


def dict_entries(text: str) -> list[list[str]]:
    """Return the tab-separated entries after the '...' line of a Rime dictionary."""
    lines = text.splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("...")) + 1
    return [
        line.split("\t")
        for line in lines[start:]
        if line.strip() and not line.startswith("#")
    ]


def dict_version(text: str) -> str:
    for line in text.splitlines():
        if line.startswith("version:"):
            return line.split(":", 1)[1].strip().strip('"')
    return ""


def unihan_fields(archive: bytes, member: str, fields: set[str]) -> dict[str, dict[str, str]]:
    """Map each character to the values of the given Unihan fields."""
    result: dict[str, dict[str, str]] = {}
    with zipfile.ZipFile(io.BytesIO(archive)) as zf:
        for line in zf.read(member).decode("utf-8").splitlines():
            if not line.startswith("U+"):
                continue
            code, field, value = line.split("\t", 2)
            if field in fields:
                result.setdefault(chr(int(code[2:], 16)), {})[field] = value
    return result


def build_rare_table(dict_ref: str) -> None:
    large = fetch(
        f"https://raw.githubusercontent.com/{DICT_REPO}/{dict_ref}/{LARGE_TABLE}.dict.yaml"
    ).decode("utf-8")
    unihan = fetch(UNIHAN_URL)
    common = {
        entry[0]
        for entry in dict_entries((ROOT / "cn_dicts/8105.dict.yaml").read_text(encoding="utf-8"))
    }
    xhc = unihan_fields(unihan, "Unihan_Readings.txt", {"kXHC1983"})
    variants = unihan_fields(unihan, "Unihan_Variants.txt", {"kSimplifiedVariant"})

    def is_traditional(char: str) -> bool:
        value = variants.get(char, {}).get("kSimplifiedVariant", "")
        return any(chr(int(v[2:].split("<")[0], 16)) != char for v in value.split())

    lines = [
        f"{entry[0]}\t{entry[1]}"
        for entry in dict_entries(large)
        if entry[0] not in common and entry[0] in xhc and not is_traditional(entry[0])
    ]
    target = ROOT / f"{RARE_TABLE}.dict.yaml"
    print(f"-> {target} ({len(lines)} entries)")
    target.write_text(
        RARE_HEADER.format(version=dict_version(large)) + "\n".join(lines) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def main() -> None:
    dict_ref = sys.argv[1] if len(sys.argv) > 1 else "main"
    font_tag = sys.argv[2] if len(sys.argv) > 2 else latest_font_tag()
    for name in DICTS:
        download(
            f"https://raw.githubusercontent.com/{DICT_REPO}/{dict_ref}/{name}",
            ROOT / name,
        )
    build_rare_table(dict_ref)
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
