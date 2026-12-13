"""FastAPI adapter for the experimentation platform."""
from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles

from bdb2027.study_runner import DEFAULT_OUTPUT, PROJECT_ROOT, read_plan, run_study
from bdb2027.web.athleticism import athleticism_router
from bdb2027.web.cases import cases_router
from bdb2027.web.service import DEFAULT_DRILL, ExperimentDataMissing, ExperimentError, ExperimentService


def static_directory():
    """Return the static web assets directory."""
    return Path(__file__).resolve().parent / "static"


@lru_cache(maxsize=4)
def service_for(data_root=None, log_path=None):
    """Return a cached service for one data root."""
    return ExperimentService(data_root, log_path=log_path)


def create_app(data_root=None, log_path=None):
    """Create the web application."""
    app = FastAPI(title="Big Data Bowl 2027 Experiment Bench")
    service = service_for(data_root, log_path)
    app.include_router(athleticism_router(service.data_root))
    app.include_router(cases_router(service.data_root))

    @app.exception_handler(ExperimentDataMissing)
    async def missing_data_handler(_request: Request, error: ExperimentDataMissing):
        return JSONResponse(status_code=503, content={"detail": str(error)})

    @app.exception_handler(ExperimentError)
    async def experiment_error_handler(_request: Request, error: ExperimentError):
        return JSONResponse(status_code=400, content={"detail": str(error)})

    @app.get("/api/status")
    def status():
        return service.status()

    @app.get("/api/options")
    def options(position_group: str | None = Query(default=None)):
        return service.options(position_group=position_group)

    @app.get("/api/study/plan")
    def study_plan():
        try:
            return read_plan()
        except (ValueError, KeyError, FileNotFoundError) as error:
            raise ExperimentError(f"The study plan could not load: {error}") from error

    @app.get("/workshop")
    def workshop_deck():
        return FileResponse(PROJECT_ROOT / "docs/workshop-slides.html", media_type="text/html")

    @app.get("/api/study/video")
    def study_video():
        video = DEFAULT_OUTPUT / "demo.mp4"
        if not video.is_file():
            raise HTTPException(status_code=404, detail="Record the local workshop demo first.")
        return FileResponse(video, media_type="video/mp4")

    @app.post("/api/study/run")
    def study_run():
        try:
            return run_study(service.data_root)
        except (ValueError, FileNotFoundError) as error:
            raise ExperimentError(str(error)) from error

    @app.get("/api/experiment")
    def experiment(
        drill: str = DEFAULT_DRILL,
        feature: str = "mean_speed_gain_after_turn",
        outcome: str = "mean_player_get_off",
        draft_year: int | None = Query(default=None),
        season: int | None = Query(default=None),
        position_group: str | None = Query(default=None),
    ):
        return service.run(drill, feature, outcome, draft_year, season, position_group=position_group)

    @app.get("/api/experiments")
    def experiments(limit: int = Query(default=50, ge=1, le=200)):
        return {"experiments": service.recent_experiments(limit=limit)}

    @app.get("/api/experiment.csv")
    def experiment_csv(
        drill: str = DEFAULT_DRILL,
        feature: str = "mean_speed_gain_after_turn",
        outcome: str = "mean_player_get_off",
        draft_year: int | None = Query(default=None),
        season: int | None = Query(default=None),
        position_group: str | None = Query(default=None),
    ):
        csv_text = service.export_csv(drill, feature, outcome, draft_year, season, position_group=position_group)
        filename = f"{drill.lower()}-{feature}-{outcome}.csv"
        return Response(
            content=csv_text,
            media_type="text/csv",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )

    app.mount("/", StaticFiles(directory=static_directory(), html=True), name="web")
    return app


app = create_app()
