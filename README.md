# かおマップ｜顔のセルフケア動画集

顔のセルフケア動画（指圧・ツボ押し／ほぐし・マッサージ／表情筋トレーニング）を、顔マップで部位別に探せる閲覧ページです。「からだマップ」（RimgO/selfcare-body-map）の顔特化版。

- 部位をタップ → その部位の動画一覧 → ページ内で再生
- ケアの種類、お悩み、出典チャンネル、長さ、キーワードで絞り込み
- YouTube複数チャンネルとInstagram（salon叶 @matsuesaron のリール）を混在させ、出典チップで切り替え

## 更新方法
1. `tools/videos.tsv`（出典キー・動画ID・長さ・タイトル・[チャンネル名]）に追記
   - Instagramリールは長さ空欄・IDにリールのショートコードを入れる（`PLATFORM`で`ig`指定した出典は埋め込みがInstagramになる）
   - 出典キーは `tools/classify.py` の `SOURCES` に定義。新チャンネルはここに1行追加
2. `python3 tools/classify.py tools/videos.tsv data.json`
3. `python3 tools/build.py YYYY-MM-DD` → `index.html` を生成

動画の著作権は各権利者に帰属します。本ページはリンク・埋め込みによる紹介のみを行います。
