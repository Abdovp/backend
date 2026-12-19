import unittest
from datetime import date, datetime

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.database import Base
from app.models.order import Order
from app.services.admin import get_admin_metrics


class AdminMetricsTests(unittest.TestCase):
    def test_orders_and_revenue_include_blocked_ips_and_non_morocco_orders(self):
        engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(engine)

        with Session(engine) as db:
            db.add_all(
                [
                    Order(
                        event_id="blocked-foreign-order",
                        customer_name="Test A",
                        address="Address A",
                        phone="0600000001",
                        total=150,
                        status="pending",
                        client_ip="198.51.100.10",
                        country_code="US",
                        created_at=datetime(2026, 12, 19, 12),
                    ),
                    Order(
                        event_id="blocked-morocco-order",
                        customer_name="Test B",
                        address="Address B",
                        phone="0600000002",
                        total=200,
                        status="pending",
                        client_ip="198.51.100.20",
                        country_code="MA",
                        created_at=datetime(2026, 12, 19, 13),
                    ),
                ]
            )
            db.commit()

            metrics = get_admin_metrics(
                db,
                date(2026, 12, 19),
                date(2026, 12, 19),
                morocco_only=True,
                exclude_ips=["198.51.100.10", "198.51.100.20"],
            )

        self.assertEqual(metrics.orders, 2)
        self.assertEqual(metrics.revenue, 350.0)
        self.assertEqual(metrics.daily[0].orders, 2)
        self.assertEqual(metrics.daily[0].revenue, 350.0)


if __name__ == "__main__":
    unittest.main()