from murim.sound import Sounds


def test_missing_sound_file_is_silent(tmp_path):
    s = Sounds(folder=str(tmp_path))
    s.play("does_not_exist")  # must not raise, with or without an audio device