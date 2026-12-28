# This script was written by Claude Opus 5.6.
# AI disclaimer: this file was written by an AI model (Claude Opus 5.6 by Anthropic) under the direction of a person. It can contain mistakes and comes without warranty.
"""The real screen and the real mouse on Windows, with nothing but standard Windows functions and the mss package.
Works with several monitors, any resolution and any display scaling: everything here is in real pixels."""
import ctypes, os, time
from ctypes import wintypes as w
import numpy as np

GAMES = ("robloxplayerbeta.exe", "windows10universal.exe")   # Roblox from the website, Roblox from the Microsoft Store
PRACTICE = "Isle Hack Lab"                   # title of the practice page: the solver may also play there
KEYS = {**{f"F{i}": 0x6F + i for i in range(1, 13)}, "T": 0x54}
STOP_KEYS = ("T", "F6")

u32, k32 = ctypes.WinDLL("user32", use_last_error=True), ctypes.WinDLL("kernel32", use_last_error=True)


class _Mouse(ctypes.Structure):
    _fields_ = [("dx", w.LONG), ("dy", w.LONG), ("data", w.DWORD), ("flags", w.DWORD), ("time", w.DWORD), ("extra", ctypes.c_size_t)]


class _Input(ctypes.Structure):
    _fields_ = [("type", w.DWORD), ("mi", _Mouse)]


u32.SendInput.argtypes = (w.UINT, ctypes.POINTER(_Input), ctypes.c_int)
u32.GetForegroundWindow.restype = w.HWND
u32.GetWindowThreadProcessId.argtypes = (w.HWND, ctypes.POINTER(w.DWORD))
u32.GetWindowTextW.argtypes = (w.HWND, w.LPWSTR, ctypes.c_int)
u32.GetClientRect.argtypes = (w.HWND, ctypes.POINTER(w.RECT))
u32.ClientToScreen.argtypes = (w.HWND, ctypes.POINTER(w.POINT))
u32.GetAsyncKeyState.argtypes, u32.GetAsyncKeyState.restype = (ctypes.c_int,), ctypes.c_short
k32.OpenProcess.argtypes, k32.OpenProcess.restype = (w.DWORD, w.BOOL, w.DWORD), w.HANDLE
k32.QueryFullProcessImageNameW.argtypes = (w.HANDLE, w.DWORD, w.LPWSTR, ctypes.POINTER(w.DWORD))
k32.CloseHandle.argtypes = (w.HANDLE,)


def real_pixels():
    """without this Windows reports scaled coordinates on a display with 125 or 150 percent"""
    try:
        u32.SetProcessDpiAwarenessContext.argtypes = (ctypes.c_void_p,)
        if u32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4)):
            return
    except AttributeError:
        pass
    try:
        ctypes.WinDLL("shcore").SetProcessDpiAwareness(2)
    except (AttributeError, OSError):
        u32.SetProcessDPIAware()


def program(hwnd):
    """file name of the program a window belongs to, in small letters"""
    pid = w.DWORD()
    u32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    h = k32.OpenProcess(0x1000, False, pid.value)
    if not h:
        return ""
    try:
        buf, n = ctypes.create_unicode_buffer(1024), w.DWORD(1024)
        return os.path.basename(buf.value).lower() if k32.QueryFullProcessImageNameW(h, 0, buf, ctypes.byref(n)) else ""
    finally:
        k32.CloseHandle(h)


def title(hwnd):
    buf = ctypes.create_unicode_buffer(256)
    u32.GetWindowTextW(hwnd, buf, 256)
    return buf.value


def absolute(x, y, area):
    """screen pixels -> the 0 to 65535 of SendInput over all monitors; area: left, top, width, height of all of them"""
    return tuple(int(((v - a) * 65536 + 32768) // max(1, n)) for v, a, n in ((x, area[0], area[2]), (y, area[1], area[3])))


class Screen:
    HOLD = 0.045                             # seconds a button is down

    def __init__(self):
        real_pixels()
        import mss
        self.cam, self.hwnd = getattr(mss, "MSS", mss.mss)(), None

    # ---- looking
    def in_front(self):
        """is the game (or the practice page) the active window? Remembers which window that is"""
        h = u32.GetForegroundWindow()
        ok = bool(h) and (program(h) in GAMES or PRACTICE in title(h))
        if ok:
            self.hwnd = h
        return ok

    def window(self):
        """left, top, right, bottom of the inside of the game window"""
        r, p = w.RECT(), w.POINT(0, 0)
        if not self.hwnd or not u32.GetClientRect(self.hwnd, ctypes.byref(r)) or not u32.ClientToScreen(self.hwnd, ctypes.byref(p)):
            return None
        return (p.x, p.y, p.x + r.right, p.y + r.bottom) if r.right > 0 and r.bottom > 0 else None

    def grab(self, rect):
        """picture (BGR) of a part of the screen, None when it cannot be taken"""
        x0, y0, x1, y1 = rect
        try:
            s = self.cam.grab({"left": x0, "top": y0, "width": x1 - x0, "height": y1 - y0})
        except Exception:
            return None
        return np.ascontiguousarray(np.frombuffer(s.raw, np.uint8).reshape(s.height, s.width, 4)[:, :, :3])

    # ---- mouse and keys
    def _send(self, dx, dy, flags):
        i = _Input(0, _Mouse(dx, dy, 0, flags, 0, 0))
        if u32.SendInput(1, ctypes.byref(i), ctypes.sizeof(_Input)) != 1:
            raise OSError("Windows refused the mouse input. If Roblox runs as administrator, start this program the same way")

    def cursor(self):
        p = w.POINT()
        u32.GetCursorPos(ctypes.byref(p))
        return p.x, p.y

    def move(self, x, y):
        area = tuple(u32.GetSystemMetrics(i) for i in (76, 77, 78, 79))
        self._send(*absolute(x, y, area), 0x8000 | 0x4000 | 0x0001)
        for dx in (1, -1):                   # Roblox notices a jump of the mouse only with the next small movement
            time.sleep(0.012)
            self._send(dx, 0, 0x0001)
        time.sleep(0.02)

    def press(self, left):
        down, up = (0x0002, 0x0004) if left else (0x0008, 0x0010)
        if u32.GetSystemMetrics(23):         # buttons swapped in the Windows settings (left-handed)
            down, up = (0x0008, 0x0010) if left else (0x0002, 0x0004)
        self._send(0, 0, down)
        try:
            time.sleep(self.HOLD)
        finally:
            self._send(0, 0, up)

    def key(self, name):
        return bool(u32.GetAsyncKeyState(KEYS[name]) & 0x8000)

    def panic(self):
        return any(self.key(k) for k in STOP_KEYS)

    sleep = staticmethod(time.sleep)
    clock = staticmethod(time.perf_counter)
