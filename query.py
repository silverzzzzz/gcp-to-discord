"""
BigQueryクエリ定義
GCP Billing Exportから課金データを取得するクエリ
"""
from datetime import datetime, timedelta


def get_date_info():
    """日付情報を取得"""
    today = datetime.now()
    previous_date = (today - timedelta(days=1)).strftime("%Y-%m-%d")
    current_month = today.strftime("%Y%m")
    is_first_day = today.strftime("%d")
    return previous_date, current_month, is_first_day


def get_first_export_time_query(data_set: str) -> str:
    """最初のエクスポート日時を取得するクエリ"""
    return f"""
SELECT
    MIN(export_time) AS first_date
FROM `{data_set}`
"""


def get_last_export_time_query(data_set: str) -> str:
    """最後のエクスポート日時を取得するクエリ"""
    return f"""
SELECT
    MAX(export_time) AS last_date
FROM `{data_set}`
"""


def get_total_cost_query(data_set: str, invoice_month: str) -> str:
    """合計コストを取得するクエリ"""
    return f"""
SELECT
    SUM(CAST(cost AS FLOAT64)) AS total_cost
FROM `{data_set}`
WHERE invoice.month = "{invoice_month}"
"""


def get_cost_per_project_query(data_set: str, invoice_month: str) -> str:
    """プロジェクト別コストを取得するクエリ"""
    return f"""
SELECT
    project.name AS name,
    SUM(CAST(cost AS FLOAT64)) AS cost
FROM `{data_set}`
WHERE invoice.month = "{invoice_month}"
GROUP BY 1
ORDER BY 2 DESC
"""


def get_cost_per_project_and_service_query(data_set: str, invoice_month: str) -> str:
    """プロジェクト別・サービス別コストを取得するクエリ"""
    return f"""
SELECT
    project.name AS name,
    service.description AS description,
    SUM(CAST(cost AS FLOAT64)) AS cost
FROM `{data_set}`
WHERE invoice.month = "{invoice_month}"
GROUP BY 1, 2
ORDER BY 1, 3 DESC
"""


def get_cost_per_service_query(data_set: str, invoice_month: str) -> str:
    """サービス別コスト（プロジェクト横断）を取得するクエリ"""
    return f"""
SELECT
    service.description AS description,
    SUM(CAST(cost AS FLOAT64))
    - SUM(IFNULL((SELECT SUM(CAST(c.amount AS FLOAT64))
                  FROM UNNEST(credits) AS c), 0))
    AS cost
FROM `{data_set}`
WHERE invoice.month = "{invoice_month}"
GROUP BY 1
ORDER BY 2 DESC
"""

