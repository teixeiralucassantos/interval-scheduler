# interval-scheduler

Greedy interval-scheduling algorithms built from scratch: selecting
the maximum number of non-overlapping activities (classic "activity
selection"), and computing the minimum number of concurrent rooms/
resources a set of intervals needs.

## Decisions worth knowing

- **Intervals are treated as half-open `[start, end)`: two intervals
  that merely touch (one's end equals the other's start) do NOT
  conflict.** This is the standard convention for this problem - a
  meeting room is free again exactly when the next meeting starts -
  and getting it backwards (requiring a strict gap) would silently
  reject perfectly valid back-to-back schedules. Both functions, and
  their tests, apply this convention consistently.
- **`select_max_activities` sorts by end time first, not start time
  or duration.** This is what makes the greedy choice provably
  optimal: always picking the activity that finishes soonest leaves
  the most remaining time free for everything else - a classic
  exchange-argument result, not just an assumption this
  implementation hopes holds, and it's verified directly against
  brute force in the tests and demo.
- **In `min_resources_required`'s sweep line, an end event is
  ordered before a start event at the exact same time.** An interval
  ending at time t has already freed its resource by the time
  another interval starting at t needs one - ordering them the other
  way would double-count two merely-touching intervals as
  concurrent, overcounting the true minimum.

## Usage

```python
from interval_scheduler import select_max_activities, min_resources_required

select_max_activities([(1, 4), (3, 5), (0, 6), (5, 7)])
# [(1, 4), (5, 7)]

min_resources_required([(9, 10), (9, 11), (10, 12)])
# 2
```

## Tests

`pytest` (14 tests) plus an end-to-end demo: scheduling conference
talks into a single room (cross-checked against the true brute-force
maximum), computing the minimum meeting rooms needed for a realistic
overlapping schedule, and confirming a perfectly back-to-back
schedule never over-reports the rooms needed.

- `test_result_matches_the_true_brute_force_maximum` and the demo's
  brute-force cross-check are the strongest available correctness
  check for the greedy algorithm's optimality claim.
- `test_touching_intervals_are_not_considered_overlapping` (on both
  functions) is the direct regression coverage for the half-open
  interval convention described above.

## Known limitations

- `select_max_activities` maximizes the *count* of selected
  activities, with no support for weighted activities (where a
  smaller number of higher-value activities might be preferable) -
  that would need a different algorithm (weighted interval
  scheduling via dynamic programming), not a greedy one.
- Intervals with `start > end` are rejected, but a zero-length
  interval (`start == end`) is accepted and treated as instantaneous.
