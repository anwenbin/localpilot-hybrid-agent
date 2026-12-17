import subprocess
import psutil


def status():
    mem = psutil.virtual_memory()
    fields = "name,memory.used,memory.total,memory.free,utilization.gpu,temperature.gpu,power.draw"
    try:
        result = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=" + fields, "--format=csv,noheader,nounits"],
            timeout=3, text=True, stderr=subprocess.DEVNULL)
        gpu = [dict(zip(fields.split(","), row.split(", "))) for row in result.splitlines()]
    except (OSError, subprocess.SubprocessError):
        gpu = None
    return dict(cpu_percent=psutil.cpu_percent(interval=0.1), ram_total=mem.total,
                ram_available=mem.available, gpu=gpu)
