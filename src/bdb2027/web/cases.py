"""Provide local workshop controls without exposing player records."""
import threading
import uuid
from typing import Literal

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse

Case = Literal["opportunity", "interior", "pedigree", "pose"]
Video = Literal["opportunity", "interior", "pedigree", "pose", "pose-preview", "vertical", "turn", "promo", "workshop"]


def cases_router(data_root):
    """Bind the workflow to one configured data root."""
    router = APIRouter(prefix="/api/cases")
    sessions, lock = {}, threading.Lock()

    def local_request(request):
        origin = request.headers.get("origin")
        if request.url.hostname not in {"localhost", "127.0.0.1", "::1", "testserver"} or (
            origin and origin != str(request.base_url).rstrip("/")
        ):
            raise HTTPException(403, "Use the local platform from its own browser page.")

    @router.get("/catalog")
    def index():
        try:
            from bdb2027.case_workflow import catalog
        except ImportError as error:
            raise HTTPException(503, "Install the research and cache extras.") from error
        return catalog()

    @router.post("/{kind}/check")
    def check(kind: Case, request: Request):
        local_request(request)
        try:
            from bdb2027.case_fixtures import check_case_fixture
            fixture = check_case_fixture(kind)
        except (ValueError, OSError, ImportError) as error:
            raise HTTPException(400, str(error)) from error
        token = uuid.uuid4().hex
        with lock:
            if len(sessions) >= 32:
                expired = next((key for key, value in sessions.items() if value["state"] != "running"), None)
                if expired is None:
                    raise HTTPException(409, "Wait for an active calculation to finish.")
                del sessions[expired]
            sessions[token] = {"kind": kind, "state": "checked", "fixture": fixture}
        return {"execution_id": token, **fixture}

    @router.post("/{kind}/run/{token}")
    def run(kind: Case, token: str, request: Request):
        local_request(request)
        with lock:
            session = sessions.get(token)
            if not session or session["kind"] != kind:
                raise HTTPException(404, "Run the synthetic checks for this case first.")
            if session["state"] != "checked":
                raise HTTPException(409, "Start a new synthetic check for another execution.")
            session["state"] = "running"
        try:
            from bdb2027.case_workflow import execute_case
            report = execute_case(kind, data_root, token, session["fixture"])
        except (ValueError, OSError, ImportError) as error:
            with lock:
                session["state"] = "failed"
            raise HTTPException(400, str(error)) from error
        except Exception:
            with lock:
                session["state"] = "failed"
            raise
        with lock:
            session.update(state="complete", report=report)
        return report

    @router.get("/evidence/{token}")
    def evidence(token: str, request: Request):
        local_request(request)
        with lock:
            session = sessions.get(token)
            if not session or session["state"] != "complete":
                raise HTTPException(404, "Complete this execution before its evidence download.")
            report = session["report"]
        return JSONResponse(report, headers={"Content-Disposition": f'attachment; filename="case-{token}.json"'})

    @router.get("/video/{kind}")
    def video(kind: Video):
        from bdb2027.study_runner import PROJECT_ROOT
        path = PROJECT_ROOT / "outputs/cases/video" / f"{kind}.mp4"
        if not path.is_file():
            raise HTTPException(404, "Record this local video first.")
        return FileResponse(path, media_type="video/mp4")

    @router.get("/captions/{kind}")
    def captions(kind: Video):
        from bdb2027.study_runner import PROJECT_ROOT
        path = PROJECT_ROOT / "outputs/cases/video" / f"{kind}.vtt"
        if not path.is_file():
            raise HTTPException(404, "Assemble the local captions first.")
        return FileResponse(path, media_type="text/vtt")

    return router
