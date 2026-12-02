# kabu-chart

日本株の自作チャート。ローソク足(日足・週足・月足)に移動平均・ボリンジャーバンド・一目均衡表を重ね、出来高・RSI・MACD・ROC・ストキャスティクスを下段に表示します。PCとスマホの両方で使えます。

- 画面: `index.html`(GitHub Pages で公開)
- 銘柄の追加・削除: `symbols.txt` を編集(1行に「コード 名前」)
- データ更新: GitHub Actions が平日17:00(日本時間)に `scripts/fetch.py` を実行し、`data/` を更新
- 手元のCSVも画面の「CSVを読み込む」から表示できます

株価は yfinance 経由で Yahoo!ファイナンスから非公式に取得しています。個人利用の範囲で使ってください。
チャート描画には TradingView Lightweight Charts™(Apache-2.0)を使っています。
