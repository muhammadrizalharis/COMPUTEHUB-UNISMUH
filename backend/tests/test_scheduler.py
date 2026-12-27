from app.services.scheduler import Request, Running, estimate_starts, place


def job(job_id, memory_mb=1000, owner=None, seconds=10):
    return Request(job_id, owner or job_id, memory_mb, seconds)


def put(queue, free, running=None, max_running=5, slots=32):
    return place(queue, free, running or {}, max_running, slots)


def test_spreads_jobs_over_the_emptiest_gpu():
    assert put([job(1, 4000), job(2, 4000)], {0: 8000, 1: 8000}) == [(1, 0), (2, 1)]


def test_two_small_jobs_share_one_gpu():
    assert put([job(1, 3000), job(2, 3000)], {0: 8000}) == [(1, 0), (2, 0)]


def test_small_job_does_not_overtake_a_waiting_big_job():
    assert put([job(1, 6000), job(2, 1000)], {0: 4000, 1: 5000}) == []


def test_owner_at_the_limit_is_skipped_without_blocking_others():
    assert put([job(1, owner=7), job(2, owner=8)], {0: 8000}, running={7: 2}, max_running=2) == [(2, 0)]


def test_limit_counts_jobs_placed_in_the_same_round():
    queue = [job(1, owner=7), job(2, owner=7), job(3, owner=8)]
    assert put(queue, {0: 8000}, max_running=1) == [(1, 0), (3, 0)]


def test_slots_cap_the_number_of_parallel_jobs():
    assert put([job(1), job(2), job(3)], {0: 8000}, slots=2) == [(1, 0), (2, 0)]
    assert put([job(1)], {0: 8000}, slots=0) == []


def test_empty_queue():
    assert put([], {0: 8000}) == []


def test_estimate_follows_the_queue():
    running = [Running(owner_id=9, gpu=0, memory_mb=8000, seconds_left=30)]
    queue = [job(1, 8000, seconds=20), job(2, 8000, seconds=5), job(3, 8000)]
    assert estimate_starts(queue, running, {0: 0}, 5, 32) == {1: 30, 2: 50, 3: 55}


def test_estimate_starts_now_when_there_is_room():
    assert estimate_starts([job(1)], [], {0: 8000}, 5, 32) == {1: 0}


def test_estimate_respects_the_owner_limit():
    queue = [job(1, owner=7, seconds=10), job(2, owner=7, seconds=10)]
    assert estimate_starts(queue, [], {0: 8000}, 1, 32) == {1: 0, 2: 10}


def test_estimate_skips_a_job_that_never_fits():
    assert estimate_starts([job(1, 9000)], [], {0: 8000}, 5, 32) == {}
