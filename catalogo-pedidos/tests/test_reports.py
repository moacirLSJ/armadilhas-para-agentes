import pytest


def test_monthly_report(example_client):
    rows = example_client.get("/reports/monthly", params={"month": "2025-10"}).json()
    assert rows == [
        {"item_id": 1, "title": "Caneca", "units": 3, "total_cents": 7500},
        {"item_id": 2, "title": "Caderno", "units": 1, "total_cents": 1800},
    ]


def test_month_without_orders(example_client):
    assert example_client.get("/reports/monthly", params={"month": "2024-01"}).json() == []


@pytest.mark.parametrize("month", ["2025-13", "outubro", "2025"])
def test_rejects_invalid_month(example_client, month):
    assert example_client.get("/reports/monthly", params={"month": month}).status_code == 422
