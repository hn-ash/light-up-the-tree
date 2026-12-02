from fastapi import HTTPException, Request, Header
from fastapi.responses import Response
from pydantic import BaseModel, Field, StrictBool
from starlette.concurrency import run_in_threadpool
from vision import MAX_CAMERA_FRAME_BYTES

class ManualRequest(BaseModel):
    pattern: int = Field(ge=0, le=4, strict=True)

class LiveRequest(BaseModel):
    enabled: StrictBool

class CaptureRequest(BaseModel):
    label: str
    split: str
    session: str = Field(min_length=1, max_length=64)

class CameraStopRequest(BaseModel):
    session: str = Field(min_length=1, max_length=128)

def register_routes(ui, runtime):
    def guard(action):
        try:
            return action()
        except ValueError as exc:
            raise HTTPException(400, str(exc)) from exc
        except RuntimeError as exc:
            raise HTTPException(409, str(exc)) from exc

    def manual(body: ManualRequest):
        return guard(lambda: runtime.set_manual(body.pattern))

    def live(body: LiveRequest):
        return guard(lambda: runtime.set_live(body.enabled))

    def capture(body: CaptureRequest):
        return guard(lambda: runtime.capture(body.label, body.split, body.session))

    def start_camera():
        return guard(runtime.start_browser_camera)

    def stop_camera(body: CameraStopRequest):
        return guard(lambda: runtime.stop_browser_camera(body.session))

    async def camera_frame(request: Request, session: str = Header(alias='X-Camera-Session')):
        if request.headers.get('content-type', '').split(';')[0] != 'image/jpeg':
            raise HTTPException(415, 'Camera frames must be JPEG images.')
        data = bytearray()
        async for chunk in request.stream():
            if len(data) + len(chunk) > MAX_CAMERA_FRAME_BYTES:
                raise HTTPException(413, 'Camera image exceeds 256 KB.')
            data.extend(chunk)
        return await run_in_threadpool(guard, lambda: runtime.camera.browser_frame(session, bytes(data)))

    def frame():
        return Response(guard(runtime.jpeg), media_type='image/jpeg', headers={'Cache-Control':'no-store'})

    def download():
        return Response(runtime.dataset_zip(), media_type='application/zip',
                        headers={'Content-Disposition':'attachment; filename=tree-gesture-photos.zip',
                                 'Cache-Control':'no-store'})

    ui.expose_api('GET', '/api/status', runtime.status)
    ui.expose_api('GET', '/api/frame.jpg', frame)
    ui.expose_api('GET', '/api/dataset.zip', download)
    ui.expose_api('POST', '/api/manual', manual)
    ui.expose_api('POST', '/api/live', live)
    ui.expose_api('POST', '/api/capture', capture)
    ui.expose_api('POST', '/api/camera/start', start_camera)
    ui.expose_api('POST', '/api/camera/stop', stop_camera)
    ui.expose_api('POST', '/api/camera/frame', camera_frame)
