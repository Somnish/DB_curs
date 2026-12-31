from datetime import date, timedelta

from django.contrib.admin.views.decorators import staff_member_required
from django.db import connection
from django.shortcuts import render

REVENUE_SQL = """
    SELECT t.period,
           COUNT(DISTINCT t.order_id),
           SUM(t.service_sum),
           SUM(t.part_sum),
           SUM(t.service_sum + t.part_sum)
    FROM (
        SELECT o.id AS order_id,
               DATE_FORMAT(o.date_completed, '%%Y-%%m') AS period,
               os.quantity * os.price AS service_sum,
               0 AS part_sum
        FROM orders o
        JOIN order_services os ON os.order_id = o.id
        WHERE o.status IN ('виконано', 'видано')
          AND o.date_completed >= %s AND o.date_completed < %s
        UNION ALL
        SELECT o.id,
               DATE_FORMAT(o.date_completed, '%%Y-%%m'),
               0,
               op.quantity * op.price
        FROM orders o
        JOIN order_parts op ON op.order_id = o.id
        WHERE o.status IN ('виконано', 'видано')
          AND o.date_completed >= %s AND o.date_completed < %s
    ) AS t
    GROUP BY t.period
    ORDER BY t.period
"""

MASTERS_SQL = """
    SELECT CONCAT(e.last_name, ' ', e.first_name),
           p.name,
           COUNT(DISTINCT o.id),
           COUNT(DISTINCT CASE
                 WHEN o.status IN ('прийнято', 'в роботі', 'очікує запчастини')
                 THEN o.id END),
           SUM(os.quantity),
           SUM(os.quantity * os.price)
    FROM order_services os
    JOIN orders o ON o.id = os.order_id
    JOIN employees e ON e.id = os.employee_id
    JOIN positions p ON p.id = e.position_id
    WHERE o.status <> 'скасовано'
      AND o.date_received >= %s AND o.date_received < %s
    GROUP BY e.id, e.last_name, e.first_name, p.name
    ORDER BY SUM(os.quantity * os.price) DESC
"""

PARTS_SQL = """
    SELECT pt.article,
           pt.name,
           COUNT(DISTINCT o.id),
           SUM(op.quantity),
           SUM(op.quantity * op.price),
           pt.stock_quantity
    FROM order_parts op
    JOIN orders o ON o.id = op.order_id
    JOIN parts pt ON pt.id = op.part_id
    WHERE o.status IN ('виконано', 'видано')
      AND o.date_completed >= %s AND o.date_completed < %s
    GROUP BY pt.id, pt.article, pt.name, pt.stock_quantity
    ORDER BY SUM(op.quantity) DESC, pt.name
"""


def run_query(sql, params):
    with connection.cursor() as cursor:
        cursor.execute(sql, params)
        return cursor.fetchall()


def read_date(text, default):
    try:
        return date.fromisoformat(text)
    except (TypeError, ValueError):
        return default


@staff_member_required
def reports(request):
    date_from = read_date(request.GET.get("date_from"), date(2026, 1, 1))
    date_to = read_date(request.GET.get("date_to"), date.today())
    # Верхня межа — наступний день, щоб врахувати весь останній день
    period = [date_from, date_to + timedelta(days=1)]

    revenue = run_query(REVENUE_SQL, period + period)
    masters = run_query(MASTERS_SQL, period)
    parts = run_query(PARTS_SQL, period)

    charts = {
        "revenue": {
            "labels": [row[0] for row in revenue],
            "services": [float(row[2]) for row in revenue],
            "parts": [float(row[3]) for row in revenue],
        },
        "masters": {
            "labels": [row[0] for row in masters],
            "values": [float(row[5]) for row in masters],
        },
        "parts": {
            "labels": [row[1] for row in parts[:10]],
            "values": [float(row[3]) for row in parts[:10]],
        },
    }

    return render(request, "repair/reports.html", {
        "date_from": date_from.isoformat(),
        "date_to": date_to.isoformat(),
        "revenue": revenue,
        "total_services": sum(row[2] for row in revenue),
        "total_parts": sum(row[3] for row in revenue),
        "total": sum(row[4] for row in revenue),
        "masters": masters,
        "parts": parts,
        "charts": charts,
    })
