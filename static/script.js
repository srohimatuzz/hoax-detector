async function checkText() {
  const text = document.getElementById('txt').value;
  if (!text.trim()) {
    alert('Masukkan teks berita terlebih dahulu');
    return;
  }
  document.getElementById('result').innerText = 'Memproses...';
  const resp = await fetch('/api/check', {
    method: 'POST',
    headers: {'Content-Type':'application/json'},
    body: JSON.stringify({text})
  });
  const data = await resp.json();
  if (resp.ok) {
    document.getElementById('result').innerHTML = `<b>Hasil:</b> ${data.label} <br> <b>Probabilitas:</b> ${(data.probability*100).toFixed(2)}%`;
    loadHistory();
  } else {
    document.getElementById('result').innerText = data.error || 'Terjadi kesalahan';
  }
}

async function loadHistory(){
  const resp = await fetch('/history');
  const items = await resp.json();
  const el = document.getElementById('history');
  if(items.length === 0){ el.innerText = 'Belum ada riwayat'; return; }
  let html = '<ul>';
  items.forEach(it => {
    html += `<li><small>${it.created_at}</small> — <b>${it.label}</b> (${(it.prob*100).toFixed(1)}%) — ${escapeHtml(it.text.slice(0,140))}...</li>`;
  });
  html += '</ul>';
  el.innerHTML = html;
}
function escapeHtml(str){ return str.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');}

document.getElementById('checkBtn').addEventListener('click', checkText);
window.onload = loadHistory;
