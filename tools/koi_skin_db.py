#!/usr/bin/env python3
"""Koi Skin DB — catalog sạch + biểu diễn embed-ready cho menu IFix "Trang phục mọi tướng".

Nguồn dữ liệu: tools/skin_catalog.py (ResHeroSkin 1.64.1, đã lọc [ex]/placeholder).
Module thuần Python (chỉ stdlib + skin_catalog), KHÔNG ghi file, KHÔNG import koi_vm.

Catalog sạch mặc định (`load_catalog()`):
    - Bỏ hero placeholder có tên "Hero <id>" (23 hero, gồm 807).
    - Bỏ hero chỉ có đúng 1 skin (default) — không có gì để chọn.
    - Giữ skin index 0 ("Mặc định") và giữ các skin awake (index 33+ / Violet 9).
    => 134 hero, 1451 skin, 240 trang (8 card/trang).

Các nhóm hàm:
    1. Catalog:   load_catalog(**opts), get_hero, get_skins, get_hero_name, list_heroes
    2. Packed 1 chuỗi/hero (phương án String ops):
                  pack_hero, unpack_hero, pack_catalog, unpack_catalog
    3. Dispatch table cho IFix (phương án bytecode, không parse runtime):
                  page_count, page_cards, pages, dispatch_plan, hero_label, page_label
    4. Ước lượng kích thước: estimate_ifix, estimate_packed_string
    5. Thống kê: catalog_stats, hero_report, demo (in Nakroth 150 + Krixi 106)

Định dạng chuỗi packed (phương án 1):
    "<hero_id>:<hero_name>|<index>:<awake 0|1>:<skin_name>|..."
    - '|' ngăn entry (tên skin/hero không được chứa '|' hoặc newline).
    - ':' trong tên skin OK vì parse bằng split(':', 2).
    - skin_id suy ra = hero_id * 100 + index (đã kiểm chứng toàn catalog).

Quy ước PlayerPrefs (khớp build_skin1.py / test_esp17.py):
    koi_skin_<hero_id> = index (0..39), KHÔNG phải skin_id.
    koi_sp_<hero_id>   = trang đang xem (0-based) [đề xuất cho menu mới].
    koi_cur_hero       = hero_id hiện tại (menu đọc; hook ghi).
"""
from __future__ import annotations

import collections
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import skin_catalog as _sc  # noqa: E402

PER_PAGE = 8
DEFAULT_HERO_ID = 150  # Nakroth — fallback khi chưa có koi_cur_hero
PACK_FIELD_SEP = "|"
PACK_KV_SEP = ":"
PACK_HERO_SEP = "\n"

# Kích thước tham chiếu đã quan sát (dist/HeroSkin_1.full9.bytes, 2026-12-28):
BASE_PLAIN_BYTES = 114496          # HeroSkin_1.bin gốc (chưa mod)
FULL9_PLAIN_BYTES = 225736         # bản full9 (ESP + menu 4 tab + 8 hook skin)
FULL9_ONGUI_INSNS = 11054          # method OnGUI (method #74)

__all__ = [
    "PER_PAGE", "DEFAULT_HERO_ID", "BASE_PLAIN_BYTES", "FULL9_PLAIN_BYTES",
    "load_catalog", "get_hero", "get_skins", "get_hero_name", "list_heroes",
    "pack_hero", "pack_hero_bytes", "unpack_hero", "pack_catalog", "unpack_catalog",
    "page_count", "page_cards", "pages", "pack_cards_words", "dispatch_plan",
    "hero_label", "page_label", "card_pref_key", "page_pref_key",
    "estimate_ifix", "estimate_packed_string", "catalog_stats", "hero_report", "demo",
]


# =========================================================================
# 1) CATALOG SẠCH
# =========================================================================

def _is_placeholder(hero_id: int, name: str) -> bool:
    """True nếu tên hero là placeholder 'Hero <id>' của skin_catalog."""
    return (name or "").strip() == f"Hero {int(hero_id)}"


def _clean_skin(s: dict) -> dict:
    return {
        "index": int(s["index"]),
        "skin_id": int(s["skin_id"]),
        "name": s["name"],
        "awake": bool(s["awake"]),
    }


def load_catalog(
    *,
    include_placeholders: bool = False,
    include_default_skin: bool = True,
    include_awake: bool = True,
    min_skins: int = 2,
) -> dict[int, dict]:
    """Trả catalog sạch: {hero_id: {"hero_id", "name", "skins": [...], "pages"}}.

    Tham số:
        include_placeholders: giữ các hero tên "Hero <id>" (vd 807 có 10 skin tên thật).
        include_default_skin: giữ entry index 0 ("Mặc định"). False => bỏ card default
            (Tel'Annas 501 vốn không có index 0 trong catalog).
        include_awake: giữ các skin có awake=True (Nakroth 33-37, Butterfly 33-38,
            Violet 9 "Đặc dị").
        min_skins: số skin tối thiểu trong catalog gốc để hero được coi là chọn được.
            2 = bỏ hero chỉ có default. (Lọc trước khi bỏ default/awake.)
    """
    out: dict[int, dict] = {}
    for h in _sc.list_heroes():
        hid = int(h["hero_id"])
        name = h["name"]
        raw = _sc.get_skins(hid)
        if not include_placeholders and _is_placeholder(hid, name):
            continue
        if len(raw) < int(min_skins):
            continue
        skins = []
        for s in raw:
            if not include_default_skin and int(s["index"]) == 0:
                continue
            if not include_awake and bool(s["awake"]):
                continue
            skins.append(_clean_skin(s))
        if not skins:
            continue
        out[hid] = {
            "hero_id": hid,
            "name": name,
            "skins": skins,
            "pages": page_count(len(skins)),
        }
    return out


_DEFAULT_CATALOG: dict[int, dict] | None = None


def _default_catalog() -> dict[int, dict]:
    global _DEFAULT_CATALOG
    if _DEFAULT_CATALOG is None:
        _DEFAULT_CATALOG = load_catalog()
    return _DEFAULT_CATALOG


def get_hero(hero_id: int) -> dict | None:
    """Hero sạch theo id (catalog mặc định), None nếu không có."""
    return _default_catalog().get(int(hero_id))


def get_skins(hero_id: int) -> list[dict]:
    """Danh sách skin sạch của hero (sorted theo index); [] nếu không có."""
    h = get_hero(hero_id)
    return list(h["skins"]) if h else []


def get_hero_name(hero_id: int) -> str:
    """Tên hero sạch; fallback 'Hero <id>'."""
    h = get_hero(hero_id)
    return h["name"] if h else f"Hero {int(hero_id)}"


def list_heroes() -> list[dict]:
    """[{"hero_id", "name", "skin_count", "pages"}, ...] sorted theo hero_id."""
    out = []
    for hid, h in sorted(_default_catalog().items()):
        out.append({
            "hero_id": hid,
            "name": h["name"],
            "skin_count": len(h["skins"]),
            "pages": h["pages"],
        })
    return out


# =========================================================================
# 2) PACKED STRING (1 chuỗi/hero) — phương án String ops
# =========================================================================

def assert_encodable(text: str, *, hero_name: bool = False) -> None:
    """Chặn ký tự phá định dạng packed."""
    if not isinstance(text, str):
        raise TypeError(f"expected str, got {type(text)!r}")
    bad = [c for c in ("|", "\n", "\r") if c in text]
    if bad:
        raise ValueError(f"không encode được {text!r}: chứa {bad!r}")


def pack_hero(hero: dict) -> str:
    """Đóng gói 1 hero thành 1 chuỗi: '<hid>:<name>|<idx>:<awake>:<skin>|...'."""
    hid = int(hero["hero_id"])
    hname = hero["name"]
    assert_encodable(hname)
    parts = [f"{hid}{PACK_KV_SEP}{hname}"]
    for s in hero["skins"]:
        nm = s["name"]
        assert_encodable(nm)
        idx = int(s["index"])
        aw = 1 if s["awake"] else 0
        parts.append(f"{idx}{PACK_KV_SEP}{aw}{PACK_KV_SEP}{nm}")
    return PACK_FIELD_SEP.join(parts)


def pack_hero_bytes(hero: dict) -> int:
    """Số byte UTF-8 của chuỗi packed cho 1 hero."""
    return len(pack_hero(hero).encode("utf-8"))


def unpack_hero(text: str) -> dict:
    """Giải mã chuỗi packed -> {"hero_id","name","skins","pages"}."""
    text = text.rstrip("\r\n")
    if not text:
        raise ValueError("empty packed hero")
    parts = text.split(PACK_FIELD_SEP)
    hid_s, hname = parts[0].split(PACK_KV_SEP, 1)
    hid = int(hid_s)
    skins = []
    for p in parts[1:]:
        if not p:
            continue
        idx_s, aw_s, nm = p.split(PACK_KV_SEP, 2)
        idx = int(idx_s)
        skins.append({
            "index": idx,
            "skin_id": hid * 100 + idx,
            "name": nm,
            "awake": aw_s.strip() == "1",
        })
    return {"hero_id": hid, "name": hname, "skins": skins, "pages": page_count(len(skins))}


def pack_catalog(cat: dict[int, dict] | None = None, sep: str = PACK_HERO_SEP) -> str:
    """Gộp toàn bộ catalog thành 1 blob (mặc định ngăn bằng '\\n')."""
    cat = _default_catalog() if cat is None else cat
    return sep.join(pack_hero(cat[hid]) for hid in sorted(cat))


def unpack_catalog(blob: str, sep: str = PACK_HERO_SEP) -> dict[int, dict]:
    """Giải mã blob -> {hero_id: hero dict}."""
    out: dict[int, dict] = {}
    for line in blob.split(sep):
        if not line.strip():
            continue
        h = unpack_hero(line)
        out[h["hero_id"]] = h
    return out


# =========================================================================
# 3) DISPATCH TABLE CHO IFIX BYTECODE
# =========================================================================

def page_count(n_or_skins, per_page: int = PER_PAGE) -> int:
    """Số trang 8 card cho hero (nhận list skins hoặc int)."""
    n = n_or_skins if isinstance(n_or_skins, int) else len(n_or_skins)
    if n <= 0:
        return 0
    return (n + per_page - 1) // per_page


def hero_label(hero_id: int) -> str:
    return f"hero_{int(hero_id)}"


def page_label(hero_id: int, page: int) -> str:
    return f"pg_{int(hero_id)}_{int(page)}"


def card_pref_key(hero_id: int, prefix: str = "koi_skin_") -> str:
    """Key PlayerPrefs chứa skin index đang chọn của hero (vd 'koi_skin_150')."""
    return f"{prefix}{int(hero_id)}"


def page_pref_key(hero_id: int, prefix: str = "koi_sp_") -> str:
    """Key PlayerPrefs chứa trang đang xem của hero (đề xuất cho menu mới)."""
    return f"{prefix}{int(hero_id)}"


def page_cards(hero: dict, page: int, per_page: int = PER_PAGE) -> list[dict]:
    """Danh sách card (tối đa per_page) của trang `page` (0-based).

    Mỗi card: {"slot", "pos", "index", "skin_id", "name", "awake", "code"}
        slot : 0..per_page-1 trong trang
        pos  : vị trí global trong list skin của hero
        code : (index << 1) | awake  — gói idx+awake vào 1 int cho bytecode
    """
    if page < 0:
        return []
    start = page * per_page
    out = []
    for k, s in enumerate(hero["skins"][start:start + per_page]):
        idx = int(s["index"])
        aw = 1 if s["awake"] else 0
        out.append({
            "slot": k,
            "pos": start + k,
            "index": idx,
            "skin_id": int(s["skin_id"]),
            "name": s["name"],
            "awake": bool(s["awake"]),
            "code": (idx << 1) | aw,
        })
    return out


def pages(hero: dict, per_page: int = PER_PAGE) -> list[list[dict]]:
    """Toàn bộ trang của hero: [[card, ...], ...]."""
    return [page_cards(hero, p, per_page) for p in range(page_count(hero["skins"], per_page))]


def pack_cards_words(cards: list[dict], per_word: int = 4) -> list[int]:
    """Gom tối đa 4 card (code 8-bit: idx<<1|awake) vào 1 int32 (mỗi card 1 byte).

    card byte j = (words[j // 4] >> (8 * (j % 4))) & 0xFF.
    Dùng cho biến thể 'words' của dispatch block (tiết kiệm ~1.5 insn/card).
    """
    words = []
    for i in range(0, len(cards), per_word):
        w = 0
        for j, c in enumerate(cards[i:i + per_word]):
            code = int(c["code"]) & 0xFF
            w |= code << (8 * j)
        words.append(w if w < 0x80000000 else w - 0x100000000)
    return words


def dispatch_plan(cat: dict[int, dict] | None = None, per_page: int = PER_PAGE) -> dict:
    """Kế hoạch dispatch cho generator IFix.

    Trả {"heroes": [{hero_id, name, pages, hero_label, page_labels, page_specs}], "per_page"}.
    page_specs[p] = {"page", "label", "count", "cards": [card, ...]}.
    Generator chỉ cần:
        for h in plan["heroes"]: ... emit chain + hero block + page blocks ...
    """
    cat = _default_catalog() if cat is None else cat
    heroes = []
    for hid in sorted(cat):
        hero = cat[hid]
        pcs = pages(hero, per_page)
        heroes.append({
            "hero_id": hid,
            "name": hero["name"],
            "pages": len(pcs),
            "hero_label": hero_label(hid),
            "page_labels": [page_label(hid, p) for p in range(len(pcs))],
            "page_specs": [
                {
                    "page": p, "label": page_label(hid, p), "count": len(cards),
                    "cards": cards, "words": pack_cards_words(cards),
                }
                for p, cards in enumerate(pcs)
            ],
        })
    return {"heroes": heroes, "per_page": per_page}


# =========================================================================
# 4) ƯỚC LƯỢNG KÍCH THƯỚC IFIX
# =========================================================================

def _vint_len(n: int) -> int:
    """Độ dài varint của IFix writer (_vint)."""
    out = 1
    while n >= 0x80:
        n >>= 7
        out += 1
    return out


def _intern_table_bytes(strings: list[str]) -> int:
    """Bytes của mảng intern_strings trong IFixBinary (count int32 + từng _wstr)."""
    total = 4
    for s in strings:
        b = s.encode("utf-8")
        total += _vint_len(len(b)) + len(b)
    return total


def estimate_ifix(
    cat: dict[int, dict] | None = None,
    *,
    per_page: int = PER_PAGE,
    packed_code: bool = True,
    pack_words: bool = False,
    base_plain_bytes: int = FULL9_PLAIN_BYTES,
) -> dict:
    """Ước lượng byte thêm vào HeroSkin_1 khi dùng dispatch block sinh sẵn (không parse runtime).

    Mỗi trang (block `pg_<hid>_<p>`):
        ldc count; stloc cnt                       (2 insn)
        ldc page; stloc hpage                      (2 insn — chuẩn hoá trang sau dispatch)
        với mỗi card k: ldstr name; stloc nm_k; ... (2 insn/card cho tên)
        ldc code; stloc cd_k                       (2 insn/card, packed_code=True)
        hoặc ldc idx; stloc ix_k; ldc aw; stloc aw_k (4 insn/card, packed_code=False)
        hoặc pack_words=True: mỗi 4 card -> 1 int32: ldc word; stloc pw_g (2 insn/nhóm 4)
        br data_done                               (1 insn)
    Hero chain: 4 insn/hero + 1; hero header: 4 insn/hero; page dispatch: 4 insn/trang + 1/hero.

    Ghi chú: 'data_insns' chưa gồm UI động; UI ước tính nằm ở 'ui_insns' (UI_EST_INSNS).
    """
    cat = _default_catalog() if cat is None else cat
    heroes = sorted(cat)
    hero_n = len(heroes)
    page_n = 0
    card_n = 0
    word_n = 0
    for hid in heroes:
        sks = cat[hid]["skins"]
        page_n += page_count(len(sks), per_page)
        card_n += len(sks)
        for p in range(page_count(len(sks), per_page)):
            word_n += len(pack_cards_words(page_cards(cat[hid], p, per_page)))

    # --- bytecode data blocks ---
    chain_insns = 4 * hero_n + 1              # ldloc hero; ldc id; ceq; brtrue  (xN) + br fallback
    header_insns = 4 * hero_n                 # ldstr name; stloc hname; ldc pages; stloc hpages
    page_disp_insns = 4 * page_n + hero_n     # (ldloc page; ldc p; ceq; brtrue) x pages + br fallback/hero
    if pack_words:
        page_load_insns = page_n * 5 + word_n * 2   # cnt(2) + hpage(2) + words(2/4 card) + br(1)
    else:
        per_card_insns = 4 if packed_code else 6  # name(2) + [code(2) | idx+awake(4)]
        page_load_insns = page_n * 5 + card_n * per_card_insns  # cnt(2) + hpage(2) + cards + br(1)
    data_insns = chain_insns + header_insns + page_disp_insns + page_load_insns
    ui_insns = UI_EST_INSNS
    all_insns = data_insns + ui_insns

    # --- strings: intern_strings dedupe theo Python str (như kh.ensure_string) ---
    hero_names = sorted({cat[hid]["name"] for hid in heroes})
    skin_names = sorted({s["name"] for hid in heroes for s in cat[hid]["skins"]})
    uniq_strings = hero_names + skin_names
    str_table_bytes = _intern_table_bytes(uniq_strings)

    # --- fields: 8 name(str) + 8 code(int) + hero name + pages + hero/page cache (nếu dùng static) ---
    static_field_bytes = 26 * 1  # rất nhỏ; chỉ để nhớ rằng có thể dùng static thay locals

    data_bytes = data_insns * 8
    ui_bytes = ui_insns * 8
    delta = data_bytes + ui_bytes + str_table_bytes + static_field_bytes
    return {
        "hero_count": hero_n,
        "page_count": page_n,
        "card_count": card_n,
        "word_count": word_n,
        "pack_words": pack_words,
        "hero_chain_insns": chain_insns,
        "hero_header_insns": header_insns,
        "page_dispatch_insns": page_disp_insns,
        "page_load_insns": page_load_insns,
        "data_insns": data_insns,
        "ui_insns": ui_insns,
        "total_insns": all_insns,
        "data_bytecode_bytes": data_bytes,
        "ui_bytecode_bytes": ui_bytes,
        "unique_strings": len(uniq_strings),
        "unique_skin_names": len(skin_names),
        "unique_hero_names": len(hero_names),
        "name_utf8_bytes": sum(len(s.encode("utf-8")) for s in uniq_strings),
        "intern_table_bytes": str_table_bytes,
        "delta_bytes": delta,
        "projected_plain_bytes": base_plain_bytes + delta,
        "projected_blob_bytes": base_plain_bytes + delta + 16,
        "base_plain_bytes": base_plain_bytes,
        "packed_code": packed_code,
        "per_page": per_page,
    }


# UI động (header + nút prev/next + 8 card dùng label_var + click dùng chung 1 block GMChangeHero)
# ước tính ~1100 insn, dựa trên block 8 card tĩnh hiện tại (~1120 insn draw + ~400 insn click).
UI_EST_INSNS = 1100


def estimate_packed_string(
    cat: dict[int, dict] | None = None,
    *,
    base_plain_bytes: int = FULL9_PLAIN_BYTES,
) -> dict:
    """Ước lượng phương án 1: 1 chuỗi packed/hero + parse bằng String ops lúc đổi hero/trang.

    Giả định code: chain hero (~4*H + 3*H) + parser/loop + format (~350 insn) + UI (~1300 insn).
    (Chưa gồm bytecode nếu cache trang vào static fields; ước tính dưới đây không cache.)
    """
    cat = _default_catalog() if cat is None else cat
    packed = [pack_hero(cat[hid]) for hid in sorted(cat)]
    # intern_strings: mỗi hero 1 string + ~12 chuỗi UI mới
    str_bytes = _intern_table_bytes(packed) + 12 * 24
    hero_n = len(packed)
    code_insns = (4 * hero_n + 1) + 3 * hero_n + 350 + 1300
    code_bytes = code_insns * 8
    delta = code_bytes + str_bytes
    return {
        "hero_count": hero_n,
        "packed_utf8_bytes": sum(len(s.encode("utf-8")) for s in packed),
        "packed_blob_bytes": len(PACK_HERO_SEP.join(packed).encode("utf-8")),
        "intern_table_bytes": str_bytes,
        "estimated_insns": code_insns,
        "estimated_bytecode_bytes": code_bytes,
        "delta_bytes": delta,
        "projected_plain_bytes": base_plain_bytes + delta,
        "projected_blob_bytes": base_plain_bytes + delta + 16,
        "new_externs_required": [
            "System.String::IndexOf(string, int)",
            "System.String::Substring(int, int)",
            "System.Int32::Parse(string)",
        ],
    }


# =========================================================================
# 5) THỐNG KÊ
# =========================================================================

def _median(nums: list[int]):
    m = statistics.median(nums)
    return int(m) if float(m).is_integer() else m


def _dist_stats(nums: list[int]) -> dict:
    xs = sorted(int(x) for x in nums)
    return {
        "count": len(xs),
        "total": sum(xs),
        "min": min(xs),
        "median": _median(xs),
        "max": max(xs),
        "mean": round(sum(xs) / len(xs), 2),
    }


def catalog_stats() -> dict:
    """Thống kê đầy đủ trên catalog gốc skin_catalog + catalog sạch mặc định."""
    raw_heroes = _sc.list_heroes()
    placeholders = [h for h in raw_heroes if _is_placeholder(h["hero_id"], h["name"])]
    real = [h for h in raw_heroes if not _is_placeholder(h["hero_id"], h["name"])]
    only_default = []
    selectable = []
    for h in real:
        sks = _sc.get_skins(h["hero_id"])
        if len(sks) == 1 and sks[0]["index"] == 0:
            only_default.append(h)
        if len(sks) >= 2:
            selectable.append(h)

    real_skins = [(h["hero_id"], s) for h in real for s in _sc.get_skins(h["hero_id"])]
    sel_skins = [(h["hero_id"], s) for h in selectable for s in _sc.get_skins(h["hero_id"])]
    sel_nondefault = [(hid, s) for hid, s in sel_skins if s["index"] != 0]
    awake = [(hid, s) for hid, s in sel_skins if s["awake"]]

    # UTF-8 sizes
    hero_names_real = [h["name"] for h in real]
    hero_names_sel = {h["hero_id"]: h["name"] for h in selectable}
    skin_names_real = [s["name"] for _, s in real_skins]
    skin_names_sel = [s["name"] for _, s in sel_skins]
    uniq_sel_skin = sorted(set(skin_names_sel))
    uniq_sel_hero = sorted(set(hero_names_sel.values()))
    clean = _default_catalog()

    # duplicates (selectable set)
    cnt = collections.Counter(skin_names_sel)
    dup_names = {k: v for k, v in cnt.items() if v > 1}
    same_hero_dups = []
    for h in selectable:
        c = collections.Counter(s["name"] for s in _sc.get_skins(h["hero_id"]))
        d = {k: v for k, v in c.items() if v > 1}
        if d:
            same_hero_dups.append({
                "hero_id": h["hero_id"], "hero_name": h["name"],
                "duplicates": [
                    {"name": k,
                     "count": v,
                     "entries": [(s["index"], bool(s["awake"])) for s in _sc.get_skins(h["hero_id"]) if s["name"] == k]}
                    for k, v in d.items()
                ],
            })
    awake_heroes = []
    for h in selectable:
        sks = _sc.get_skins(h["hero_id"])
        aw = [s for s in sks if s["awake"]]
        if aw:
            awake_heroes.append({
                "hero_id": h["hero_id"], "hero_name": h["name"],
                "entries": [(s["index"], s["name"]) for s in aw],
            })

    # anomalies
    non_mac_dinh_idx0 = [
        (h["hero_id"], h["name"], sc["name"])
        for h in real for sc in _sc.get_skins(h["hero_id"]) if sc["index"] == 0 and sc["name"] != "Mặc định"
    ]
    missing_idx0 = [h["hero_id"] for h in real if not any(s["index"] == 0 for s in _sc.get_skins(h["hero_id"]))]
    hero_807 = {
        "hero_id": 807,
        "catalog_name": _sc.get_hero_name(807),
        "skins": [(s["index"], s["name"]) for s in _sc.get_skins(807)],
    }

    page_dist_sel = collections.Counter(page_count(len(_sc.get_skins(h["hero_id"]))) for h in selectable)
    page_dist_nd = collections.Counter(
        page_count(len([s for s in _sc.get_skins(h["hero_id"]) if s["index"] != 0])) for h in selectable
    )

    return {
        "raw": {
            "heroes": len(raw_heroes),
            "skins": sum(h["skin_count"] for h in raw_heroes),
            "skins_per_hero": _dist_stats([h["skin_count"] for h in raw_heroes]),
        },
        "placeholders": {
            "count": len(placeholders),
            "ids": [h["hero_id"] for h in placeholders],
            "with_real_skin_names": [h["hero_id"] for h in placeholders if h["skin_count"] > 1],
            "hero_807": hero_807,
        },
        "non_placeholder": {
            "heroes": len(real),
            "skins": len(real_skins),
            "nondefault_skins": sum(1 for _, s in real_skins if s["index"] != 0),
            "only_default_heroes": len(only_default),
            "only_default_ids": [h["hero_id"] for h in only_default],
            "skins_per_hero": _dist_stats([h["skin_count"] for h in real]),
        },
        "selectable": {
            "heroes": len(selectable),
            "skins_incl_default": len(sel_skins),
            "skins_excl_default": len(sel_nondefault),
            "awake_skins": len(awake),
            "skins_per_hero": _dist_stats([h["skin_count"] for h in selectable]),
            "nondefault_per_hero": _dist_stats([
                h["skin_count"] - sum(1 for s in _sc.get_skins(h["hero_id"]) if s["index"] == 0)
                for h in selectable
            ]),
            "pages_total": sum(page_count(len(_sc.get_skins(h["hero_id"]))) for h in selectable),
            "pages_distribution": {str(k): v for k, v in sorted(page_dist_sel.items())},
            "pages_total_excl_default": sum(
                page_count(len([s for s in _sc.get_skins(h["hero_id"]) if s["index"] != 0])) for h in selectable
            ),
            "pages_distribution_excl_default": {str(k): v for k, v in sorted(page_dist_nd.items())},
            "heroes_over_8_skins": sum(1 for h in selectable if h["skin_count"] > 8),
            "heroes_over_16_skins": sum(1 for h in selectable if h["skin_count"] > 16),
            "heroes_over_24_skins": sum(1 for h in selectable if h["skin_count"] > 24),
            "heroes_over_32_skins": sum(1 for h in selectable if h["skin_count"] > 32),
        },
        "utf8_bytes": {
            "non_placeholder_hero_names": sum(len(n.encode("utf-8")) for n in hero_names_real),
            "non_placeholder_skin_names": sum(len(n.encode("utf-8")) for n in skin_names_real),
            "non_placeholder_total": (
                sum(len(n.encode("utf-8")) for n in hero_names_real)
                + sum(len(n.encode("utf-8")) for n in skin_names_real)
            ),
            "selectable_hero_names": sum(len(n.encode("utf-8")) for n in hero_names_sel.values()),
            "selectable_skin_names": sum(len(n.encode("utf-8")) for n in skin_names_sel),
            "selectable_total": (
                sum(len(n.encode("utf-8")) for n in hero_names_sel.values())
                + sum(len(n.encode("utf-8")) for n in skin_names_sel)
            ),
            "selectable_nondefault_skin_names": sum(len(s["name"].encode("utf-8")) for _, s in sel_nondefault),
            "selectable_unique_hero_names": sum(len(n.encode("utf-8")) for n in uniq_sel_hero),
            "selectable_unique_skin_names": sum(len(n.encode("utf-8")) for n in uniq_sel_skin),
            "selectable_unique_strings": len(uniq_sel_hero) + len(uniq_sel_skin),
            "selectable_unique_utf8": (
                sum(len(n.encode("utf-8")) for n in uniq_sel_hero)
                + sum(len(n.encode("utf-8")) for n in uniq_sel_skin)
            ),
        },
        "name_lengths": {
            "max_hero_chars": max(len(n) for n in hero_names_real),
            "max_hero_utf8": max(len(n.encode("utf-8")) for n in hero_names_real),
            "max_skin_chars": max(len(s["name"]) for _, s in sel_skins),
            "max_skin_utf8": max(len(s["name"].encode("utf-8")) for _, s in sel_skins),
            "longest_skin_chars": sorted(
                ((len(s["name"]), len(s["name"].encode("utf-8")), s["name"]) for _, s in sel_skins),
                reverse=True,
            )[:5],
            "skin_names_over_16_chars": sum(1 for _, s in sel_skins if len(s["name"]) > 16),
            "skin_names_over_20_chars": sum(1 for _, s in sel_skins if len(s["name"]) > 20),
            "skin_names_over_24_chars": sum(1 for _, s in sel_skins if len(s["name"]) > 24),
            "skin_names_over_28_chars": sum(1 for _, s in sel_skins if len(s["name"]) > 28),
            "has_non_bmp": any(ord(ch) > 0xFFFF for _, s in sel_skins for ch in s["name"]),
            "skin_names_with_colon": sorted({s["name"] for _, s in sel_skins if ":" in s["name"]}),
            "packed_forbidden_chars": [
                (hid, s["index"], s["name"]) for hid, s in sel_skins
                if any(c in s["name"] for c in ("|", "\n", "\r"))
            ],
        },
        "duplicates": {
            "distinct_duplicate_names": len(dup_names),
            "occurrences_in_dup_groups": sum(dup_names.values()),
            "distinct_duplicate_excl_mac_dinh": len([k for k in dup_names if k != "Mặc định"]),
            "top": cnt.most_common(12),
            "within_hero": same_hero_dups,
        },
        "awake": {
            "count": len(awake),
            "entries": [(hid, s["index"], s["name"]) for hid, s in awake],
            "heroes": awake_heroes,
        },
        "anomalies": {
            "index0_not_mac_dinh": non_mac_dinh_idx0,
            "missing_index0_heroes": missing_idx0,
            "skin_id_eq_hero100_plus_index": all(
                s["skin_id"] == hid * 100 + s["index"] for hid, s in real_skins
            ),
            "max_index": max(s["index"] for _, s in sel_skins),
            "indexes_ge_32": sorted({
                (hid, s["index"]) for hid, s in sel_skins if s["index"] >= 32
            }),
        },
        "clean_catalog": {
            "heroes": len(clean),
            "skins": sum(len(h["skins"]) for h in clean.values()),
            "pages": sum(h["pages"] for h in clean.values()),
        },
    }


def hero_report(hero_id: int, cat: dict[int, dict] | None = None) -> dict:
    """Báo cáo 1 hero trên catalog sạch (mặc định) — dùng cho demo/test."""
    cat = _default_catalog() if cat is None else cat
    h = cat.get(int(hero_id))
    if not h:
        raise KeyError(f"hero {hero_id} không có trong catalog sạch")
    pcs = pages(h)
    return {
        "hero_id": h["hero_id"],
        "name": h["name"],
        "skin_count": len(h["skins"]),
        "page_count": len(pcs),
        "pages": [
            {
                "page": p,
                "count": len(cards),
                "cards": [
                    {k: c[k] for k in ("slot", "index", "skin_id", "name", "awake", "code")}
                    for c in cards
                ],
            }
            for p, cards in enumerate(pcs)
        ],
        "packed": pack_hero(h),
        "packed_utf8_bytes": pack_hero_bytes(h),
        "pref_skin_key": card_pref_key(h["hero_id"]),
        "pref_page_key": page_pref_key(h["hero_id"]),
    }


def _fmt_skin_table(rep: dict) -> str:
    lines = []
    for pg in rep["pages"]:
        lines.append(f"  -- trang {pg['page'] + 1}/{rep['page_count']} ({pg['count']} card) --")
        for c in pg["cards"]:
            aw = " [THỨC TỈNH]" if c["awake"] else ""
            lines.append(
                f"   slot {c['slot']} | idx {c['index']:>2} | skin_id {c['skin_id']} | code {c['code']:>2} | "
                f"{c['name']}{aw}"
            )
    return "\n".join(lines)


def demo() -> dict:
    """In thống kê + bảng Nakroth (150), Krixi (106) + self-test roundtrip. Trả stats dict."""
    st = catalog_stats()
    clean = _default_catalog()

    print("=== KOI SKIN DB — TỔNG QUAN ===")
    print(f"raw catalog            : {st['raw']['heroes']} hero / {st['raw']['skins']} skin "
          f"(min {st['raw']['skins_per_hero']['min']}, median {st['raw']['skins_per_hero']['median']}, "
          f"max {st['raw']['skins_per_hero']['max']})")
    ph = st["placeholders"]
    print(f"placeholder 'Hero <id>': {ph['count']} hero (ids={ph['ids']}); có skin tên thật: {ph['with_real_skin_names']}")
    np_ = st["non_placeholder"]
    print(f"non-placeholder        : {np_['heroes']} hero / {np_['skins']} skin "
          f"(chỉ default: {np_['only_default_heroes']})")
    sel = st["selectable"]
    print(f"selectable (>=2 skin)  : {sel['heroes']} hero / {sel['skins_incl_default']} skin "
          f"(bỏ default còn {sel['skins_excl_default']}; awake={sel['awake_skins']})")
    print(f"skins/hero             : min {sel['skins_per_hero']['min']}, median {sel['skins_per_hero']['median']}, "
          f"max {sel['skins_per_hero']['max']}, mean {sel['skins_per_hero']['mean']} "
          f"(non-default: min {sel['nondefault_per_hero']['min']}, median {sel['nondefault_per_hero']['median']}, "
          f"max {sel['nondefault_per_hero']['max']})")
    print(f"pages (8/trang)        : {sel['pages_total']} trang {sel['pages_distribution']} "
          f"(bỏ default: {sel['pages_total_excl_default']} trang {sel['pages_distribution_excl_default']})")
    u = st["utf8_bytes"]
    print(f"UTF-8 bytes            : non-placeholder hero {u['non_placeholder_hero_names']} + skin {u['non_placeholder_skin_names']} "
          f"= {u['non_placeholder_total']}")
    print(f"                         selectable hero {u['selectable_hero_names']} + skin {u['selectable_skin_names']} "
          f"= {u['selectable_total']} (unique strings: {u['selectable_unique_strings']} chuỗi / {u['selectable_unique_utf8']} bytes)")
    d = st["duplicates"]
    print(f"trùng tên skin         : {d['distinct_duplicate_names']} tên (gồm 'Mặc định' x{d['top'][0][1]}), "
          f"{d['occurrences_in_dup_groups']} entry; trùng trong cùng hero: {len(d['within_hero'])} hero")
    print(f"awake                  : {st['awake']['entries']}")
    print(f"anomaly                : index0 khác 'Mặc định' = {st['anomalies']['index0_not_mac_dinh']}; "
          f"hero thiếu index 0 = {st['anomalies']['missing_index0_heroes']}")

    # ---- estimate ----
    for tag, kw in (
        ("code: 1 int/card = idx<<1|awake", dict(packed_code=True)),
        ("words: 4 card/int32 (nhỏ nhất, khuyến nghị)", dict(pack_words=True)),
        ("idx + awake rời", dict(packed_code=False)),
    ):
        e = estimate_ifix(**kw)
        print(f"IFix dispatch [{tag}]: {e['data_insns']} insn data + {e['ui_insns']} insn UI = {e['total_insns']} insn; "
              f"names {e['name_utf8_bytes']}B (bảng intern {e['intern_table_bytes']}B); "
              f"delta ~{e['delta_bytes']}B -> plain ~{e['projected_plain_bytes']}B, blob ~{e['projected_blob_bytes']}B")
    ep = estimate_packed_string()
    print(f"IFix packed-string     : blob packed {ep['packed_blob_bytes']}B; ~{ep['estimated_insns']} insn; "
          f"delta ~{ep['delta_bytes']}B -> plain ~{ep['projected_plain_bytes']}B, blob ~{ep['projected_blob_bytes']}B "
          f"(cần extern: {ep['new_externs_required']})")

    # ---- demo heroes ----
    out = {"stats": st}
    for hid in (150, 106):
        rep = hero_report(hid)
        out[hid] = rep
        print(f"\n=== HERO {hid}: {rep['name']} — {rep['skin_count']} skin / {rep['page_count']} trang ===")
        print(_fmt_skin_table(rep))
        print(f"  pref skin: {rep['pref_skin_key']} | pref page: {rep['pref_page_key']}")
        print(f"  packed ({rep['packed_utf8_bytes']}B UTF-8): {rep['packed']}")

    # ---- self-test ----
    blob = pack_catalog(clean)
    rt = unpack_catalog(blob)
    assert set(rt) == set(clean), "packed roundtrip hero set mismatch"
    for hid, h in clean.items():
        assert rt[hid]["name"] == h["name"]
        assert rt[hid]["skins"] == h["skins"], f"roundtrip skins mismatch hero {hid}"
    flat = [c["index"] for h in clean.values() for pg in pages(h) for c in pg]
    assert len(flat) == sum(len(h["skins"]) for h in clean.values())
    for h in clean.values():
        for pg in pages(h):
            for c in pg:
                assert (c["code"] >> 1) == c["index"] and (c["code"] & 1) == int(c["awake"])
    ep2 = estimate_packed_string()
    assert ep2["packed_blob_bytes"] == len(blob.encode("utf-8"))
    print("\n[self-test OK] pack/unpack roundtrip 134 hero, page/code decode, packed blob bytes khớp.")
    return out


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    args = list(sys.argv[1:] if argv is None else argv)
    if args and args[0] == "--packed":
        cat = _default_catalog()
        print(pack_catalog(cat))
        return 0
    demo()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
