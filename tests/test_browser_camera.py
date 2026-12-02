import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import cv2
import numpy as np
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'python'))
from runtime import Runtime
from routes import register_routes
from vision import Camera
from test_api import WebFixture


def photo():
    frame = np.zeros((48, 80, 3), dtype=np.uint8)
    frame[:, 16:40] = [0, 0, 255]
    frame[:, 40:64] = [255, 0, 0]
    return cv2.imencode('.jpg', frame)[1].tobytes()


class BrowserCameraTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.runtime = Runtime(self.temp.name, {'camera_device': '', 'model_file': 'missing.eim'}, None)
        self.camera = self.runtime.camera
        web = WebFixture()
        register_routes(web, self.runtime)
        self.client = TestClient(web.app)

    def begin(self):
        response = self.client.post('/api/camera/start')
        self.assertEqual(response.status_code, 200)
        return response.json()['session']

    def send(self, token, data=None, content_type='image/jpeg'):
        return self.client.post('/api/camera/frame', content=data if data is not None else photo(),
                                headers={'X-Camera-Session': token, 'Content-Type': content_type})

    def test_real_jpeg_reaches_preview_and_only_capture_saves_it(self):
        token = self.begin()
        self.assertFalse(self.camera.status()['ready'])
        self.assertEqual(self.send(token).status_code, 200)
        self.assertTrue(self.client.get('/api/status').json()['camera']['ready'])
        self.assertEqual(list(Path(self.temp.name).rglob('*.jpg')), [])
        preview = self.client.get('/api/frame.jpg')
        crop = cv2.imdecode(np.frombuffer(preview.content, np.uint8), cv2.IMREAD_COLOR)
        self.assertEqual(crop.shape, (48, 48, 3))
        self.assertGreater(int(crop[20, 5, 2]), 240)  # Red stays on the left, unmirrored.
        self.assertGreater(int(crop[20, 42, 0]), 240)
        captured = self.client.post('/api/capture', json={'label': 'peace', 'split': 'training', 'session': 'person-a'})
        self.assertEqual(captured.status_code, 200)
        self.assertEqual(len(list(Path(self.temp.name).rglob('*.jpg'))), 1)
        self.assertEqual(self.client.post('/api/live', json={'enabled': True}).status_code, 409)

    def test_camera_stop_invalidates_queued_frames_and_clears_preview(self):
        token = self.begin()
        self.assertEqual(self.send(token).status_code, 200)
        stopped = self.client.post('/api/camera/stop', json={'session': token})
        self.assertEqual(stopped.status_code, 200)
        self.assertEqual(self.send(token).status_code, 409)
        self.assertFalse(self.camera.status()['ready'])
        self.assertEqual(self.client.get('/api/frame.jpg').status_code, 409)

    def test_second_tab_cannot_mix_frames_or_stop_active_camera(self):
        token = self.begin()
        self.assertEqual(self.client.post('/api/camera/start').status_code, 409)
        self.assertEqual(self.send('wrong-session').status_code, 409)
        self.assertEqual(self.client.post('/api/camera/stop', json={'session': 'wrong-session'}).status_code, 409)
        self.assertEqual(self.send(token).status_code, 200)

    def test_stale_frames_cannot_be_captured_and_expired_tab_can_be_replaced(self):
        with patch('vision.time.monotonic', return_value=100):
            token = self.begin()
            self.assertEqual(self.send(token).status_code, 200)
        with patch('vision.time.monotonic', return_value=102):
            self.assertFalse(self.camera.status()['ready'])
            self.assertEqual(self.client.get('/api/frame.jpg').status_code, 409)
        with patch('vision.time.monotonic', return_value=104):
            replacement = self.begin()
            self.assertNotEqual(replacement, token)
            self.assertEqual(self.send(token).status_code, 409)
            self.assertEqual(self.send(replacement).status_code, 200)

    def test_bad_images_and_oversized_payloads_rejected(self):
        token = self.begin()
        self.assertEqual(self.send(token, b'not an image').status_code, 400)
        self.assertEqual(self.send(token, b'x' * (256 * 1024 + 1)).status_code, 413)
        self.assertEqual(self.send(token, photo(), 'text/plain').status_code, 415)
        self.assertFalse(self.camera.status()['ready'])

    def test_board_camera_cannot_be_overwritten_by_browser(self):
        self.runtime.camera = Camera('/dev/verified-webcam')
        self.assertEqual(self.client.post('/api/camera/start').status_code, 409)


if __name__ == '__main__':
    unittest.main()
