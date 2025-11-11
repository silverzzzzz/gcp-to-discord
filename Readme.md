# GCP課金状況をDiscordに通知

GCPの課金状況を毎日DiscordのWebhookに通知するCloud Functionsプロジェクトです。

## 概要

このプロジェクトは、GCP Billing ExportのデータをBigQueryから取得し、DiscordのWebhookに課金情報を送信します。

## 機能

- BigQueryからGCPの課金データを取得
- 以下の情報をDiscordに通知:
  - 計測期間（開始日・最終計測日）
  - Google Cloud利用料金合計
  - プロジェクト別料金
  - プロジェクト毎のサービス別料金
  - プロジェクト横断サービス別料金

## セットアップ

### 1. 前提条件

- GCPプロジェクトが設定されていること
- GCP Billing ExportがBigQueryに設定されていること
- DiscordのWebhook URLを取得していること

### 2. 環境変数の設定

`.env.sample`をコピーして`.env`ファイルを作成し、以下の値を設定してください:

```bash
cp .env.sample .env
```

`.env`ファイルに以下を設定:
- `DISCORD_WEBHOOK_URL`: DiscordのWebhook URL
- `DATA_SET`: BigQueryのデータセット名（Billing Exportでエクスポートされたデータセット）

### 3. Cloud Functionsへのデプロイ

```bash
# Cloud Functionsにデプロイ
gcloud functions deploy notify_discord \
  --runtime python311 \
  --trigger-http \
  --entry-point notify_discord \
  --set-env-vars DISCORD_WEBHOOK_URL=${DISCORD_WEBHOOK_URL},DATA_SET=${DATA_SET} \
  --source .
```

### 4. Cloud Schedulerで定期実行を設定

毎日9時に実行する例:

```bash
gcloud scheduler jobs create http gcp-billing-notification \
  --schedule="0 9 * * *" \
  --uri="https://REGION-PROJECT_ID.cloudfunctions.net/notify_discord" \
  --http-method=GET \
  --oidc-service-account-email=SERVICE_ACCOUNT@PROJECT_ID.iam.gserviceaccount.com
```

## ファイル構成

- `main.py`: Cloud Functionsのエントリーポイント
- `query.py`: BigQueryクエリ定義
- `requirements.txt`: Python依存パッケージ
- `.env.sample`: 環境変数のサンプルファイル
- `.gitignore`: Git除外設定

## 必要な権限

Cloud Functionsの実行サービスアカウントには以下の権限が必要です:

- `roles/bigquery.jobUser`: BigQueryクエリの実行
- `roles/bigquery.dataViewer`: Billing Exportデータセットの読み取り

## 注意事項

- `.env`ファイルは機密情報を含むため、Gitにコミットしないでください
- `.env.sample`はコミット可能です（実際の値は含まれていません）

## ライセンス
