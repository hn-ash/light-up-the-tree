// Sends camera images to UNO Q. It never saves photos or performs inference.
(() => {
  const video = document.createElement('video');
  video.muted = true; video.playsInline = true;
  const canvas = document.createElement('canvas');
  const context = canvas.getContext('2d');
  let stream = null, session = null, generation = 0, starting = false;
  const selector = $('computer-camera-select');
  const startButton = $('computer-camera-start');
  const stopButton = $('computer-camera-stop');
  const pause = ms => new Promise(resolve => setTimeout(resolve, ms));

  function release() {
    generation++;
    if (stream) stream.getTracks().forEach(track => track.stop());
    stream = null; video.srcObject = null;
    stopButton.hidden = true; startButton.hidden = false;
    capturing = false;
    const oldSession = session; session = null;
    return oldSession;
  }

  async function stop() {
    const oldSession = release();
    if (oldSession) await request('/api/camera/stop', {session:oldSession});
    await refresh();
  }

  async function sendFrames(epoch) {
    try {
      while (stream && generation === epoch) {
        if (!video.videoWidth) { await pause(100); continue; }
        const scale = Math.min(1, 640 / Math.max(video.videoWidth, video.videoHeight));
        canvas.width = Math.round(video.videoWidth * scale);
        canvas.height = Math.round(video.videoHeight * scale);
        context.drawImage(video, 0, 0, canvas.width, canvas.height);
        const blob = await new Promise(resolve => canvas.toBlob(resolve, 'image/jpeg', .85));
        if (generation !== epoch) return;
        if (!blob) throw new Error('Could not read a camera image.');
        const response = await fetch('/api/camera/frame', {method:'POST',
          headers:{'Content-Type':'image/jpeg', 'X-Camera-Session':session},
          body:blob, signal:AbortSignal.timeout(5000)});
        if (!response.ok) {
          const detail = await response.json();
          throw new Error(detail.detail || 'UNO Q could not receive the camera image.');
        }
        await pause(150);
      }
    } catch (error) {
      if (generation !== epoch) return;
      try { await stop(); } catch (_) { /* Connection status is shown below. */ }
      notice('Camera streaming stopped. '+error.message+' Reconnect UNO Q, then click Use computer camera.');
    }
  }

  async function start() {
    if (starting) return;
    starting = true; startButton.disabled = true; selector.disabled = true;
    notice('');
    try {
      if (!navigator.mediaDevices?.getUserMedia) {
        throw new Error('Open http://localhost:8767 in Chrome or Edge to use your computer camera.');
      }
      if (session) await stop();
      const epoch = ++generation;
      let selected = selector.value;
      let next = await navigator.mediaDevices.getUserMedia({audio:false,
        video:{width:{ideal:640},height:{ideal:480}, ...(selected ? {deviceId:{exact:selected}} : {})}});
      if (generation !== epoch) { next.getTracks().forEach(t=>t.stop()); return; }
      stream = next;
      const cameras = (await navigator.mediaDevices.enumerateDevices()).filter(device=>device.kind==='videoinput');
      if (!selected) {
        const usb = cameras.find(device=>/usb|trausi|webcam/i.test(device.label) && !/integrated|internal/i.test(device.label));
        if (usb && usb.deviceId !== stream.getVideoTracks()[0].getSettings().deviceId) {
          stream.getTracks().forEach(track=>track.stop());
          next = await navigator.mediaDevices.getUserMedia({audio:false,
            video:{deviceId:{exact:usb.deviceId},width:{ideal:640},height:{ideal:480}}});
          if (generation !== epoch) { next.getTracks().forEach(t=>t.stop()); return; }
          stream = next;
        }
      }
      selected = stream.getVideoTracks()[0].getSettings().deviceId;
      selector.replaceChildren(...cameras.map((device,i)=>{
        const option = document.createElement('option');
        option.value = device.deviceId; option.textContent = device.label || `Camera ${i+1}`;
        return option;
      }));
      selector.value = selected;
      video.srcObject = stream;
      await video.play();
      const started = await request('/api/camera/start', {});
      if (generation !== epoch) { await request('/api/camera/stop', {session:started.session}); return; }
      session = started.session;
      stream.getVideoTracks()[0].addEventListener('ended', async()=>{
        if (generation !== epoch) return;
        try { await stop(); } catch (_) {}
        notice('The webcam disconnected. Reconnect it and click Use computer camera.');
      });
      startButton.hidden = true; stopButton.hidden = false;
      void sendFrames(epoch);
    } catch (error) {
      try { await stop(); } catch (_) {}
      notice(error.name === 'NotAllowedError' ?
        'Camera access was blocked. Allow camera access for localhost in your browser, then try again. If this panel cannot request access, open http://localhost:8767 in Chrome or Edge.' :
        error.name === 'NotReadableError' ? 'Your webcam is busy. Close other camera apps, then try again.' :
        error.name === 'NotFoundError' ? 'No camera found. Connect the USB webcam to your laptop, then try again.' : error.message);
    } finally {
      starting = false; startButton.disabled = false; selector.disabled = false;
    }
  }

  startButton.onclick = start;
  stopButton.onclick = async()=>{try {await stop();} catch(error) {notice(error.message);}};
  selector.onchange = ()=>{if (stream) void start();};
  window.addEventListener('pagehide', ()=>{
    const oldSession = release();
    if (oldSession) navigator.sendBeacon('/api/camera/stop', new Blob([JSON.stringify({session:oldSession})], {type:'application/json'}));
  });
})();
