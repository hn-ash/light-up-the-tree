const $ = id => document.getElementById(id);
const names = {background:'No gesture',open_palm:'Open palm',peace:'Peace sign',thumbs_up:'Thumbs up',fist:'Fist'};
let capturing = false, cameraReady = false;
function notice(message) { $('notice').textContent = message; $('notice').hidden = !message; }
async function request(path, body) {
  const response = await fetch(path, body === undefined ? {cache:'no-store'} : {
    method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)
  });
  const data = await response.json();
  if (!response.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'Check the values and try again.');
  return data;
}
async function action(path, body) {
  try { notice(''); await request(path, body); await refresh(); }
  catch (e) { notice(e.message); }
}
function badge(id, name, status) {
  $(id).textContent = `${name} · ${status.ready ? 'ready' : 'not ready'}`;
  $(id).className = status.ready ? 'ready' : 'waiting';
  $(id).title = status.error || '';
}
async function refresh() {
  try {
    const s = await request('/api/status');
    cameraReady = s.camera.ready;
    $('computer-camera-controls').hidden = s.camera.input === 'board';
    badge('camera-status','Camera',s.camera); badge('model-status','Model',s.model); badge('hardware-status','Tree',s.hardware);
    $('mode-badge').textContent = s.control.sequence_active ? 'SEQUENCE' :
      s.control.awaiting_neutral ? 'LOWER HAND' :
      s.control.mode === 'manual' ? 'LIGHT TEST' : s.control.mode.toUpperCase();
    $('live').disabled = !(s.camera.ready && s.model.ready && s.hardware.ready) || s.control.mode === 'live';
    $('live').title = s.model.error || s.hardware.error || s.camera.error || '';
    $('capture').disabled = capturing || !s.camera.ready;
    $('camera-message').hidden = s.camera.ready;
    $('camera').hidden = !s.camera.ready;
    $('camera-message').textContent = s.camera.error || 'Waiting for your camera';
    $('next-step').textContent = !s.camera.ready ? 'Start with your camera, then collect gesture photos in Teach your tree.' :
      !s.model.ready ? `Waiting for App Lab’s selected model: ${s.model.error || 'open Image Classification → AI Models and choose the trained gesture impulse.'}` :
      'Your camera and model are ready. Hold a pose, then start gesture recognition.';
    if (!s.camera.ready) $('camera').removeAttribute('src');
    const prediction = s.prediction;
    if (s.control.sequence_active) {
      $('prediction').textContent = `Sequence playing · ${s.control.sequence_remaining}s`;
      $('confidence').textContent = 'Gesture detection paused';
    } else if (s.control.awaiting_neutral) {
      $('prediction').textContent = 'Lower your hand to play again.';
      $('confidence').textContent = 'Waiting for “No gesture”';
    } else if (s.control.mode === 'live' && prediction && prediction.age_ms < 1500) {
      const [label, score] = Object.entries(prediction.scores).sort((a,b)=>b[1]-a[1])[0];
      $('prediction').textContent = names[label] || label;
      $('confidence').textContent = `${Math.round(score*100)}% · ${prediction.latency_ms} ms`;
    } else {
      $('prediction').textContent = s.control.mode === 'manual' ? 'Testing lights directly.' : s.control.mode === 'live' ? 'Waiting for a fresh prediction.' : 'Ready when you are.';
      $('confidence').textContent = '';
    }
    $('counts').replaceChildren(...Object.keys(names).map(label=>{
      const tr = document.createElement('tr');
      [names[label],s.counts.training[label],s.counts.testing[label]].forEach(value=>{
        const td=document.createElement('td'); td.textContent=value; tr.append(td);
      }); return tr;
    }));
  } catch(e) {
    cameraReady=false;
    $('live').disabled=true; $('capture').disabled=true;
    $('camera').hidden=true; $('camera-message').hidden=false;
    $('camera-message').textContent='UNO Q disconnected. Reconnect the board to restore the preview.';
    notice('Connection to the tree was lost. '+e.message);
  }
}
function tab(name) {
  for(const n of ['lights','capture']) {
    $(`tab-${n}`).setAttribute('aria-selected',n===name);
    $(`${n}-panel`).hidden=n!==name;
  }
}
$('tab-lights').onclick=()=>tab('lights'); $('tab-capture').onclick=()=>tab('capture');
document.querySelectorAll('[data-pattern]').forEach(b=>b.onclick=()=>action('/api/manual',{pattern:Number(b.dataset.pattern)}));
$('live').onclick=()=>action('/api/live',{enabled:true});
$('stop').onclick=()=>action('/api/manual',{pattern:0});
$('cancel-capture').onclick=()=>{capturing=false;};
$('capture').onclick=async()=>{
  capturing=true; notice(''); $('capture').disabled=true; $('cancel-capture').disabled=false;
  const body={label:$('label').value,split:$('split').value,session:$('session').value.trim()};
  let saved=0;
  try {
    await request('/api/live',{enabled:false});
    for(let i=3;i>0 && capturing;i--) { $('capture-progress').textContent=`Get ready: ${i}…`; await new Promise(r=>setTimeout(r,1000)); }
    while(capturing && saved<30) {
      await request('/api/capture',body); saved++;
      $('capture-progress').textContent=`${saved}/30 photos saved. Move your hand slightly.`;
      await new Promise(r=>setTimeout(r,600));
    }
  } catch(e) { notice(e.message); }
  finally {capturing=false; $('cancel-capture').disabled=true; $('capture-progress').textContent=`${saved} photos saved for ${names[body.label]}.`; await refresh();}
};
async function pollStatus(){await refresh();setTimeout(pollStatus,1000);}
async function pollFrame(){
  if(cameraReady) {
    try {
      const response=await fetch('/api/frame.jpg',{cache:'no-store'});
      if(response.ok) {
        const url=URL.createObjectURL(await response.blob());
        const old=$('camera').dataset.blob;
        $('camera').src=url; $('camera').dataset.blob=url;
        if(old) URL.revokeObjectURL(old);
      }
    } catch(_) { /* Status polling reports connectivity errors. */ }
  }
  setTimeout(pollFrame,180);
}
pollStatus(); pollFrame();
