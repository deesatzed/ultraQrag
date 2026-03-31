"""
Shorthand Compression built from the 'Vault' principles.
"""
import re
import logging
from typing import Tuple

logger = logging.getLogger(__name__)

class ShorthandCompressor:
    def __init__(self, max_chunk_chars: int = 2000):
        self.max_chunk_chars = max_chunk_chars
        # Simulating domain specific EHR shorthand rules
        self.abbreviations = {
            r"\bpatient\b": "pt",
            r"\bhistory of\b": "h/o",
            r"\bsymptoms\b": "sx",
            r"\bdiagnosis\b": "dx",
            r"\btreatment\b": "tx",
            r"\bwithout\b": "w/o",
            r"\bwith\b": "w/",
            r"\bblood pressure\b": "BP",
        }
        
    def apply_abbreviations(self, text: str) -> str:
        for pattern, replacement in self.abbreviations.items():
            text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)
        return text
        
    def smart_truncate(self, text: str) -> Tuple[str, dict]:
        """Truncates long bodies of text and inserts Pointers."""
        if len(text) <= self.max_chunk_chars:
            return text, {}
            
        truncated_text = text[:self.max_chunk_chars] + "\n... [TRUNCATED. Full content in RefPtr#1]"
        pointers = {"RefPtr#1": text[self.max_chunk_chars:]}
        logger.info(f"Truncated text from {len(text)} to {len(truncated_text)} chars.")
        return truncated_text, pointers

    def compress(self, text: str) -> Tuple[str, dict]:
        """Applies EHR shorthand and smart truncation context proxying."""
        orig_len = len(text)
        text = self.apply_abbreviations(text)
        text, ptrs = self.smart_truncate(text)
        if len(text) < orig_len:
            logger.debug(f"Shorthand compression shrank context by {orig_len - len(text)} chars.")
        return text, ptrs
