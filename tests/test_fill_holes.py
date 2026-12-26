"""Заделка дырок в маске: быстрый выход для чёрно-белой маски даёт тот же ответ, что полные 14 проходов."""
import sys
import types
from pathlib import Path

import numpy as np
import pytest
from scipy.ndimage import binary_closing, binary_fill_holes

torch = pytest.importorskip("torch")
comfy = types.ModuleType("comfy")
comfy.model_management = types.ModuleType("comfy.model_management")
comfy.utils = types.ModuleType("comfy.utils")
for name, mod in (("comfy", comfy), ("comfy.model_management", comfy.model_management), ("comfy.utils", comfy.utils), ("nodes", types.ModuleType("nodes"))):
    sys.modules.setdefault(name, mod)
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import inpaint_cropandstitch as ics  # noqa: E402

STEPS = [1, 0.99, 0.97, 0.95, 0.93, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.1]


def full(mask):
    """Прежний расчёт: все 14 проходов."""
    m = mask
    for t in STEPS:
        f = binary_fill_holes(binary_closing(m >= t, structure=np.ones((3, 3)), border_value=1))
        m = np.maximum(m, np.where(f != 0, t, 0))
    return m.astype(np.float32)


def masks():
    r = np.random.default_rng(5)
    a = np.zeros((90, 120), np.float32)
    a[20:70, 30:80] = 1
    a[35:50, 45:60] = 0                         # дырка внутри
    b = np.zeros_like(a)
    b[0:40, 0:25] = 1                           # у края кадра
    b[60:62, 100:120] = 1
    b[64:66, 100:120] = 1                       # щель
    yield "дырка", a
    yield "край и щель", b
    yield "пустая", np.zeros_like(a)
    yield "вся белая", np.ones_like(a)
    yield "шум", (r.random(a.shape) > 0.6).astype(np.float32)
    yield "серая", np.clip(a * 0.7 + b * 0.35, 0, 1).astype(np.float32)
    yield "серый шум", r.random(a.shape).astype(np.float32)
    yield "мягкий край", np.where(a > 0, 1, np.roll(a, 3, 1) * 0.5).astype(np.float32)


@pytest.mark.parametrize("cls", ["CPUProcessorLogic", "GPUProcessorLogic"])
@pytest.mark.parametrize("name,mask", list(masks()))
def test_same_answer(cls, name, mask):
    got = getattr(ics, cls)().fillholes_iterative_hipass_fill_m(torch.from_numpy(mask.copy())[None])[0].numpy()
    assert np.array_equal(got, full(mask)), name


@pytest.mark.parametrize("cls", ["CPUProcessorLogic", "GPUProcessorLogic"])
def test_black_and_white_mask_stops_early(cls, monkeypatch):
    calls = []
    real = ics.binary_fill_holes
    monkeypatch.setattr(ics, "binary_fill_holes", lambda m: calls.append(1) or real(m))
    getattr(ics, cls)().fillholes_iterative_hipass_fill_m(torch.from_numpy(next(masks())[1])[None])
    assert len(calls) <= 3
