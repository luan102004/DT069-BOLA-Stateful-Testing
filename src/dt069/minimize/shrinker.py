"""
DT069 — Sequence Shrinker (alternative minimizer)
Hỗ trợ delta_debugger.py với chiến lược rút gọn bổ sung.

Chiến lược: One-by-one elimination
- Thử bỏ từng step một (trừ setup steps)
- Nếu bỏ step mà sequence vẫn reproduce → giữ kết quả rút gọn
- Lặp cho đến khi không thể bỏ thêm step nào
"""

from __future__ import annotations

import logging
from typing import List, Optional

from dt069.generation.sequence_generator import RequestStep
from dt069.minimize.delta_debugger import DeltaDebugger, MinimizationResult

logger = logging.getLogger(__name__)


class SequenceShrinker:
    """
    One-by-one elimination shrinker.
    Bổ sung cho DeltaDebugger (binary split).
    """

    def __init__(self, debugger: DeltaDebugger) -> None:
        self.debugger = debugger

    def shrink(
        self,
        steps: List[RequestStep],
        max_iterations: int = 50,
    ) -> MinimizationResult:
        """
        Rút gọn sequence bằng one-by-one elimination.
        
        Returns:
            MinimizationResult
        """
        original_length = len(steps)
        setup_steps = [s for s in steps if s.is_setup_step]
        attack_steps = [s for s in steps if not s.is_setup_step]

        if not self.debugger._reproduces_bola(steps):
            return MinimizationResult(
                original_length=original_length,
                minimized_length=original_length,
                minimized_steps=steps,
                reduction_ratio=0.0,
                iterations_used=0,
                reproduced_bola=False,
                notes="Original does not reproduce BOLA",
            )

        current = list(attack_steps)
        iterations = 0

        while iterations < max_iterations:
            improved = False
            for i in range(len(current)):
                candidate = current[:i] + current[i+1:]
                test_steps = setup_steps + candidate
                if self.debugger._reproduces_bola(test_steps):
                    current = candidate
                    improved = True
                    iterations += 1
                    logger.debug(
                        "Shrink iter %d: removed step %d → %d steps",
                        iterations, i, len(current),
                    )
                    break  # Restart scan
            if not improved:
                break

        minimized = setup_steps + current
        return MinimizationResult(
            original_length=original_length,
            minimized_length=len(minimized),
            minimized_steps=minimized,
            reduction_ratio=1 - len(minimized) / max(original_length, 1),
            iterations_used=iterations,
            reproduced_bola=self.debugger._reproduces_bola(minimized),
            notes=f"One-by-one elimination: {iterations} iterations",
        )
