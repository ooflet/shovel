import gc

class RAMMonitor:
    def __init__(self):
        gc.collect()  # clean up before measuring

    def get_usage(self):
        gc.collect()
        free = gc.mem_free()
        allocated = gc.mem_alloc()
        total = free + allocated
        usage_percent = (allocated / total) * 100
        return {
            "total": total,
            "used": allocated,
            "free": free,
            "percent": usage_percent
        }

    def get_usage_string(self):
        usage = self.get_usage()
        return f"RAM Usage: {usage['used']} / {usage['total']} bytes ({usage['percent']:.1f}%) Free: {usage['free']} bytes"
