from murim.actions import Action
from murim.camera import LatestActions


class FakeClock:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t


def test_empty_before_first_update():
    assert LatestActions().get() == set()


def test_returns_fresh_actions():
    clock = FakeClock()
    box = LatestActions(stale_after=0.5, clock=clock)
    box.set({Action.ATTACK})
    clock.t = 0.3
    assert box.get() == {Action.ATTACK}


def test_stale_actions_are_dropped():
    clock = FakeClock()
    box = LatestActions(stale_after=0.5, clock=clock)
    box.set({Action.ATTACK})
    clock.t = 0.6
    assert box.get() == set()