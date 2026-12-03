"""Board-specific warning policy; no network commands or devices are used."""
import importlib.util
from pathlib import Path

import pytest


@pytest.mark.parametrize('model,warns', [
    ('Raspberry Pi 3 Model B Rev 1.2\x00', True),
    ('Raspberry Pi 3 Model B Plus Rev 1.3\x00', True),
    ('Raspberry Pi 3 Model B+ Rev 1.3\x00', True),
    ('Raspberry Pi 4 Model B Rev 1.1\x00', False),
    ('Raspberry Pi 5 Model B Rev 1.0\x00', False),
    (None, False),
])
def test_board_warning(tmp_path, monkeypatch, model, warns):
    path = Path(__file__).resolve().parents[1] / 'src/skelly_ai/onboarding.py'
    spec = importlib.util.spec_from_file_location('rescan_onboarding', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    board = tmp_path / 'model'
    if model is not None:
        board.write_text(model)
    monkeypatch.setattr(module, 'Path', lambda _: board)
    warning = module.OnboardingStore.wifi_rescan_warning()
    assert bool(warning) == warns
    if warns:
        assert 'reconnect to UltraSkellyAdvanced-Setup' in warning
        assert 'manually' in warning
