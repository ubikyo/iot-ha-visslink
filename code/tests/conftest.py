from pathlib import Path

import pytest

# Racine du dépôt : les tests sont dans code/tests, les composants ESPHome
# restent à la racine (components/), comme l'attend github://ubikyo/visslink.
ROOT = Path(__file__).resolve().parent.parent.parent


@pytest.fixture
def repo_root() -> Path:
    return ROOT
