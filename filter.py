# -*- coding: utf-8 -*-
"""フィードの見出しが、時計コラボの告知らしいかを判定する。"""

from __future__ import annotations

import re
import unicodedata

WATCH_BRANDS = (
    ("G-SHOCK", ("G-SHOCK", "Gショック", "ジーショック")),
    ("BABY-G", ("BABY-G", "ベビージー")),
    ("OCEANUS", ("OCEANUS", "オシアナス")),
    ("EDIFICE", ("EDIFICE", "エディフィス")),
    ("PRO TREK", ("PRO TREK", "プロトレック")),
    ("CASIO", ("CASIO", "カシオ", "CASIO CLASSIC", "カシオクラシック")),
    ("SEIKO", ("GRAND SEIKO", "グランドセイコー", "SEIKO", "セイコー")),
    ("CITIZEN", ("CITIZEN", "シチズン")),
    ("TIMEX", ("TIMEX", "タイメックス")),
    ("ORIENT", ("ORIENT STAR", "オリエントスター", "ORIENT", "オリエント")),
    ("SWATCH", ("SWATCH", "スウォッチ")),
    ("HAMILTON", ("HAMILTON", "ハミルトン")),
    ("TISSOT", ("TISSOT", "ティソ")),
)

# 見出しに名前があるだけでコラボ候補にする相手ブランド。
PARTNER_BRANDS = (
    "A.P.C.",
    "APC",
    "アー・ペー・セー",
    "アーペーセー",
    "BEAMS",
    "ビームス",
    "MM6",
    "マルジェラ",
    "Margiela",
    "sacai",
    "サカイ",
    "Café Kitsuné",
    "Cafe Kitsune",
    "カフェ キツネ",
    "メゾン キツネ",
    "メゾンキツネ",
    "Kitsuné",
    "NEIGHBORHOOD",
    "ネイバーフッド",
    "WTAPS",
    "fragment",
    "フラグメント",
    "HUMAN MADE",
    "ヒューマンメイド",
    "PORTER",
    "ポーター",
    "STUSSY",
    "ステューシー",
    "Supreme",
    "シュプリーム",
    "BAPE",
    "ベイプ",
    "FACETASM",
    "KAPITAL",
    "nonnative",
    "N.HOOLYWOOD",
    "mastermind",
    "BRIEFING",
    "ブリーフィング",
    "MAMMUT",
    "マムート",
    "WM ブラウン",
    "WM Brown",
    "Wm Brown",
    "XG",
    "エックスジー",
    "ITZY",
    "イッジ",
)

CASIO_CONTEXT = (
    "時計",
    "ウオッチ",
    "ウォッチ",
    "腕時計",
    "G-SHOCK",
    "Gショック",
    "BABY-G",
    "CLASSIC",
    "クラシック",
    "EDIFICE",
    "OCEANUS",
    "PRO TREK",
    "オシアナス",
)

COLLAB_WORDS = ("コラボ", "別注", "タッグ")
ROUNDUP_WORDS = ("カタログ", "まとめ", "ランキング", "週間人気", "注目アイテム", "ベスト5")
TECH_SIDE = (
    "構造",
    "レーザー",
    "パルス",
    "ベゼル",
    "文字盤",
    "文字板",
    "ムーブ",
    "搭載",
    "ダイヤル",
    "ケース",
    "バンド",
    "防水",
    "ソーラー",
    "電波",
    "箔",
    "仕様",
    "クォーツ",
    "ムーブメント",
)
CROSS = re.compile(r"\s*[×ｘ]\s*|\s+[xX]\s+")
STOP_SIDE = (
    "文字盤",
    "文字板",
    "ベゼル",
    "ダイヤル",
    "DLC",
    "レザー",
    "ナイロン",
    "ラバー",
    "ステンレス",
    "メタル",
    "仕様",
    "搭載",
    "ムーブ",
    "ブラック",
    "ホワイト",
    "ゴールド",
    "シルバー",
    "レッド",
    "ブルー",
    "グリーン",
    "ネイビー",
    "ピンク",
    "グレー",
    "ブラウン",
    "ベージュ",
    "パープル",
    "イエロー",
    "オレンジ",
    "深紅",
    "紺",
    "黒",
    "白",
    "赤",
    "青",
    "緑",
    "金",
    "銀",
    "の",
    "モデル",
    "新作",
    "限定",
    "カラー",
    "IP",
)


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKC", text or "")
    text = text.replace("“", '"').replace("”", '"').replace("’", "'")
    return " ".join(text.split())


def watch_brand(text: str) -> str | None:
    folded = normalize(text).casefold()
    for display, names in WATCH_BRANDS:
        for name in names:
            if name.casefold() in folded:
                return display
    if re.search(r"(?<![a-z0-9])(?:gmw|gst|mrg|gma|gmd|gm|ga|gb|gw|dw|gd|gx|gls|awg|mtg)-[0-9]", folded):
        return "G-SHOCK"
    if re.search(r"(?<![a-z0-9])(?:bga|bgd|msg|blx)-[0-9]", folded):
        return "BABY-G"
    return None


def _has_name(text: str, name: str) -> bool:
    folded = normalize(text).casefold()
    token = name.casefold()
    if re.search(r"[a-z0-9]", token) and not re.search(r"[\u3040-\u30ff\u4e00-\u9fff]", name):
        return re.search(rf"(?<![a-z0-9]){re.escape(token)}(?![a-z0-9])", folded) is not None
    return token in folded


def partner_brand(text: str) -> str | None:
    hits = [name for name in PARTNER_BRANDS if _has_name(text, name)]
    if not hits:
        return None
    hits.sort(key=len, reverse=True)
    return hits[0]


def _casio_only(text: str) -> bool:
    brand = watch_brand(text)
    if brand != "CASIO":
        return False
    folded = normalize(text).casefold()
    return not any(word.casefold() in folded for word in CASIO_CONTEXT)


def _meaningful_side(side: str) -> bool:
    head = re.split(r"[、,。]", side or "")[0]
    cleaned = head
    for word in STOP_SIDE:
        cleaned = re.sub(re.escape(word), "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"[\s・.\"'「」『』()（）\[\]【】〜~～×xXｘ\-]+", "", cleaned)
    return len(cleaned) >= 2


def _name_side(side: str, edge: str) -> str | None:
    pieces = re.split(r"[、,。]", normalize(side))
    head = pieces[-1] if edge == "end" else pieces[0]
    bits = [bit.strip() for bit in re.split(r"[【】\[\]（）()「」『』/]", head) if bit.strip()]
    if bits:
        head = bits[-1] if edge == "end" else bits[0]
    head = re.sub(r"^(Introducing|News)\s*:\s*", "", head, flags=re.IGNORECASE)
    head = head.strip(" 「」『』\"“”")
    head = re.sub(r"(コラボ.*|モデル.*|ウオッチ.*|ウォッチ.*|時計.*)$", "", head).strip()
    head = re.split(r"の", head)[0].strip()
    if len(head) < 2 or len(head) > 24:
        return None
    if any(word.casefold() in head.casefold() for word in TECH_SIDE):
        return None
    if re.search(r"\d\s*mm\b", head, re.I):
        return None
    if not _meaningful_side(head) or watch_brand(head):
        return None
    return head


def _cross_pairs(text: str):
    parts = CROSS.split(normalize(text))
    if len(parts) < 2:
        return
    for left, right in zip(parts, parts[1:]):
        yield re.split(r"[、,。]", left)[-1], re.split(r"[、,。]", right)[0]


def _cross_name(text: str) -> str | None:
    for left, right in _cross_pairs(text):
        if watch_brand(left) and not watch_brand(right):
            side = _name_side(right, "start")
            if side:
                return side
        if watch_brand(right) and not watch_brand(left):
            side = _name_side(left, "end")
            if side:
                return side
    return None


GENERIC_NAME = ("新作", "限定", "最新", "今回", "特別", "記念", "周年", "発売", "情報", "人気", "モデル", "時計", "ウオッチ", "ウォッチ")


def _plain_name(name: str) -> str | None:
    name = name.strip(" のと")
    if len(name) < 2 or len(name) > 24 or watch_brand(name):
        return None
    if any(word in name for word in GENERIC_NAME):
        return None
    if any(word.casefold() in name.casefold() for word in TECH_SIDE):
        return None
    if re.search(r"\d\s*mm\b", name, re.I):
        return None
    return name


def partner_from_title(text: str) -> str | None:
    named = partner_brand(text)
    if named:
        return named
    text = normalize(text)
    found = _cross_name(text)
    if found:
        return found
    for inner in re.findall(r"【([^】]{2,40})】", text):
        if "コラボ" not in inner and "別注" not in inner:
            continue
        found = _cross_name(inner) or _plain_name(re.sub(r"(との)?コラボ.*$", "", inner))
        if found:
            return found
    match = re.search(r"[「『\"]([^」』\"]{2,24})[」』\"](?:氏|さん)?とのコラボ", text)
    if match and _plain_name(match.group(1)):
        return match.group(1).strip()
    match = re.search(
        r"([A-Za-z0-9&.\u00c0-\u024f\u3040-\u30ff\u4e00-\u9fff・]{2,18})(?:氏|さん)?とのコラボ",
        text,
    )
    if match and _plain_name(match.group(1)):
        return match.group(1)
    match = re.search(
        r"(?:^|[\s:：])([A-Za-z0-9][A-Za-z0-9&.\-']{1,22})と(?=[^。]{0,16}(?:コラボ|タイメックス|G-SHOCK|カシオ|セイコー|シチズン))",
        text,
    )
    if match and _plain_name(match.group(1)):
        return match.group(1)
    match = re.search(
        r"(?:と|、)\s*([A-Za-z0-9\u3040-\u30ff\u4e00-\u9fff・.]{2,18})\s*が(?:夢の|初の)?コラボ",
        text,
    )
    if match and _plain_name(match.group(1)):
        return match.group(1)
    match = re.search(r"(?<![A-Za-z])([A-Za-z][A-Za-z0-9&.]{2,16})コラボ", text)
    if match and _plain_name(match.group(1)):
        return match.group(1)
    match = re.search(r"([\u30a0-\u30ff\u4e00-\u9fffA-Za-z]{2,16})【[^】]{0,24}コラボ", text)
    if match and _plain_name(match.group(1)):
        return match.group(1)
    return None


def _cross_is_collab(text: str) -> bool:
    for left, right in _cross_pairs(text):
        left_watch = watch_brand(left)
        right_watch = watch_brand(right)
        if left_watch and right_watch and left_watch != right_watch:
            return True
        if left_watch and _name_side(right, "start"):
            return True
        if right_watch and _name_side(left, "end"):
            return True
    return False


def is_collab_title(title: str) -> bool:
    text = normalize(title)
    if not text or watch_brand(text) is None or _casio_only(text):
        return False
    if any(word in text for word in ("人事異動", "決算", "リコール", "機構改革")):
        return False
    if any(word in text for word in ROUNDUP_WORDS):
        return False
    if any(word in text for word in ("ムーブメント", "メカクォーツ")) and partner_brand(text) is None and _cross_name(text) is None:
        return False
    if "イベント" in text and "発売" not in text and "予約" not in text:
        return False
    entertainment = any(word in text for word in ("映画", "アニメ", "ゲーム"))
    has_partner = partner_brand(text) is not None
    if entertainment and not has_partner:
        return False
    collab_word = any(word in text for word in COLLAB_WORDS)
    if has_partner and (collab_word or _cross_is_collab(text) or "発売" in text or "予約" in text):
        return True
    if collab_word:
        return True
    return _cross_is_collab(text)


def _demo() -> None:
    yes = [
        "「XG」×“G-SHOCK”のコラボレーションモデル第二弾",
        "Introducing: WM ブラウン × タイメックス",
        "【国産時計カシオクラシック】A.P.C.とのコラボモデル第2弾、11月12日のAM10:00より予約受付開始",
        "CASIO CLASSICとカフェ キツネのコラボウオッチ",
        "MM6 MAISON MARGIELA × TIMEXのT80ギフトセット",
        "G-SHOCK×布袋寅泰、45周年を飾る漆黒のコラボモデル登場",
    ]
    no = [
        "深紅の文字盤×ブラックDLC、シチズン・ミヨタ製ムーヴメント搭載ウオッチ",
        "カシオ“G-SHOCK”新作【ブラックIPメタルベゼル仕様GBM-2100】",
        "【ハミルトン最新時計】映画『オデュッセイア』との限定コラボモデル",
        "サンエックスユニバースのラベルが作れるラベルプリンター",
        "子どもと地域の未来を育む多彩な体験プログラムを展開",
        "いよいよ発売“G-SHOCK”最上位機種【MR-G“30周年記念”限定モデル】プラチナ箔文字盤×超短パルスレーザー構造色ベゼル、耐衝撃ウオッチ",
        "「G-SHOCK」のコラボ作も！ホリデーシーズンに相応しいペアウォッチ・カタログ",
    ]
    hotei = partner_from_title(yes[-1])
    if hotei != "布袋寅泰":
        raise SystemExit(f"partner {hotei}")
    samples = {
        "本日発売、テレキャスター誕生75周年記念【Fender(フェンダー)×タイメックスコラボ時計】": "フェンダー",
        "カシオ、リサーチ&デザイン集団「HIDDEN」とのコラボG-SHOCK「GM-2110HDN-8A」を12/5発売": "HIDDEN",
        "Introducing: J.Crewとタイメックス、今年2度目のコラボレーションを発表": "J.Crew",
        "情報解禁、カシオ“G-SHOCK”新作2種【チャールズ・ダーウィン財団コラボ】ベニイロフラミンゴほか": "チャールズ・ダーウィン財団",
    }
    for sample, expected in samples.items():
        got = partner_from_title(sample)
        if got != expected:
            raise SystemExit(f"partner {got!r} != {expected!r}")
    bad = [title for title in yes if not is_collab_title(title)]
    leaked = [title for title in no if is_collab_title(title)]
    if bad or leaked:
        raise SystemExit(f"判定ミス yes={bad} no={leaked}")
    print("filter ok", len(yes), len(no))


if __name__ == "__main__":
    _demo()
