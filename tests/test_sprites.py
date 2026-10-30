from murim.sprites import SpriteSet, load_background


def test_missing_sprites_fall_back(tmp_path):
    assert not SpriteSet(str(tmp_path)).ok


def test_missing_background_is_none(tmp_path):
    assert load_background(str(tmp_path / "nope.png")) is None