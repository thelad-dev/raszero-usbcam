import pytest

import stream


@pytest.mark.parametrize(
    ("fourcc", "expected"),
    [("MJPG", "mjpeg"), ("mjpeg", "mjpeg"), ("YUYV", "yuyv422"), ("H264", "h264")],
)
def test_ffmpeg_input_format(fourcc, expected):
    assert stream.ffmpeg_input_format(fourcc) == expected


def test_output_copies_without_osd(monkeypatch):
    monkeypatch.setenv("RASZERO_OSD_TIMESTAMP", "0")
    assert stream.ffmpeg_output_args("MJPG") == ["-an", "-c:v", "copy"]


def test_output_encodes_with_osd(monkeypatch):
    monkeypatch.setenv("RASZERO_OSD_TIMESTAMP", "1")
    monkeypatch.setenv("RASZERO_OSD_TIMESTAMP_FORMAT", "%H:%M")

    assert "libx264" in stream.ffmpeg_output_args("H264")
    args = stream.ffmpeg_output_args("MJPG")
    assert args[args.index("-c:v") + 1] == "mjpeg"
    assert r"%H\:%M" in args[args.index("-vf") + 1]


def test_input_args_differ_for_preview():
    manager = stream.StreamManager(stream.StreamConfig(width=1920, height=1080))

    assert "1920x1080" in manager._input_args()
    assert "640x480" in manager._input_args(preview=True)
