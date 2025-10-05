import ctypes
import time
import datetime
import threading
import os
import pyautogui
import sys

TARGET_HOUR = 18
TARGET_MINUTE = 10
TARGET_SECOND = 0
TARGET_MILLISECOND = 0
TARGET_MICROSECOND = 0

CLICK_COUNT = 1
CLICK_INTERVAL_MS = 100
SUCCESS_THRESHOLD_MICROSECONDS = 1000

THREAD_PRIORITY = 15
PROCESS_PRIORITY_CLASS = 0x100

def set_realtime_priority():
    if sys.platform != "win32":
        return
    try:
        pid = os.getpid()
        handle = ctypes.windll.kernel32.OpenProcess(0x1F0FFF, False, pid)
        if not handle:
            return
        if not ctypes.windll.kernel32.SetPriorityClass(handle, PROCESS_PRIORITY_CLASS):
            pass
        thread_id = threading.current_thread().native_id
        thread_handle = ctypes.windll.kernel32.OpenThread(0x1F03FF, False, thread_id)
        if not thread_handle:
            ctypes.windll.kernel32.CloseHandle(handle)
            return
        ctypes.windll.kernel32.SetThreadPriority(thread_handle, THREAD_PRIORITY)
        ctypes.windll.kernel32.SetThreadPriorityBoost(thread_handle, True)
        ctypes.windll.kernel32.CloseHandle(handle)
        ctypes.windll.kernel32.CloseHandle(thread_handle)
    except:
        if 'handle' in locals() and handle:
            ctypes.windll.kernel32.CloseHandle(handle)
        if 'thread_handle' in locals() and thread_handle:
            ctypes.windll.kernel32.CloseHandle(thread_handle)

def calibrate_timing():
    measurements = []
    for _ in range(5000):
        start = time.perf_counter()
        end = time.perf_counter()
        measurements.append(end - start)
    avg_latency = sum(measurements) / len(measurements)
    std_dev = (sum((x - avg_latency)**2 for x in measurements) / len(measurements))**0.5
    return avg_latency, std_dev

def high_precision_sleep(target_perf_counter_timestamp, avg_latency):
    while True:
        current_perf_counter = time.perf_counter()
        remaining_time = (target_perf_counter_timestamp - current_perf_counter) - avg_latency
        if remaining_time <= 0:
            break
        if remaining_time > 0.002:
            time.sleep(max(remaining_time * 0.8, 0.0005))
        else:
            pass

def perform_clicks(click_count, interval_ms, avg_latency):
    if click_count == 0:
        return []
    click_times = []
    for i in range(click_count):
        pyautogui.click()
        click_time = time.perf_counter()
        click_times.append(click_time)
        if i < click_count - 1:
            next_click_time = click_time + (interval_ms / 1000.0)
            high_precision_sleep(next_click_time, avg_latency)
    return click_times

def calculate_target_time():
    now = datetime.datetime.now()
    total_microseconds = (TARGET_MILLISECOND * 1000) + TARGET_MICROSECOND
    target_dt = now.replace(
        hour=TARGET_HOUR,
        minute=TARGET_MINUTE,
        second=TARGET_SECOND,
        microsecond=total_microseconds
    )
    if target_dt <= now:
        target_dt += datetime.timedelta(days=1)
    return target_dt

def main():
    if sys.platform != "win32":
        sys.exit(1)
    set_realtime_priority()
    avg_latency, std_dev = calibrate_timing()
    target_time_dt = calculate_target_time()
    current_real_time = datetime.datetime.now()
    time_to_wait_seconds = (target_time_dt - current_real_time).total_seconds()
    target_perf_counter_timestamp = time.perf_counter() + time_to_wait_seconds
    high_precision_sleep(target_perf_counter_timestamp, avg_latency)
    actual_click_start_perf = time.perf_counter()
    actual_click_start_dt = datetime.datetime.now()
    click_times_perf = perform_clicks(CLICK_COUNT, CLICK_INTERVAL_MS, avg_latency)
    if click_times_perf:
        first_click_perf_timestamp = click_times_perf[0]
        offset = datetime.datetime.now().timestamp() - time.perf_counter()
        actual_first_click_dt = datetime.datetime.fromtimestamp(first_click_perf_timestamp + offset)
        time_diff_microseconds = abs((target_time_dt - actual_first_click_dt).total_seconds() * 1e6)
        if time_diff_microseconds <= SUCCESS_THRESHOLD_MICROSECONDS:
            pass
        else:
            pass
    else:
        pass

if __name__ == "__main__":
    main()