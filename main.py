"""
GCP課金状況をDiscordに通知するCloud Functions
"""
import os
import json
import urllib3
from google.cloud import bigquery
from typing import List
import query

# 環境変数から設定を取得
DISCORD_WEBHOOK_URL = os.environ.get("DISCORD_WEBHOOK_URL")
DATA_SET = os.environ.get("DATA_SET")


class TextFormat:
    """課金データをフォーマットするクラス"""

    def __init__(self, data_set: str) -> None:
        """BigQueryからデータを取得してフォーマット"""
        # 日付情報を取得
        previous_date, current_month, is_first_day = query.get_date_info()

        # クエリを実行
        first_export_time_rows = self.get_rows(
            query.get_first_export_time_query(data_set)
        )
        last_export_time_rows = self.get_rows(
            query.get_last_export_time_query(data_set)
        )
        total_rows = self.get_rows(
            query.get_total_cost_query(data_set, current_month)
        )
        per_project_rows = self.get_rows(
            query.get_cost_per_project_query(data_set, current_month)
        )
        self.per_project_service_rows = self.get_rows(
            query.get_cost_per_project_and_service_query(data_set, current_month)
        )
        per_service_rows = self.get_rows(
            query.get_cost_per_service_query(data_set, current_month)
        )

        # データをフォーマット
        first_date = (
            list(first_export_time_rows)[0].first_date
            if first_export_time_rows
            else "N/A"
        )
        last_date = (
            list(last_export_time_rows)[0].last_date
            if last_export_time_rows
            else previous_date
        )

        self.data = [
            [f"計測開始日 : {first_date}"],
            [
                f"最終計測日 : {previous_date}"
                if is_first_day == "01"
                else f"最終計測日 : {last_date}"
            ],
            [f"¥{'{:,}'.format(int(row.total_cost))}" for row in total_rows],
            [
                f"{row.name} : ¥{'{:,}'.format(int(row.cost))}"
                for row in per_project_rows
            ],
            [
                f"{row.description} : ¥{'{:,}'.format(int(row.cost))}"
                for row in per_service_rows
            ],
        ]

    def get_rows(self, query_str: str) -> object:
        """BigQueryからデータを取得"""
        client = bigquery.Client()
        query_job = client.query(query_str)
        rows = query_job.result()
        return rows

    def section_generator(self, data: List) -> str:
        """セクション用のテキストを生成"""
        section_text = "\n".join(data)
        return section_text

    def section_generator_pp(self, rows: object) -> str:
        """プロジェクト別・サービス別のセクションを生成"""
        project_check = []
        grouped_project = {}
        for row in rows:
            if row.name not in project_check:
                project_check.append(row.name)
                grouped_project[row.name] = []
            grouped_project[row.name].append(
                f"- {row.description} : ¥{'{:,}'.format(int(row.cost))}"
            )

        data = []
        for project in grouped_project:
            if data:
                data.append("")
            data.append(f"■ {project}")
            for line in grouped_project[project]:
                data.append(line)
        section_text = "\n".join(data)
        return section_text

    def text_generator(self) -> str:
        """Discord用のメッセージ本文を生成"""
        body = f"""【期間】
{self.section_generator(self.data[0])}
{self.section_generator(self.data[1])}

【Google Cloud 利用料金合計】
```
{self.section_generator(self.data[2])}
```
【プロジェクト別料金】
```
{self.section_generator(self.data[3])}
```
【プロジェクト毎のサービス別料金】
```
{self.section_generator_pp(self.per_project_service_rows)}
```
【プロジェクト横断サービス別料金】
```
{self.section_generator(self.data[4])}
```
"""
        return body


def notify_discord(request):
    """
    Cloud Functionsのエントリーポイント
    Discord Webhookに課金情報を送信
    """
    # 環境変数の検証
    if not DISCORD_WEBHOOK_URL:
        raise ValueError("DISCORD_WEBHOOK_URL environment variable is not set")
    if not DATA_SET:
        raise ValueError("DATA_SET environment variable is not set")

    # 課金データを取得してフォーマット
    body = TextFormat(DATA_SET).text_generator()

    # Discord Webhookに送信
    http = urllib3.PoolManager()
    msg = {"content": body}

    encoded_msg = json.dumps(msg).encode("utf-8")
    resp = http.request("POST", DISCORD_WEBHOOK_URL, body=encoded_msg)

    print(f"Discord response status: {resp.status}")
    print(f"Response body: {resp.data.decode('utf-8')}")

    return {"status": "success", "message": body}

