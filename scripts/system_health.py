import ctypes
import shutil
import subprocess
import time

try:
    import psutil
except ModuleNotFoundError:
    psutil = None


class _FILETIME(ctypes.Structure):
    _fields_ = [("dwLowDateTime", ctypes.c_uint32), ("dwHighDateTime", ctypes.c_uint32)]


class _MEMORYSTATUSEX(ctypes.Structure):
    _fields_ = [
        ("dwLength", ctypes.c_uint32),
        ("dwMemoryLoad", ctypes.c_uint32),
        ("ullTotalPhys", ctypes.c_uint64),
        ("ullAvailPhys", ctypes.c_uint64),
        ("ullTotalPageFile", ctypes.c_uint64),
        ("ullAvailPageFile", ctypes.c_uint64),
        ("ullTotalVirtual", ctypes.c_uint64),
        ("ullAvailVirtual", ctypes.c_uint64),
        ("ullAvailExtendedVirtual", ctypes.c_uint64),
    ]


def _filetime_to_int(ft: _FILETIME) -> int:
    return (ft.dwHighDateTime << 32) | ft.dwLowDateTime


def _windows_cpu_percent() -> float:
    kernel32 = ctypes.windll.kernel32
    idle1, kernel1, user1 = _FILETIME(), _FILETIME(), _FILETIME()
    idle2, kernel2, user2 = _FILETIME(), _FILETIME(), _FILETIME()
    kernel32.GetSystemTimes(ctypes.byref(idle1), ctypes.byref(kernel1), ctypes.byref(user1))
    time.sleep(1)
    kernel32.GetSystemTimes(ctypes.byref(idle2), ctypes.byref(kernel2), ctypes.byref(user2))

    idle_delta = _filetime_to_int(idle2) - _filetime_to_int(idle1)
    total_delta = (
        (_filetime_to_int(kernel2) - _filetime_to_int(kernel1))
        + (_filetime_to_int(user2) - _filetime_to_int(user1))
    )
    if total_delta <= 0:
        return 0.0
    return max(0.0, min(100.0, ((total_delta - idle_delta) / total_delta) * 100.0))


def _windows_ram_percent() -> float:
    mem = _MEMORYSTATUSEX()
    mem.dwLength = ctypes.sizeof(_MEMORYSTATUSEX)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem))
    return float(mem.dwMemoryLoad)


def _windows_network_mb() -> tuple[float, float] | None:
    try:
        result = subprocess.run(
            ["netstat", "-e"],
            capture_output=True,
            text=True,
            timeout=5,
            check=True,
        )
        for line in result.stdout.splitlines():
            nums = [int(tok) for tok in line.split() if tok.isdigit()]
            if len(nums) >= 2:
                recv_bytes, sent_bytes = nums[0], nums[1]
                return sent_bytes / (1024 ** 2), recv_bytes / (1024 ** 2)
    except Exception:
        pass
    return None


def report() -> None:
    if psutil is not None:
        cpu = psutil.cpu_percent(interval=1)
        ram = psutil.virtual_memory().percent
        disk = psutil.disk_usage("C:\\").percent
        net_io = psutil.net_io_counters()
        sent_mb = net_io.bytes_sent / (1024 ** 2)
        recv_mb = net_io.bytes_recv / (1024 ** 2)
        net_text = f"Network Sent: {sent_mb:.1f} MB, Recv: {recv_mb:.1f} MB"
    else:
        cpu = _windows_cpu_percent()
        ram = _windows_ram_percent()
        usage = shutil.disk_usage("C:\\")
        disk = (usage.used / usage.total) * 100.0
        net = _windows_network_mb()
        net_text = (
            f"Network Sent: {net[0]:.1f} MB, Recv: {net[1]:.1f} MB"
            if net is not None
            else "Network: N/A"
        )

    print(f"CPU: {cpu:.1f}% | RAM: {ram:.1f}% | Disk (C:): {disk:.1f}% | {net_text}")


if __name__ == "__main__":
    report()
