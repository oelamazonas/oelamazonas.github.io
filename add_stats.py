#!/usr/bin/env python3
"""episodes.json の個別ページ対象57件に stats を投入する。
stats = {length_m, weight_kg, danger(1-100), status}
status: extinct / endangered / extant / legend / unconfirmed / original
出典: src=card（図鑑カードの数値を採用）/ mixed（カード+一般値）/ general（一般に知られた代表値）
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))

# no: (length_m, weight_kg, danger, status, src)
STATS = {
    1:   (12,    275,    15, "extant",      "general"),  # ダイオウイカ（ep001はカードJSONなし）
    2:   (2.4,   227,    30, "unconfirmed", "mixed"),    # ビッグフット 体重=カード
    3:   (16.5,  94000,  95, "extinct",     "card"),     # メガロドン
    4:   (2.8,   680,    85, "extant",      "mixed"),    # ヒグマ 体重=カード
    5:   (7.5,   2000,   20, "unconfirmed", "mixed"),   # ネッシー 全長=カード
    6:   (8,     272,    5,  "extant",      "card"),     # リュウグウノツカイ
    7:   (0.055, 0.002,  80, "extant",      "mixed"),    # オオスズメバチ 体長=カード
    8:   (12,    14000,  90, "extinct",     "mixed"),    # モササウルス 全長=カード
    9:   (6.1,   1900,   88, "endangered",  "mixed"),    # ホホジロザメ 全長=カード
    10:  (15,    5000,   95, "legend",      "general"),  # ドラゴン（伝説・編集値）
    11:  (25,    30000,  25, "unconfirmed", "mixed"),   # ニンゲン 全長=カード
    12:  (5.21,  97.5,   55, "extant",      "card"),     # オオアナコンダ
    13:  (1.8,   70,     30, "unconfirmed", "mixed"),   # イエティ（research値）
    14:  (1.2,   40,     45, "unconfirmed", "general"),  # チュパカブラ
    15:  (4.5,   458,    70, "extant",      "card"),     # アメリカアリゲーター
    16:  (12.8,  1135,   75, "extinct",     "card"),     # ティタノボア
    17:  (2.0,   50,     35, "unconfirmed", "general"),  # モスマン
    18:  (10,    5000,   30, "unconfirmed", "general"),  # ニューネッシー
    19:  (2,     90,     5,  "endangered",  "mixed"),   # シーラカンス（research値）
    20:  (1.7,   60,     20, "legend",      "general"),  # 人魚
    21:  (0.005, 0.000002, 100, "extant",   "card"),     # 蚊（カード危険度100）
    22:  (1,     1,      5,  "unconfirmed", "mixed"),   # スカイフィッシュ 全長=カード
    23:  (1,     3,      60, "unconfirmed", "mixed"),   # デスワーム 全長=カード
    24:  (10.5,  225,    40, "extinct",     "mixed"),   # ケツァルコアトルス 体重=カード
    25:  (3,     2,      100, "extant",     "mixed"),   # ハコクラゲ 危険度=カード
    26:  (2,     200,    15, "extant",      "card"),     # ピラルクー
    27:  (13,    8870,   92, "extinct",     "card"),     # ティラノサウルス
    28:  (9.8,   10000,  65, "extant",      "card"),     # シャチ
    29:  (3.4,   6000,   45, "extinct",     "card"),     # マンモス（体高を代表サイズに）
    30:  (2.5,   700,    30, "legend",      "general"),  # ユニコーン
    31:  (5.5,   1900,   35, "endangered",  "mixed"),   # キリン 体重=カード
    32:  (2.1,   18,     40, "extinct",     "card"),     # ヴェロキラプトル
    33:  (5,     3000,   90, "endangered",  "card"),    # カバ
    34:  (0.38,  1,      10, "extinct",     "mixed"),   # アノマロカリス 全長=カード
    35:  (18.8,  20000,  5,  "endangered",  "card"),    # ジンベエザメ
    36:  (2.5,   400,    80, "extinct",     "mixed"),   # サーベルタイガー 体重=カード
    37:  (0.3,   0.5,    45, "extant",      "mixed"),   # ピラニア 全長=カード
    38:  (7.25,  35,     25, "extinct",     "card"),    # プテラノドン（翼開長を代表サイズに）
    39:  (16,    57000,  20, "endangered",  "card"),    # マッコウクジラ
    40:  (3,     500,    70, "legend",      "general"),  # グリフィン
    41:  (1,     1,      10, "endangered",  "mixed"),   # ウナギ 大きさ=カード
    42:  (8.5,   9000,   55, "extinct",     "card"),    # トリケラトプス
    43:  (21,    65000,  60, "original",    "card"),    # ヨルノドン
    44:  (9,     4200,   40, "extinct",     "card"),    # ステゴサウルス
    45:  (3,     650,    10, "extant",      "card"),    # イルカ
    46:  (1,     10,     2,  "extinct",     "mixed"),   # ドードー 体重=カード
    47:  (2.5,   250,    82, "endangered",  "mixed"),   # ライオン 体重=カード
    48:  (22,    35000,  15, "extinct",     "card"),    # ブラキオサウルス
    49:  (0.6,   4,      3,  "extant",      "card"),    # ナマケモノ
    50:  (1.5,   10,     25, "legend",      "general"),  # フェニックス
    51:  (1.8,   227,    50, "endangered",  "card"),    # ゴリラ
    52:  (0.5,   0.75,   2,  "extinct",     "card"),    # 始祖鳥
    53:  (3,     50,     8,  "extant",      "general"),  # タコ（ミズダコ基準）
    54:  (3.37,  389,    85, "endangered",  "mixed"),   # トラ（research値）
    55:  (1.06,  30,     10, "extinct",     "mixed"),   # ホビット 身長=research
    56:  (0.72,  10,     12, "endangered",  "mixed"),   # コアラ 体長=カード
    298: (1.96,  94,     5,  "extant",      "mixed"),   # ボルト 身長=research
}

def main():
    path = os.path.join(HERE, "episodes.json")
    with open(path, encoding="utf-8") as f:
        eps = json.load(f)
    targets = [e for e in eps if e["status"] in ("published", "scheduled", "in_production")]
    assert len(targets) == 57, len(targets)
    assert {e["no"] for e in targets} == set(STATS), (
        {e["no"] for e in targets} ^ set(STATS))
    from collections import Counter
    cnt = Counter()
    for e in targets:
        length, weight, danger, status, src = STATS[e["no"]]
        e["stats"] = {"length_m": length, "weight_kg": weight,
                      "danger": danger, "status": status}
        cnt[src] += 1
    with open(path, "w", encoding="utf-8") as f:
        json.dump(eps, f, ensure_ascii=False, indent=1)
    print("stats injected:", len(targets), "episodes; sources:", dict(cnt))

if __name__ == "__main__":
    main()
