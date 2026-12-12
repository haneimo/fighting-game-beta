# fighting-game-beta

[Ikemen GO](https://github.com/ikemen-engine/Ikemen-GO)（MUGEN互換の格闘ゲームエンジン）をベースにした格闘ゲーム。

## 構成

```
engine/Ikemen-GO/   エンジン本体 (git submodule, 改造せず固定コミットで追従)
game/               実行ディレクトリ。ここにコンテンツを積み上げる
  chars/            キャラクター (chars/<name>/<name>.def ...)
  stages/           ステージ (.def + .sff)
  sound/            共通サウンド
  data/             select.def / system.zss / common.cmd など (エンジン既定からコピー、編集可)
  external/         スクリプト・シェーダ・mods
  font/             フォント
  save/             セーブ・設定 (git管理外)
scripts/            ビルド・起動スクリプト
```

エンジンのバイナリ (`game/Ikemen_GO`) はビルド成果物で git 管理外です。

## ビルド (Linux / Ubuntu)

```bash
git clone --recurse-submodules <this repo>
./scripts/install-deps-ubuntu.sh   # 依存パッケージ
./scripts/build.sh                 # engine をビルドし game/Ikemen_GO に配置
./scripts/run.sh                   # 起動
```

- Ikemen GO は **Go 1.27 以上**が必要です。`GOTOOLCHAIN=auto` により、手元の Go が古くても自動取得されます。
- FFmpeg / libvpx はエンジンの build.sh が最小構成をローカルビルドします（初回のみ時間がかかります。ディストリ標準の FFmpeg 6.x は古く、そのままでは通りません）。
- 他OSは `engine/Ikemen-GO/BUILDING.md` を参照。

## キャラ・ステージの追加

- キャラ: `game/chars/<name>/` に配置し、`game/data/select.def` の `[Characters]` に `<name>` を追記。
- ステージ: `game/stages/<name>.def` を置き、`select.def` の `[ExtraStages]` に追記。
- ライセンス不明のMUGEN素材は入れないこと（自作またはライセンス明確なもののみ）。

## エンジン更新

```bash
git -C engine/Ikemen-GO fetch origin && git -C engine/Ikemen-GO checkout <tag-or-commit>
git add engine/Ikemen-GO
```
`game/data` / `game/external` はコピーなので、アップデート時はエンジン側の差分を確認して取り込みます。
