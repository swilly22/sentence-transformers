"""pytest plugin for test impact: run only the tests listed in a file.

    PYTHONPATH=.github/scripts pytest -p select_tests --tests-from tests.txt <the files of those tests>

The file holds pytest ids, one per line, without a parameter case (``tests/test_x.py::test_y``
selects every ``test_y[...]``). The files are collected as usual and the tests not listed are
deselected, so a module skipped at import (an optional dependency missing in this job) is reported
as skipped. Passing several of its ids on the command line instead stops pytest with "found no
collectors".
"""

from __future__ import annotations


def pytest_addoption(parser):
    parser.addoption("--tests-from", default=None, help="Run only the test ids listed in this file")


def pytest_collection_modifyitems(config, items):
    path = config.getoption("tests_from")
    if not path:
        return
    with open(path, encoding="utf-8") as f:
        wanted = {line.strip() for line in f if line.strip()}
    keep, drop = [], []
    for item in items:
        (keep if item.nodeid.split("[", 1)[0] in wanted else drop).append(item)
    if drop:
        config.hook.pytest_deselected(items=drop)
        items[:] = keep
