"""Expose the staged athleticism experiment through the local Bench."""
from typing import Literal

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from bdb2027.web.service import ExperimentError


def _execute(name, *arguments, **keywords):
    try:
        from bdb2027 import athleticism_runner
    except ImportError as error:
        raise HTTPException(status_code=503, detail="Install the research extra: pip install -e '.[research]'") from error
    try:
        return getattr(athleticism_runner, name)(*arguments, **keywords)
    except (ValueError, FileNotFoundError) as error:
        raise ExperimentError(str(error)) from error


def athleticism_router(data_root):
    """Return routes for one configured data root."""
    router = APIRouter(prefix="/api/athleticism")

    @router.get("/plan")
    def plan():
        return _execute("read_athleticism_plan")

    @router.post("/fixture")
    def fixture():
        return _execute("check_athleticism_fixture")

    @router.post("/prepare")
    def prepare():
        return _execute("prepare_athleticism", data_root)

    @router.post("/run/{run_id}")
    def run(run_id: str):
        return _execute("evaluate_athleticism", data_root, run_id)

    @router.get("/report/{run_id}")
    def report(run_id: str):
        return _execute("read_athleticism_report", run_id, data_root=data_root)

    @router.get("/video/{kind}")
    def video(kind: Literal["full", "teaser"]):
        from bdb2027.study_runner import PROJECT_ROOT
        path = PROJECT_ROOT / "outputs/athleticism/video" / f"{kind}.mp4"
        if not path.is_file():
            raise HTTPException(status_code=404, detail="Record this local video first.")
        return FileResponse(path, media_type="video/mp4")

    return router
