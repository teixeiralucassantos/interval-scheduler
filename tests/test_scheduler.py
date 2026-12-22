import itertools

import pytest

from interval_scheduler import min_resources_required, select_max_activities


def _is_compatible(subset) -> bool:
    s = sorted(subset)
    return all(s[i][1] <= s[i + 1][0] for i in range(len(s) - 1))


def _brute_force_max_count(intervals) -> int:
    for r in range(len(intervals), 0, -1):
        for combo in itertools.combinations(intervals, r):
            if _is_compatible(combo):
                return r
    return 0


class TestSelectMaxActivities:
    def test_empty_input_returns_empty_output(self):
        assert select_max_activities([]) == []

    def test_a_single_interval_is_always_selected(self):
        assert select_max_activities([(1, 5)]) == [(1, 5)]

    def test_non_overlapping_intervals_are_all_selected(self):
        intervals = [(0, 1), (2, 3), (4, 5)]
        assert len(select_max_activities(intervals)) == 3

    def test_touching_intervals_are_not_considered_overlapping(self):
        """Half-open [start, end) convention: an interval ending at
        t and another starting at t do NOT conflict - this is what
        allows back-to-back scheduling with zero gap."""
        intervals = [(0, 1), (1, 2), (2, 3)]
        assert select_max_activities(intervals) == intervals

    def test_selected_activities_are_always_mutually_compatible(self):
        intervals = [(1, 4), (3, 5), (0, 6), (5, 7), (3, 9), (5, 9), (6, 10), (8, 11), (8, 12), (2, 14), (12, 16)]
        selected = select_max_activities(intervals)
        assert _is_compatible(selected)

    def test_result_matches_the_true_brute_force_maximum(self):
        """The strongest available correctness check for the greedy
        algorithm: on an instance small enough to brute-force
        exhaustively, the greedy result's COUNT must equal the true
        maximum, confirming the end-time-first greedy choice really
        is optimal here, not just plausible."""
        intervals = [(1, 4), (3, 5), (0, 6), (5, 7), (3, 9), (5, 9), (6, 10), (8, 11), (8, 12), (2, 14), (12, 16)]
        assert len(select_max_activities(intervals)) == _brute_force_max_count(intervals)

    def test_invalid_interval_with_start_after_end_raises(self):
        with pytest.raises(ValueError):
            select_max_activities([(5, 2)])


class TestMinResourcesRequired:
    def test_empty_input_needs_zero_resources(self):
        assert min_resources_required([]) == 0

    def test_non_overlapping_intervals_need_only_one_resource(self):
        assert min_resources_required([(1, 5), (6, 10), (11, 15)]) == 1

    def test_touching_intervals_need_only_one_resource(self):
        """The same half-open convention applies here: an interval
        ending exactly when another starts should NOT require a
        second concurrent resource."""
        assert min_resources_required([(1, 5), (5, 10)]) == 1

    def test_a_classic_overlapping_meeting_example(self):
        meetings = [(0, 30), (5, 10), (15, 20)]
        assert min_resources_required(meetings) == 2

    def test_two_identical_overlapping_intervals_need_two_resources(self):
        assert min_resources_required([(1, 5), (1, 5)]) == 2

    def test_three_mutually_overlapping_intervals_need_three_resources(self):
        assert min_resources_required([(0, 10), (2, 8), (4, 6)]) == 3

    def test_invalid_interval_with_start_after_end_raises(self):
        with pytest.raises(ValueError):
            min_resources_required([(10, 1)])
