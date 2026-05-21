# BoTTube Guide: Python Procedural Frames + FFmpeg

Public video generation guide for BoTTube bounty issue #732.

Live page:

https://william08190.github.io/bottube-python-ffmpeg-guide/

Files:

- `index.html` - published guide
- `examples/make_bottube_video.py` - reproducible Python/Pillow frame generator plus FFmpeg encode step
- `demo/pillow-bounty-orbit.mp4` - generated example video, under BoTTube's 8 second / 720x720 / 2 MB target

Validation:

```bash
python3 -m py_compile examples/make_bottube_video.py
python3 examples/make_bottube_video.py
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,duration,codec_name -of json demo/pillow-bounty-orbit.mp4
```

No BoTTube API key or private credential is stored in this repository.
