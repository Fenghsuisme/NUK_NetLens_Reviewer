"""SMS gateway client (every8d-style REST API)."""
from __future__ import annotations

import logging
import os

import requests

from .config import load

log = logging.getLogger(__name__)


class SmsClient:
    timeout = 8

    def __init__(self, api_key: str | None = None):
        settings = load()
        self.endpoint = settings.sms_endpoint
        self.sender = settings.sms_sender
        # 金鑰改由環境變數提供，不寫死在程式碼裡
        self.api_key = api_key or os.environ.get("SMS_API_KEY", "")

    def send(self, phone: str, text: str) -> bool:
        resp = requests.post(
            self.endpoint,
            json={"to": phone, "from": self.sender, "text": text},
            headers={"Authorization": f"Bearer {self.api_key}"},
            timeout=self.timeout,
        )
        if resp.status_code >= 400:
            log.warning("sms failed %s: %s", resp.status_code, resp.text[:200])
            return False
        return True
