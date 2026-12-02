"""A single unmirrored square crop for capture, preview and inference."""
import threading
import time
import secrets
import numpy as np

MAX_CAMERA_FRAME_BYTES = 256 * 1024

def square_bgr(frame):
    if frame is None or frame.ndim != 3 or frame.shape[2] != 3 or min(frame.shape[:2]) == 0:
        raise ValueError('Camera did not provide a color image.')
    height, width = frame.shape[:2]
    size = min(height, width)
    top, left = (height-size)//2, (width-size)//2
    return frame[top:top+size, left:left+size].copy()

def model_input_rgb(square):
    return np.ascontiguousarray(square[:, :, ::-1])

class Camera:
    def __init__(self, source):
        self.browser_mode = source in ('', 'browser')
        self.source = 'browser' if self.browser_mode else source
        self.lock = threading.Lock()
        self.stop_event = threading.Event()
        self.frame, self.timestamp, self.sequence = None, 0, 0
        self.error = 'Camera has not started.'
        self.thread = None
        self.session = None
        self.session_until = 0

    def start(self):
        if self.browser_mode:
            self.error = 'Click Use computer camera and select your USB webcam.'
            return
        self.thread = threading.Thread(target=self._capture, daemon=True, name='tree-camera')
        self.thread.start()

    def start_browser(self):
        with self.lock:
            if not self.browser_mode:
                raise RuntimeError('This app is configured to use a camera attached to UNO Q.')
            if self.session and time.monotonic() < self.session_until:
                raise RuntimeError('A camera is already streaming in another tab. Stop it there first.')
            self.session = secrets.token_urlsafe(24)
            self.session_until = time.monotonic() + 15
            self.frame, self.timestamp = None, 0
            self.error = 'Waiting for the first computer-camera image.'
            return self.session

    def _check_session(self, session):
        if not self.browser_mode or not self.session or session != self.session:
            raise RuntimeError('Camera session ended. Click Use computer camera to reconnect.')

    def browser_frame(self, session, jpeg):
        import cv2
        with self.lock:
            self._check_session(session)
        if not 0 < len(jpeg) <= MAX_CAMERA_FRAME_BYTES or not jpeg.startswith(b'\xff\xd8'):
            raise ValueError('Send a JPEG camera image smaller than 256 KB.')
        frame = cv2.imdecode(np.frombuffer(jpeg, dtype=np.uint8), cv2.IMREAD_COLOR)
        if frame is None or max(frame.shape[:2]) > 1280:
            raise ValueError('Camera image is invalid or exceeds 1280 pixels per side.')
        crop = square_bgr(frame)
        with self.lock:
            # Decoding runs outside the lock; a stop/new session must invalidate it.
            self._check_session(session)
            self.frame, self.timestamp = crop, time.monotonic()
            self.sequence += 1
            self.session_until = self.timestamp + 3
            self.error = None
            return {'accepted': True, 'sequence': self.sequence}

    def stop_browser(self, session):
        with self.lock:
            self._check_session(session)
            self.session, self.frame, self.timestamp = None, None, 0
            self.error = 'Computer camera stopped. Click Use computer camera to reconnect.'

    def _capture(self):
        import cv2
        while not self.stop_event.is_set():
            cap = None
            try:
                # Use the explicit, discovered capture device; do not select video0 by guess.
                if not self.source:
                    raise RuntimeError('Set camera_device in settings.json after running discovery.')
                cap = cv2.VideoCapture(self.source, cv2.CAP_V4L2)
                if not cap.isOpened():
                    raise RuntimeError(f'Cannot open camera {self.source}.')
                cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG'))
                cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                cap.set(cv2.CAP_PROP_FPS, 15)
                cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                while not self.stop_event.is_set():
                    ok, frame = cap.read()
                    if not ok:
                        raise RuntimeError('Camera stopped delivering frames.')
                    crop = square_bgr(frame)
                    with self.lock:
                        self.frame, self.timestamp = crop, time.monotonic()
                        self.sequence += 1
                        self.error = None
            except Exception as exc:
                with self.lock:
                    self.frame, self.error = None, str(exc)
            finally:
                if cap is not None:
                    cap.release()
            self.stop_event.wait(2)

    def latest(self):
        with self.lock:
            if self.frame is None or time.monotonic()-self.timestamp > 1:
                raise RuntimeError(self.error or 'Camera frame is stale.')
            return self.frame.copy(), self.timestamp, self.sequence

    def status(self):
        with self.lock:
            age = time.monotonic()-self.timestamp if self.timestamp else None
            ready = self.frame is not None and age is not None and age <= 1
            return {'ready': ready, 'device': self.source, 'frame_age_ms':
                    round(age*1000) if age is not None else None,
                    'input': 'browser' if self.browser_mode else 'board',
                    'error': (self.error or 'Camera stream paused. Keep its tab open or reconnect.') if not ready else None}

    def stop(self):
        self.stop_event.set()
        if self.thread:
            self.thread.join(timeout=2)
