import pytest

from fixtures.browser import set_up_browser  # noqa: F401


pytest_plugins = ["fixtures.browser"]