// Shared helpers across pages.

// Tell the server which time zone to show times in.
document.cookie = `tz=${Intl.DateTimeFormat().resolvedOptions().timeZone}; path=/; max-age=31536000; SameSite=Lax`;

function escapeHtml(value) {
  return String(value ?? '').replace(/[&<>"']/g, (c) => (
    { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]
  ));
}

// Shrink photos the server would refuse. Smaller photos are sent untouched.
async function shrinkPhoto(file, maxSide, maxBytes) {
  try {
    const bitmap = await createImageBitmap(file);
    const scale = Math.min(1, maxSide / Math.max(bitmap.width, bitmap.height));
    if (scale === 1 && file.size <= maxBytes) return file;
    const canvas = document.createElement('canvas');
    canvas.width = Math.round(bitmap.width * scale);
    canvas.height = Math.round(bitmap.height * scale);
    const ctx = canvas.getContext('2d');
    ctx.fillStyle = '#fff';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.drawImage(bitmap, 0, 0, canvas.width, canvas.height);
    const blob = await new Promise((done) => canvas.toBlob(done, 'image/jpeg', 0.92));
    return blob ? new File([blob], 'photo.jpg', { type: 'image/jpeg' }) : file;
  } catch (err) {
    return file; // let the server decide whether it can read it
  }
}

// Upload form used by the pest and disease pages.
function setupScanPage({ prefix, url, render }) {
  const $ = (name) => document.getElementById(`${prefix}-${name}`);
  const dropzone = $('dropzone');
  const fileInput = $('file');
  const submitBtn = $('submit');
  const errorBox = $('error');
  const results = $('results');
  const storageKey = `aura-last-${prefix}`;
  let photo = null;

  function showError(message) {
    errorBox.textContent = message;
    errorBox.style.display = message ? 'block' : 'none';
  }

  function choose(file) {
    if (!file) return;
    showError('');
    if (!file.type.startsWith('image/')) {
      showError('That file is not a photo. Try a JPG or PNG.');
      return;
    }
    photo = file;
    const preview = $('preview');
    if (preview.src.startsWith('blob:')) URL.revokeObjectURL(preview.src);
    preview.src = URL.createObjectURL(file);
    $('preview-wrap').classList.add('show');
    $('filename').textContent = file.name;
    submitBtn.disabled = false;
  }

  fileInput.addEventListener('change', () => choose(fileInput.files[0]));
  ['dragover', 'dragenter'].forEach((evt) => dropzone.addEventListener(evt, (e) => {
    e.preventDefault();
    dropzone.classList.add('drag-over');
  }));
  ['dragleave', 'drop'].forEach((evt) => dropzone.addEventListener(evt, (e) => {
    e.preventDefault();
    dropzone.classList.remove('drag-over');
  }));
  dropzone.addEventListener('drop', (e) => choose(e.dataTransfer.files[0]));

  $('form').addEventListener('submit', async (e) => {
    e.preventDefault();
    if (!photo) return;
    showError('');
    $('loading').style.display = 'flex';
    submitBtn.disabled = true;
    try {
      const form = $('form');
      const body = new FormData();
      body.append('image', await shrinkPhoto(photo, Number(form.dataset.maxSide), Number(form.dataset.maxMb) * 0.9 * 1024 * 1024));
      const res = await fetch(url, { method: 'POST', body });
      const data = await res.json().catch(() => null);
      if (!res.ok || !data) {
        throw new Error((data && data.error) || (res.status === 413
          ? 'That photo is too large. Try a smaller one.'
          : 'Could not analyze the photo. Please try again.'));
      }
      results.innerHTML = render(data);
      try { sessionStorage.setItem(storageKey, JSON.stringify(data)); } catch (err) { /* storage full: skip */ }
    } catch (err) {
      showError(err instanceof TypeError ? 'Could not reach the server. Check your connection and try again.' : err.message);
    } finally {
      $('loading').style.display = 'none';
      submitBtn.disabled = false;
    }
  });

  // Show the last result again after moving between pages. The marked-up photo is
  // only kept in this browser tab, so other tabs show the result without it.
  const last = JSON.parse(document.getElementById('last-scan').textContent);
  if (last) {
    let saved = null;
    try { saved = JSON.parse(sessionStorage.getItem(storageKey)); } catch (err) { /* ignore */ }
    const same = saved && saved.id === last.id && saved.ts === last.ts;
    results.innerHTML = render(same ? { ...saved, time: last.time } : last);
  }
}
