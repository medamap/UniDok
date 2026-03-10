(テンプレートのコピー・全チェック済みバージョン)

# TMP フォントアセットの自動生成

## 目的
`-batchmode` の CLI から TMP SDF フォントアセットを自動生成できるかを実験する。

## 実験結果

### ✅ batchmode での自動生成に成功！

```
Character set: 7272 chars
Missing chars (18): 制御文字のみ（実用上問題なし）
Font asset created: Assets/Fonts/BIZ_UDPGothic/BIZUDPGothic-Regular SDF.asset
Exit code: 0
```

## 手順
- [x] `HeadlessBuilder.CreateTMPFontAsset()` を実装する
- [x] BIZUDPGothic-Regular.ttf + japanese_full.txt で batchmode 実行する
- [x] `BIZUDPGothic-Regular SDF.asset` が生成されることを確認する（4.6KB）
- [x] 18文字のみ欠損（制御文字のみ）で実用上問題ないことを確認する
