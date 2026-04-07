from pygame import mixer
from mutagen import File as MutagenFile

class WaveAudio:
    def __init__(self, paths : list):
        self.mix = mixer
        self.paths = paths
        self.current_length = 0

        self.mix.init()

    def load(self, idx : int):
        self.mix.music.load(self.paths[idx])

        try:
            audio = MutagenFile(self.paths[idx])
            if audio and hasattr(audio.info, 'length'):
                self.current_length = int(audio.info.length * 1000)
            else:
                self.current_length = 0
        except:
            self.current_length = 0
            print(f"Could not load music file: {self.paths[idx]}")

    def play(self):
        self.mix.music.play()

    def pause(self):
        self.mix.music.pause()

    def unpause(self):
        self.mix.music.unpause()

    def set_volume(self, volume : float):
        self.mix.music.set_volume(volume)

    def get_volume(self) -> float:
        return self.mix.music.get_volume()

    def get_position(self) -> int:
        return self.mix.music.get_pos()

    def set_position(self, position_ms: int):
        self.mix.music.set_pos(position_ms / 1000.0)

    def get_length(self) -> int:
        return self.current_length

    def stop(self):
        self.mix.music.stop()

    def close(self):
        self.mix.music.stop()
        self.mix.quit()