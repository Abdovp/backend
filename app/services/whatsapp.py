import logging

import requests

from app.core.config import get_settings
from app.services.phone import normalize_moroccan_phone

logger = logging.getLogger(__name__)


def build_customer_whatsapp_message(order) -> str:
    total_quantity = sum(int(getattr(item, "quantity", 0) or 0) for item in getattr(order, "items", []) or [])
    return (
        "السلام عليكم كنتي طلبتي من عندنا شاحن السيارة.\n"
        "بغيت نعرف فين ساكن بالضبط باش غدا او بعد غد توصلك انشاألله.\n"
        f"العدد: {total_quantity}."
    )


def format_whatsapp_recipient(phone: str) -> str | None:
    normalized = normalize_moroccan_phone(phone) or phone.strip()
    if not normalized:
        return None
    if normalized.startswith("+"):
        return normalized
    if normalized.startswith("00"):
        return "+" + normalized[2:]
    if normalized.startswith("0"):
        return "+212" + normalized[1:]
    if normalized.startswith("212"):
        return "+" + normalized
    return normalized


def notify_customer_whatsapp(order) -> bool:
    settings = get_settings()
    if not settings.whatsapp_enabled:
        return False

    token = settings.whatsapp_token
    phone_number_id = settings.whatsapp_phone_number_id
    if not token or not phone_number_id:
        logger.warning("WhatsApp customer notification is enabled but missing token or phone number ID")
        return False

    recipient = format_whatsapp_recipient(order.phone)
    if not recipient:
        logger.warning("WhatsApp customer notification skipped: invalid recipient phone")
        return False

    payload = {
        "messaging_product": "whatsapp",
        "to": recipient,
        "type": "text",
        "text": {"body": build_customer_whatsapp_message(order)},
    }
    url = f"https://graph.facebook.com/{settings.whatsapp_api_version}/{phone_number_id}/messages"

    try:
        response = requests.post(
            url,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
            },
            json=payload,
            timeout=20,
        )
        if not response.ok:
            logger.warning(
                "WhatsApp customer notification HTTP %s: %s",
                response.status_code,
                response.text[:500],
            )
            return False
        return True
    except Exception as exc:
        logger.warning("WhatsApp customer notification failed: %s", exc)
        return False
