"""
Hardware-Aware Intelligent Router
"""
import logging
from typing import Dict, Any, Optional
from .hardware_profiler import HardwareProfiler
from .compression.shorthand import ShorthandCompressor
from .compression.rot_proxy import RoTCompressor
from .backends.mlx_manager import MlxManager
from .backends.turboquant_manager import TurboquantManager

logger = logging.getLogger(__name__)

class UltraQRouter:
    def __init__(self):
        self.profiler = HardwareProfiler()
        logger.info(f"Initialized on {self.profiler.mem_gb:.1f}GB RAM.")
        
        self.shorthand = ShorthandCompressor()
        self.rot = RoTCompressor()
        
        # Lazy load managers
        self.mlx_manager = None
        self.tq_manager = None

    def _estimate_tokens(self, text: str) -> int:
        return len(text) // 4

    def route_request(self, prompt: str, modelfile_params: Dict[str, Any]) -> str:
        """Routes a prompt to the optimal backend based on prompt complexity and context."""
        
        # 1. Hardware capability bounds
        safest_dense_ctx = self.profiler.max_dense_context()
        optimal_flash_moe_slots = self.profiler.autotune_flash_moe_slots()
        
        # 2. Shorthand Compression
        if modelfile_params.get("use_shorthand", True):
            prompt, _ = self.shorthand.compress(prompt)
            
        # 3. RoT Visual Compression
        if modelfile_params.get("rot_compression", "auto") in ["auto", "true"]:
            if self.rot.needs_reasoning(prompt):
                prompt = self.rot.compress_reasoning(prompt)

        tokens = self._estimate_tokens(prompt)
        backend = modelfile_params.get("backend", "auto")

        # 4. Routing Decision
        if backend == "auto":
            if tokens < 8000:
                logger.info(f"Routing to Flash-MoE (MFRS) path. (Tokens: {tokens})")
                return self._invoke_mlx_flash_moe(prompt, modelfile_params, optimal_flash_moe_slots)
            else:
                logger.info(f"Routing to TurboQuant (Dense) path due to massive context. (Tokens: {tokens})")
                return self._invoke_turboquant(prompt, modelfile_params)
        elif backend in ["mlx", "flash-moe"]:
            return self._invoke_mlx_flash_moe(prompt, modelfile_params, optimal_flash_moe_slots)
        elif backend == "turboquant":
            return self._invoke_turboquant(prompt, modelfile_params)
            
        raise ValueError(f"Unknown backend requested: {backend}")

    def _invoke_mlx_flash_moe(self, prompt: str, params: Dict[str, Any], slots: int) -> str:
        if not self.mlx_manager:
            self.mlx_manager = MlxManager()
        return self.mlx_manager.generate(prompt, params, slots)
        
    def _invoke_turboquant(self, prompt: str, params: Dict[str, Any]) -> str:
        if not self.tq_manager:
            self.tq_manager = TurboquantManager()
        return self.tq_manager.generate(prompt, params)
