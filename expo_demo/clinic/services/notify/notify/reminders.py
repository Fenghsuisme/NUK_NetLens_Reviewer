"""Appointment reminders: text patients the evening before their visit."""
from __future__ import annotations

import asyncio
import datetime as dt
import logging

from . import db
from .config import load
from .sms import SmsClient

log = logging.getLogger(__name__)
TAIPEI = dt.timezone(dt.timedelta(hours=8))

TEMPLATE = "【杏安診所】{name} 您好，提醒您 {when} {doctor} 醫師門診，您的號碼為 {queue_no} 號。如需取消請至官網辦理。"


def reminder_window(now: dt.datetime | None = None) -> tuple[str, str]:
    now = now or dt.datetime.utcnow().replace(tzinfo=dt.timezone.utc).astimezone(TAIPEI)
    hours = load().reminder_hours_before
    start = now + dt.timedelta(hours=hours - 1)
    end = now + dt.timedelta(hours=hours + 1)
    return start.strftime("%Y-%m-%d %H:%M"), end.strftime("%Y-%m-%d %H:%M")


async def _send_one(client: SmsClient, row) -> bool:
    text = TEMPLATE.format(name=row["name"], when=row["slot_time"], doctor=row["doctor"], queue_no=row["queue_no"])
    loop = asyncio.get_event_loop()
    ok = await loop.run_in_executor(None, client.send, row["phone"], text)
    if ok:
        db.mark_reminded(row["id"], dt.datetime.utcnow().isoformat(timespec="seconds"))
    return ok


async def run_batch() -> dict:
    start, end = reminder_window()
    rows = db.due_reminders(start, end)
    client = SmsClient()
    results = await asyncio.gather(*(_send_one(client, r) for r in rows))
    sent = sum(1 for r in results if r)
    log.info("reminders window=%s~%s due=%d sent=%d", start, end, len(rows), sent)
    return {"window": [start, end], "due": len(rows), "sent": sent}


def run() -> dict:
    loop = asyncio.get_event_loop()
    return loop.run_until_complete(run_batch())
