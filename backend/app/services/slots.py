"""Appointment slot generation. Times are Indian Standard Time (UTC+05:30)."""
from datetime import date, datetime, time, timedelta, timezone

IST = timezone(timedelta(hours=5, minutes=30))


def generate_slots(day: date, start: time, end: time, slot_minutes: int) -> list[tuple[datetime, datetime]]:
    """Cut a working window into equal slots. 09:00-12:00 at 15 min -> 12 slots."""
    cur = datetime.combine(day, start, tzinfo=IST)
    stop = datetime.combine(day, end, tzinfo=IST)
    step = timedelta(minutes=slot_minutes)
    slots = []
    while cur + step <= stop:
        slots.append((cur, cur + step))
        cur += step
    return slots
