import pytest

from app.tasks import TASKS


@pytest.mark.parametrize("task", TASKS.values(), ids=TASKS)
@pytest.mark.parametrize("size", [1, 4])
def test_number_of_lines_matches_the_estimate(task, size):
    assert len(list(task.run(size))) == task.steps(size)


@pytest.mark.parametrize("task", TASKS.values(), ids=TASKS)
def test_results_are_repeatable(task):
    assert list(task.run(2)) == list(task.run(2))


def last_line(name, size):
    return list(TASKS[name].run(size))[-1]


def test_known_answers():
    assert "2,262" in last_line("primes", 1)
    assert "3.14" in last_line("monte-carlo", 10)
    assert "y = 2.0" in last_line("regression", 10)
    assert "[300, 300, 300]" in last_line("kmeans", 10) or "29" in last_line("kmeans", 10)


def test_glider_moves_one_cell_every_four_generations():
    first, moved = (last_line("life", n).split("\n")[1:] for n in (4, 8))
    assert ["·" + row[:-1] for row in ["·" * 12] + first[:-1]] == moved
