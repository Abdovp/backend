import unittest

from app.services.whatsapp import build_customer_whatsapp_message


class WhatsAppMessageTests(unittest.TestCase):
    def test_build_customer_whatsapp_message_uses_total_quantity(self):
        order = type("Order", (), {
            "phone": "+212612345678",
            "items": [
                type("Item", (), {"quantity": 1})(),
                type("Item", (), {"quantity": 2})(),
            ],
        })()

        message = build_customer_whatsapp_message(order)

        self.assertIn("السلام عليكم", message)
        self.assertIn("العدد: 3", message)
        self.assertIn("كنتي طلبتي من عندنا شاحن السيارة", message)


if __name__ == "__main__":
    unittest.main()
