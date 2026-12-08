from datetime import date, time

from app.services.slots import generate_slots


def test_morning_window_15_min_gives_12_slots():
    slots = generate_slots(date(2026, 12, 8), time(9, 0), time(12, 0), 15)
    assert len(slots) == 12
    assert slots[0][0].hour == 9 and slots[-1][1].hour == 12


def test_last_partial_slot_is_dropped():
    # 09:00-10:00 in 25 min steps fits only 2 full slots (09:00-09:25, 09:25-09:50)
    assert len(generate_slots(date(2026, 12, 8), time(9, 0), time(10, 0), 25)) == 2


def test_slots_do_not_overlap():
    slots = generate_slots(date(2026, 12, 8), time(9, 0), time(13, 0), 20)
    for (_, end), (start, _) in zip(slots, slots[1:]):
        assert end == start
