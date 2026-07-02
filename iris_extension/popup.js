const API = 'http://127.0.0.1:8000/clients/search/';
const ADD_API = 'http://127.0.0.1:8000/clients/add-api/';

let debounce;

function showTab(tab) {
  document.getElementById('tabSearch').style.display = tab === 'search' ? '' : 'none';
  document.getElementById('tabAdd').style.display = tab === 'add' ? '' : 'none';
  document.getElementById('btnSearch').classList.toggle('active', tab === 'search');
  document.getElementById('btnAdd').classList.toggle('active', tab === 'add');
  if (tab === 'search') document.getElementById('searchInput').focus();
  if (tab === 'add') document.getElementById('addName').focus();
}

async function saveClient() {
  const cnic = document.getElementById('addCnic').value.trim();
  if (!cnic) { setAddStatus('CNIC is required.', 'error'); return; }

  const payload = {
    name: document.getElementById('addName').value.trim(),
    cnic,
    fbr_username: document.getElementById('addUsername').value.trim(),
    fbr_password: document.getElementById('addPassword').value.trim(),
    mobile: document.getElementById('addMobile').value.trim(),
  };

  document.getElementById('saveBtn').disabled = true;
  setAddStatus('Saving...', '');

  try {
    const res = await fetch(ADD_API, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (data.success) {
      setAddStatus(`✅ "${data.name}" saved successfully!`, 'success');
      // Fill IRIS fields then close popup
      const savedUsername = payload.fbr_username || payload.cnic.replace(/-/g, '');
      const savedPassword = payload.fbr_password;
      if (savedUsername && savedPassword) {
        const [activeTab] = await chrome.tabs.query({ active: true, currentWindow: true });
        chrome.tabs.sendMessage(activeTab.id, {
          action: 'fill',
          username: savedUsername,
          password: savedPassword,
        }, () => { window.close(); });
      } else {
        setTimeout(() => window.close(), 1000);
      }
    } else {
      setAddStatus('❌ ' + (data.error || 'Failed to save.'), 'error');
    }
  } catch (e) {
    setAddStatus('❌ Cannot connect to MIS. Is the server running?', 'error');
  }
  document.getElementById('saveBtn').disabled = false;
}

function setAddStatus(msg, type) {
  const el = document.getElementById('addStatus');
  el.textContent = msg;
  el.className = 'status ' + type;
}

async function checkTab() {
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  if (!tab.url.includes('iris.fbr.gov.pk')) {
    document.getElementById('notIris').style.display = 'block';
    document.getElementById('tabSearch').style.display = 'none';
    document.getElementById('tabAdd').style.display = 'none';
  }
  return tab;
}

async function search(q) {
  const res = await fetch(`${API}?q=${encodeURIComponent(q)}`);
  return res.json();
}

function setStatus(msg, type = '') {
  const el = document.getElementById('status');
  el.textContent = msg;
  el.className = 'status ' + type;
}

function renderResults(results) {
  const container = document.getElementById('results');
  if (!results.length) {
    container.innerHTML = '<div class="status">No clients found.</div>';
    return;
  }
  container.innerHTML = results.map(c => `
    <div class="result-item" data-user="${c.fbr_username}" data-pass="${c.fbr_password}" data-name="${c.name}">
      <div class="result-name">${c.name || '<em>No Name</em>'}</div>
      <div class="result-cnic">CNIC: ${c.cnic}</div>
      ${c.fbr_username ? `<div class="result-ntn">Username: ${c.fbr_username}</div>` : ''}
    </div>
  `).join('');

  container.querySelectorAll('.result-item').forEach(item => {
    item.addEventListener('click', () => fillIris(
      item.dataset.user,
      item.dataset.pass,
      item.dataset.name
    ));
  });
}

async function fillIris(username, password, name) {
  if (!username || !password) {
    setStatus('⚠️ No FBR credentials saved for this client.', 'error');
    return;
  }
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  setStatus('Filling form...', '');

  // Inject content script first (handles case where page was open before extension loaded)
  try {
    await chrome.scripting.executeScript({
      target: { tabId: tab.id },
      files: ['content.js'],
    });
  } catch (e) { /* already injected, ignore */ }

  setTimeout(() => {
    chrome.tabs.sendMessage(tab.id, { action: 'fill', username, password }, (response) => {
      if (chrome.runtime.lastError || !response) {
        setStatus('❌ Refresh the IRIS page (F5) then try again.', 'error');
        return;
      }
      if (response.success) {
        setStatus(`✅ Filled for ${name || username}. Click LOGIN.`, 'success');
      } else {
        setStatus('❌ Failed: ' + response.error, 'error');
      }
    });
  }, 300);
}

// Extend search API to return fbr credentials
async function searchWithCreds(q) {
  const res = await fetch(`${API}?q=${encodeURIComponent(q)}`);
  const data = await res.json();
  // Fetch creds for each result
  const enriched = await Promise.all(data.results.map(async c => {
    const r = await fetch(`http://127.0.0.1:8000/clients/${c.id}/creds/`);
    const creds = await r.json();
    return { ...c, fbr_username: creds.fbr_username, fbr_password: creds.fbr_password };
  }));
  return enriched;
}

document.addEventListener('DOMContentLoaded', async () => {
  await checkTab();

  // CNIC → auto-fill username
  const cnicInput = document.getElementById('addCnic');
  const usernameInput = document.getElementById('addUsername');
  let userEdited = false;
  cnicInput.addEventListener('input', function () {
    if (!userEdited) usernameInput.value = this.value.replace(/-/g, '');
  });
  usernameInput.addEventListener('input', function () {
    userEdited = this.value.trim() !== '';
  });

  document.getElementById('btnSearch').addEventListener('click', () => showTab('search'));
  document.getElementById('btnAdd').addEventListener('click', () => showTab('add'));
  document.getElementById('saveBtn').addEventListener('click', saveClient);

  const input = document.getElementById('searchInput');
  input.focus();

  input.addEventListener('input', () => {
    clearTimeout(debounce);
    const q = input.value.trim();
    if (q.length < 2) {
      document.getElementById('results').innerHTML = '';
      return;
    }
    debounce = setTimeout(async () => {
      try {
        const results = await searchWithCreds(q);
        renderResults(results);
      } catch (e) {
        setStatus('❌ Cannot connect to NTN Consultancy MIS. Is the server running?', 'error');
      }
    }, 300);
  });
});
