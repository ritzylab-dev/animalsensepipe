# Copyright 2026 Ritesh Anand <dev@ritzylab.com>
# AnimalSensePipe — a Ritzy Lab open-source project
# SPDX-License-Identifier: Apache-2.0
"""Test that the package version is defined and parseable."""

import re

import animalsensepipe


def test_version_is_string() -> None:
    assert isinstance(animalsensepipe.__version__, str)
    assert len(animalsensepipe.__version__) > 0


def test_version_follows_semver_or_dev() -> None:
    pattern = r"^\d+\.\d+\.\d+(\.dev\d+|-rc\d+)?$"
    assert re.match(pattern, animalsensepipe.__version__) is not None


def test_author_and_license_set() -> None:
    assert animalsensepipe.__author__ == "Ritesh Anand <dev@ritzylab.com>"
    assert animalsensepipe.__license__ == "Apache-2.0"
