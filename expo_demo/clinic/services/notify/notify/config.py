"""Runtime configuration, read from the environment (see .env.example)."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CLINIC_ROOT = BASE_DIR.parent.parent


@dataclass(frozen=True)
class Settings:
    db_path: Path
    report_dir: Path
    service_token: str
    sms_endpoint: str
    sms_sender: str
    reminder_hours_before: int


def load() -> Settings:
    return Settings(
        db_path=Path(os.environ.get("CLINIC_DB_PATH", CLINIC_ROOT / "web" / "storage" / "clinic.sqlite")),
        report_dir=Path(os.environ.get("CLINIC_REPORT_DIR", CLINIC_ROOT / "web" / "storage" / "reports")),
        service_token=os.environ.get("NOTIFY_SERVICE_TOKEN", ""),
        sms_endpoint=os.environ.get("SMS_ENDPOINT", "https://api.sms-gateway.example/v2/messages"),
        sms_sender=os.environ.get("SMS_SENDER", "XINGAN"),
        reminder_hours_before=int(os.environ.get("REMINDER_HOURS_BEFORE", "20")),
    )
