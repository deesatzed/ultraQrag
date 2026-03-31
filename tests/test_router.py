import logging
from ultraq.router import UltraQRouter

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_routing():
    router = UltraQRouter()
    
    # 1. Short Compressible Prompt (Should route to MFRS / Flash-MoE)
    short_prompt = "Patient has a history of hypertension. Explain the treatment step by step."
    logger.info("--- Testing Short Prompt (Reasoning MFRS path) ---")
    modelfile_params = {
        "use_shorthand": True,
        "rot_compression": "auto",
        "backend": "auto",
        "slot_bank": 64
    }
    res1 = router.route_request(short_prompt, modelfile_params)
    print(res1)
    
    # 2. Massive Uncompressible Prompt (Should route to TurboQuant dense fallback)
    # Give it > 8k tokens length
    massive_prompt = "Explain this core dump system log: " + ("0A 1B 2C " * 4000)
    logger.info("\n--- Testing Massive Context Prompt (TurboQuant dense path) ---")
    modelfile_params2 = {
        "use_shorthand": False, # no truncation for logs
        "rot_compression": False,
        "backend": "auto"
    }
    res2 = router.route_request(massive_prompt, modelfile_params2)
    print(res2)

if __name__ == "__main__":
    test_routing()
