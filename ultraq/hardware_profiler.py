"""
Hardware Discover and Autotuning Engine.
"""
import subprocess
import platform
import logging

logger = logging.getLogger(__name__)

class HardwareProfiler:
    def __init__(self):
        self._mem_bytes = self._get_sys_mem()
        self.mem_gb = self._mem_bytes / (1024 ** 3)
        self.arch = platform.machine()
        
    def _get_sys_mem(self) -> int:
        if platform.system() == "Darwin":
            try:
                res = subprocess.run(["sysctl", "-n", "hw.memsize"], capture_output=True, text=True, check=True)
                return int(res.stdout.strip())
            except Exception as e:
                logger.warning(f"Could not read macOS memory: {e}")
        return 16 * (1024 ** 3)  # default 16GB fallback
        
    def autotune_flash_moe_slots(self) -> int:
        """Determines optimal slot-bank size for anemll-flash-mlx."""
        if self.mem_gb >= 64:
            return 256
        if self.mem_gb >= 32:
            return 128
        return 64
        
    def max_dense_context(self) -> int:
        """Estimates safe TurboQuant dense context limit based on RAM."""
        if self.mem_gb >= 64:
            return 128000
        if self.mem_gb >= 32:
            return 65536
        return 32768
