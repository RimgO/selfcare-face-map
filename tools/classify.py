import json, re, sys
from collections import Counter

# 出典チャンネル: key -> (表示名, 短縮名, URL, 既定のケア種類, 色)
SOURCES = [
    ("mamada", "【表情筋研究家】間々田佳子公式チャンネル", "間々田佳子", "https://www.youtube.com/@coreface", "train", "#4f74a8"),
    ("sakurai", "美顔筋トレ櫻井亜希子", "櫻井亜希子", "https://www.youtube.com/@%E7%BE%8E%E9%A1%94%E7%AD%8B%E3%83%88%E3%83%AC%E6%AB%BB%E4%BA%95%E4%BA%9C%E5%B8%8C%E5%AD%90", "train", "#8a63a8"),
    ("totsuka", "戸塚哲春の卵顔トレーニング", "戸塚哲春", "https://www.youtube.com/@totsuka125", "train", "#3f8f9a"),
    ("yuka", "ユカサン【若返る 顔ヨガ】", "ユカサン", "https://www.youtube.com/@faceyoga2888", "train", "#c2578c"),
    ("uchiyama", "美容整体のうちやま先生。【プラスフィール】", "うちやま先生", "https://www.youtube.com/@biyouseitai-uchiyama", "release", "#c9634a"),
    ("appear", "美容整体アピアランスTV", "アピアランスTV", "https://www.youtube.com/@AppearanceTV", "release", "#b5832f"),
    ("sakiyama", "鍼灸師さきやまのツボ押しセルフケア", "鍼灸師さきやま", "https://www.youtube.com/@sakiyama-tubo", "acu", "#5f8b74"),
    ("maeda", "前田のまいにちセルフケア！by GronG", "前田", "https://www.youtube.com/@selfcare_maeda", "release", "#6b7a4a"),
    ("salonkanau", "salon叶（小顔コルギ／松江）Instagram", "salon叶 (Instagram)", "https://www.instagram.com/matsuesaron/", "release", "#d6336c"),
    ("others", "鍼灸・指圧ほか各チャンネル（1〜3本ずつ）", "鍼灸・指圧ほか", "", "acu", "#7a6f66"),
]
DEFAULT_TYPE = {s[0]: s[4] for s in SOURCES}

EYE = r"(?<![種回注番項])目(?![指的標立次])|まぶた|瞼|眼|クマ|ゴルゴ|涙袋|アイライン"
REGIONS = [
    ("scalp", "頭・こめかみ", r"頭皮|頭痛|側頭|帽状腱膜|こめかみ|首・頭|頭・首|頭蓋骨|頭を|頭から|後頭|百会|脳疲労|頭が"),
    ("forehead", "おでこ・眉間", r"おでこ|額|眉"),
    ("eye", "目・まぶた", EYE),
    ("nose", "鼻・鼻の下", r"鼻|人中|中顔面"),
    ("cheek", "頬・ほうれい線", r"頬|ほうれい|法令線|ゴルゴ|毛穴|上唇挙筋"),
    ("mouth", "口元・口角", r"口角|口元|口の|口輪筋|唇|笑顔|笑い方|マリオネット|この口|舌|ベロ|あいうべ|アイウエオ|喋り"),
    ("jaw", "あご・フェイスライン", r"あご|アゴ|顎|エラ|フェイスライン|咬筋|食いしば|かみ合わせ|ブルドッグ|ブルドック|梅干し|輪郭|舌骨|翼突筋|顔が長|顔の長さ|顔面を短く|顔の下半身|顔下半分|卵顔|顔幅"),
    ("ear", "耳", r"耳|乳様突起"),
    ("neck", "首・デコルテ", r"首|デコルテ|鎖骨|ストレートネック|胸鎖乳突筋|喉|広頚筋|斜角筋|迷走神経|天容"),
]
WHOLE = ("whole", "顔全体")

TYPES = [
    ("acu", "指圧・ツボ押し", r"ツボ|つぼ|指圧|反射区"),
    ("release", "ほぐし・マッサージ", r"摘|つま|緩め|触っ|触る|さす|ほぐ|マッサージ|はがし|剥がし|リリース|リンパ|流す|流し|かっさ|タッピング|ストレッチ|揉む|温め"),
    ("train", "トレーニング", r"トレ|鍛|エクササイズ|体操|ヨガ|ダンス|舌回し|舌まわし|運動|ピラティス|この口|閉じかた|上げかた|喋りかた|笑い方|ルーティン|メニュー|動く"),
]
CONCERNS = [
    ("たるみ", r"たるみ|弛み|だるみ|リフトアップ|ブルドッグ|ブルドック"),
    ("ほうれい線", r"ほうれい|法令線|マリオネット|ゴルゴ"),
    ("二重あご", r"二重|二十顎|あご下|アゴ下|顎下"),
    ("むくみ・小顔", r"むくみ|ムクミ|浮腫|顔が大きく|顔は小さく|顔が小さく|小顔|顔痩せ|顔幅"),
    ("シワ", r"シワ|しわ|じわ|ジワ"),
    ("目の疲れ・クマ", r"眼精疲労|目の疲れ|疲れ目|ドライアイ|クマ"),
    ("食いしばり・エラ", r"食い縛|噛みしめ|歯軋り|食いしば|エラ|咬筋|顎関節|かみ合わせ"),
    ("頭痛・首こり", r"頭痛|首凝り|首の凝り|スマホ首|めまい|自律神経|首こり|首コリ|首まわり|ストレートネック|スマホ首"),
]

PLATFORM = {"salonkanau": "ig"}
# Instagramで埋め込み再生できる投稿（音源の権利などで埋め込み不可の投稿はリンクで開く）
import os
IG_EMBED = set(open(os.path.join(os.path.dirname(__file__), "ig_embeddable.txt")).read().split())

def secs(d):
    if not d: return 0
    s = 0
    for x in d.split(":"): s = s * 60 + int(x)
    return s

out, seen = [], set()
for line in open(sys.argv[1], encoding="utf-8"):
    line = line.rstrip("\n")
    if not line: continue
    f = line.split("\t")
    src, vid, dur, title = f[:4]
    ch = f[4] if len(f) > 4 else ""
    if vid in seen: continue
    seen.add(vid)
    regs = [k for k, _, rx in REGIONS if re.search(rx, title)]
    if not regs or re.search(r"顔のたるみ|顔全体|全顔|小顔|顔痩せ|顔トレ大全|顔つぼ完全版|老け顔|顔ヨガ10種", title):
        regs.append("whole")
    types = [k for k, _, rx in TYPES if re.search(rx, title)] or [DEFAULT_TYPE[src]]
    cons = [k for k, rx in CONCERNS if re.search(rx, title)]
    out.append({"id": vid, "t": title.strip(), "d": dur, "s": secs(dur), "u": src, "r": regs, "y": types, "c": cons, "o": len(out), **({"p": PLATFORM[src]} if src in PLATFORM else {}), **({"x": 1} if src in PLATFORM and vid not in IG_EMBED else {}), **({"h": ch} if ch else {})})

meta = {
    "regions": [{"k": k, "n": n} for k, n, _ in REGIONS] + [{"k": WHOLE[0], "n": WHOLE[1]}],
    "types": [{"k": k, "n": n} for k, n, _ in TYPES],
    "concerns": [k for k, _ in CONCERNS],
    "sources": [{"k": k, "n": n, "s": s, "url": u, "col": c} for k, n, s, u, _, c in SOURCES],
}
json.dump({"meta": meta, "videos": out}, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("videos", len(out))
print("sources", Counter(v["u"] for v in out))
print("regions", Counter(r for v in out for r in v["r"]))
print("types", Counter(y for v in out for y in v["y"]))
print("concerns", Counter(c for v in out for c in v["c"]))
