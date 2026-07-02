from src.constants.stages import STAGES
from src.types.research import ResearchResults, StageState


def stage_state(
    key: str,
    completed_stages: list[str],
    running: bool,
    done: bool,
) -> StageState:
    if key in completed_stages:
        return "done"
    if running and not done:
        for stage_key, *_ in STAGES:
            if stage_key not in completed_stages:
                return "running" if stage_key == key else "waiting"
    return "waiting"


def progress_pct(completed_stages: list[str]) -> int:
    return int((len(completed_stages) / len(STAGES)) * 100)
