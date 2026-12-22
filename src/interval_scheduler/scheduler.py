"""Greedy interval-scheduling algorithms: selecting the maximum
number of non-overlapping activities (the classic "activity
selection" problem, provably optimal when greedily sorted by end
time), and computing the minimum number of concurrent rooms/
resources a set of intervals actually needs via a sweep-line pass
over start/end events."""

from __future__ import annotations

__all__ = ["Interval", "min_resources_required", "select_max_activities"]

Interval = tuple[float, float]


def _validate(intervals: list[Interval]) -> None:
    for start, end in intervals:
        if start > end:
            raise ValueError(f"interval start must not be after its end: ({start}, {end})")


def select_max_activities(intervals: list[Interval]) -> list[Interval]:
    """Greedily picks the largest possible set of non-overlapping
    intervals. Intervals are treated as half-open [start, end): two
    intervals that merely touch (one's end equals the other's
    start) do NOT conflict - that is the standard convention for
    this problem (think "this meeting room is free again exactly
    when the next one starts"), and getting it backwards (requiring
    a strict gap) would silently reject perfectly valid back-to-back
    schedules."""
    _validate(intervals)
    if not intervals:
        return []

    # Sorting by end time first is what makes the greedy choice
    # provably optimal: always picking the activity that finishes
    # soonest leaves the most remaining time free for everything
    # else, and this exchange-argument result is a classic proof,
    # not an assumption this implementation is just hoping holds.
    sorted_intervals = sorted(intervals, key=lambda interval: interval[1])

    selected = [sorted_intervals[0]]
    last_end = sorted_intervals[0][1]
    for interval in sorted_intervals[1:]:
        start, end = interval
        if start >= last_end:
            selected.append(interval)
            last_end = end

    return selected


def min_resources_required(intervals: list[Interval]) -> int:
    """The minimum number of concurrent rooms/resources needed so
    that no two overlapping intervals are ever assigned the same
    one - found via a sweep line over every start (+1 concurrent
    interval) and end (-1) event, tracking the running maximum."""
    _validate(intervals)
    if not intervals:
        return 0

    # Each event is (time, delta); an end event is ordered BEFORE a
    # start event at the exact same time, which is what correctly
    # implements the half-open [start, end) convention - an
    # interval ending at time t has already freed its resource by
    # the time another interval starting at t needs one, so they
    # should never be double-counted as concurrent.
    events = []
    for start, end in intervals:
        events.append((start, 1))
        events.append((end, -1))
    events.sort(key=lambda event: (event[0], event[1]))

    concurrent = 0
    peak_concurrent = 0
    for _, delta in events:
        concurrent += delta
        peak_concurrent = max(peak_concurrent, concurrent)

    return peak_concurrent
