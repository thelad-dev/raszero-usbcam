import pytest

import v4l2

CTRLS = """
User Controls

                     brightness 0x00980900 (int)    : min=-64 max=64 step=1 default=0 value=12
        white_balance_automatic 0x0098090c (bool)   : default=1 value=1
      white_balance_temperature 0x0098091a (int)    : min=2800 max=6500 step=1 default=4600 value=4600 flags=inactive
"""

MENU = """
           power_line_frequency 0x00980918 (menu)   : min=0 max=2 default=1 value=1 (50 Hz)
                                0: Disabled
                                1: 50 Hz
                                2: 60 Hz
"""

FORMATS = """ioctl: VIDIOC_ENUM_FMT
\tType: Video Capture

\t[0]: 'MJPG' (Motion-JPEG, compressed)
\t\tSize: Discrete 1920x1080
\t\t\tInterval: Discrete 0.033s (30.000 fps)
\t\tSize: Discrete 640x480
\t\t\tInterval: Discrete 0.033s (30.000 fps)
\t\t\tInterval: Discrete 0.067s (15.000 fps)
\t[1]: 'YUYV' (YUYV 4:2:2)
\t\tSize: Discrete 640x480
\t\t\tInterval: Discrete 0.033s (30.000 fps)
"""


def fake_output(monkeypatch, text):
    monkeypatch.setattr(v4l2, "run_v4l2", lambda device, *args: text)


def test_list_controls(monkeypatch):
    fake_output(monkeypatch, CTRLS)
    controls = {c.name: c.to_dict() for c in v4l2.list_controls("/dev/video0")}

    assert list(controls) == [
        "brightness",
        "white_balance_automatic",
        "white_balance_temperature",
    ]
    assert controls["brightness"]["value"] == 12
    assert controls["brightness"]["min"] == -64
    assert controls["white_balance_automatic"]["value"] is True
    assert controls["white_balance_temperature"]["inactive"] is True


@pytest.mark.xfail(strict=True, reason="CTRL_LINE verlangt step=, das v4l2-ctl bei Menüs nicht ausgibt")
def test_list_menu_control(monkeypatch):
    fake_output(monkeypatch, MENU)
    controls = v4l2.list_controls("/dev/video0")

    assert [c.name for c in controls] == ["power_line_frequency"]
    assert [o.label for o in controls[0].menu_options] == ["Disabled", "50 Hz", "60 Hz"]


def test_list_formats(monkeypatch):
    fake_output(monkeypatch, FORMATS)
    formats = [f.to_dict() for f in v4l2.list_formats("/dev/video0")]

    assert [f["label"] for f in formats] == [
        "1920x1080 MJPG @ 30fps",
        "640x480 MJPG @ 30fps",
        "640x480 MJPG @ 15fps",
        "640x480 YUYV @ 30fps",
    ]


def test_pick_capture_device(monkeypatch):
    cameras = [{"device": "/dev/video0"}, {"device": "/dev/video2"}]
    monkeypatch.setattr(v4l2, "list_capture_devices", lambda: cameras)

    assert v4l2.pick_capture_device() == "/dev/video0"
    assert v4l2.pick_capture_device("/dev/video2") == "/dev/video2"
    with pytest.raises(RuntimeError):
        v4l2.pick_capture_device("/dev/video9")
