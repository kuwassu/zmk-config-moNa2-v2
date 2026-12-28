# moNa2 COROPIT / torabo-layout

[操作ガイド](docs/index.html) · [全12層の配列図](keymap-drawer/mona2.svg) · [キーマップ](config/mona2.keymap)

moNa2 v2 の COROPIT 版に torabo-tsuki の Windows／Mac 配列を移植しました。操作ガイドは `docs/index.html` をダウンロードしてブラウザで開くと、レイヤー切替と35コンボの検索が使えます。

| 操作 | 結果 |
| --- | --- |
| Q＋W ／ A＋S | Esc ／ Tab（45ms以内） |
| T＋Y ／ G＋H | Windows ／ Mac（150ms休止後、45ms以内） |
| Bspc 長押し | 記号・編集・矢印 |
| Space 長押し | 数字。S＋D ／ D＋F で前後のタブ |
| Fn＋J ／ Fn＋K | 行頭 ／ 行末（Windows は Home ／ End、Mac は ⌘＋← ／ ⌘＋→） |
| Space 右隣を長押し | Fn。右ボールでウィンドウ配置、D で Explorer／Finder |
| 左親指 Shift ＋右ボール ← → | 前後のタブ |
| Enter 長押し＋右ボール | スクロール。H／J／K で自由／縦／横 |
| J＋K ／ K＋L ／ J＋K＋L | 左／右／中クリック（基本・数字・記号層） |
| J＋K＋L＋Enter | 接続管理。Esc または Enter で戻る |

記号層（Bspc長押し）では、左親指Shift＋カンマで＋、Shift＋ピリオドで＊。M＋カンマ、カンマ＋ピリオドは角括弧（日本語入力時は「 」）です。

Mac の F13（Space 右隣）、F14（Bspc＋Space）、Finder とウィンドウ配置は Mac Trio 側の設定に依存します。左エンコーダーはスクロール用です。

## 配列図

オレンジは2キー（境目の左右、または細線の両端）、緑は3キー（上側）、紫は4キー（下側）の同時押しです。バッジのキー名は基本配列の位置を示します。上段は短押し、下段は長押し。▽ は下の層を引き継ぎ、— は無効です。記号は JIS 配列を想定しています。

![moNa2 COROPIT の42キー・12レイヤー](keymap-drawer/mona2.svg)

## 接続と書き込み

- BT層の左下3キーは、左端が「前へ」、中央は単独で無効、右端が「次へ」。0〜6を循環し、OS配列を変えずにBT層に残ります。切替後はEscかEnterで戻ります。3キー同時押しは現在の登録を削除するので、移動は1キーずつ押してください。
- 右側のRGBはWindows・Macとも通常は消灯し、配列が変わると青で1回（約150ms）光ります。両OS共通でBT層は緑、記号層は青、数字層は水色です。充電中はXIAO nRF52840基板の専用ランプが点灯し、満充電で消灯します。接続・電池の一時表示が終わってから確認してください。
- 接続管理で Y／U／I／O／P／H／J を押すと順に接続先 0〜6 を選択し、偶数は Windows、奇数は Mac に切り替わります。
- [DYA Studio](https://studio.dya.cormoran.works/) は右側を USB 接続し、接続管理で左親指 Shift の位置を押して解除します。Studio で保存した配列が図より優先される場合があります。
- `bash scripts/docker.sh` でビルドし、左に `firmware/mona2_left.uf2`、右に `firmware/mona2_right_COROPIT.uf2` を書き込みます。PMW3610 は 600 CPI、X／Y 反転済みです。初回は両配列、ボールの方向、エンコーダー、Studio 接続を確認してください。

## ドキュメントの更新

`python3 scripts/draw.py` で操作ガイド、SVG、[配列データ](keymap-drawer/mona2.yaml) を再生成します。キー位置は `config/mona2.json`、各層とコンボは `config/mona2.keymap`、操作説明は `scripts/manual.html` にあります。

[上流版の資料](docs/upstream.md) は標準配列用です。移植元は moNa2 v2 の b62082a と torabo-tsuki の d73b533 です。
