const state = { files: [], playlists: [], activePlaylist: null };
const $ = (selector) => document.querySelector(selector);
const $$ = (selector) => [...document.querySelectorAll(selector)];

async function api(path, options = {}) {
  const response = await fetch(path, options);
  if (!response.ok) {
    let message = `${response.status} ${response.statusText}`;
    try { message = (await response.json()).detail || message; } catch (_) {}
    throw new Error(message);
  }
  if (response.status === 204) return null;
  const contentType = response.headers.get("content-type") || "";
  return contentType.includes("application/json") ? response.json() : response;
}

function toast(message, error = false) {
  const node = $("#toast");
  node.textContent = message;
  node.className = `show${error ? " error" : ""}`;
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => node.className = "", 2800);
}

function bytes(value) {
  if (!value) return "0 B";
  const units = ["B", "KB", "MB", "GB"];
  const unit = Math.min(Math.floor(Math.log(value) / Math.log(1024)), units.length - 1);
  return `${(value / 1024 ** unit).toFixed(unit ? 1 : 0)} ${units[unit]}`;
}

function date(value) {
  return new Date(value).toLocaleDateString([], { month: "short", day: "2-digit", year: "numeric" });
}

function escapeHtml(value = "") {
  return String(value).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#039;" })[c]);
}

async function refreshInfo() {
  const info = await api("/api/v1/info");
  $("#file-count").textContent = String(info.stats.total_files).padStart(2, "0");
  $("#playlist-count").textContent = String(info.stats.total_playlists).padStart(2, "0");
  $("#storage-count").textContent = bytes(info.stats.storage_used_bytes);
}

async function loadFiles() {
  const search = encodeURIComponent($("#file-search").value);
  const format = encodeURIComponent($("#format-filter").value);
  state.files = await api(`/api/v1/files?search=${search}&format=${format}`);
  const table = $("#file-table");
  table.innerHTML = state.files.map(file => `
    <tr>
      <td>${escapeHtml(file.display_name)}${file.artist ? `<small>${escapeHtml(file.artist)}</small>` : ""}</td>
      <td><span class="format-chip">${escapeHtml(file.format.toUpperCase())}</span></td>
      <td>${bytes(file.file_size_bytes)}</td>
      <td>${date(file.date_added)}</td>
      <td class="path-cell" title="${escapeHtml(file.file_path)}">${escapeHtml(file.file_path)}</td>
      <td><div class="control-row">
        <button class="icon-button favorite ${file.is_favorite ? "active" : ""}" data-favorite="${file.id}" title="Toggle favorite">★</button>
        <button class="icon-button" data-download="${file.id}">GET</button>
        <button class="icon-button danger" data-delete-file="${file.id}">DEL</button>
      </div></td>
    </tr>`).join("");
  $("#file-empty").hidden = state.files.length > 0;
  const current = $("#format-filter").value;
  const formats = [...new Set(state.files.map(file => file.format))].sort();
  if (!current) $("#format-filter").innerHTML = `<option value="">ALL FORMATS</option>${formats.map(f => `<option>${f}</option>`).join("")}`;
  $("#track-select").innerHTML = `<option value="">SELECT TRACK...</option>${state.files.map(file => `<option value="${file.id}">${escapeHtml(file.display_name)}</option>`).join("")}`;
}

async function loadPlaylists(selectId = state.activePlaylist?.id) {
  state.playlists = await api("/api/v1/playlists");
  $("#playlist-list").innerHTML = state.playlists.length
    ? state.playlists.map(p => `<button class="playlist-card ${p.id === selectId ? "active" : ""}" data-playlist="${p.id}">${escapeHtml(p.name)}<small>${p.tracks.length} TRACK${p.tracks.length === 1 ? "" : "S"}</small></button>`).join("")
    : `<div class="empty">NO DECKS</div>`;
  if (selectId && state.playlists.some(p => p.id === selectId)) await selectPlaylist(selectId, false);
  else if (!state.playlists.length) {
    state.activePlaylist = null;
    $("#deck-empty").hidden = false;
    $("#deck-content").hidden = true;
  }
}

async function selectPlaylist(id, reloadList = true) {
  state.activePlaylist = await api(`/api/v1/playlists/${id}`);
  $("#deck-empty").hidden = true;
  $("#deck-content").hidden = false;
  $("#active-playlist-name").textContent = state.activePlaylist.name;
  $("#deck-state").textContent = `${state.activePlaylist.tracks.length} TRACKS`;
  $("#share-button").textContent = state.activePlaylist.is_shared ? "COPY SHARE LINK" : "SHARE LINK";
  $("#playlist-tracks").innerHTML = state.activePlaylist.tracks.length
    ? state.activePlaylist.tracks.map(track => `<li><span>${String(track.position).padStart(2,"0")}</span><div>${escapeHtml(track.audio_file.display_name)}<small>${escapeHtml(track.audio_file.artist || track.audio_file.format.toUpperCase())}</small></div><button class="icon-button danger" data-remove-track="${track.id}">EJECT</button></li>`).join("")
    : `<li><span>--</span><div>DECK IS EMPTY<small>LOAD A TRACK FROM THE VAULT</small></div></li>`;
  if (reloadList) {
    $$(".playlist-card").forEach(node => node.classList.toggle("active", Number(node.dataset.playlist) === id));
  }
}

async function loadCaptureAndPresets() {
  const [sessions, presets] = await Promise.all([api("/api/v1/audio-capture/sessions"), api("/api/v1/sound-settings")]);
  $("#capture-list").innerHTML = sessions.slice(0, 4).map(s => `<div class="mini-item">${escapeHtml(s.session_name)}<small>${s.source_type.toUpperCase()} // ${s.format.toUpperCase()} // ${s.status.toUpperCase()}</small></div>`).join("");
  $("#preset-list").innerHTML = presets.slice(0, 4).map(p => `<div class="mini-item">${escapeHtml(p.name)}<small>BASS ${p.bass_boost} // TREBLE ${p.treble_boost} // GAIN ${p.gain}</small></div>`).join("");
}

async function loadActivity() {
  const events = await api("/api/v1/activity");
  $("#activity-feed").innerHTML = events.length
    ? events.map(e => `<div class="activity-item"><i></i>${escapeHtml(e.message)}<small>${e.timestamp ? new Date(e.timestamp).toLocaleString() : "RECENT EVENT"}</small></div>`).join("")
    : `<div class="empty">ACTIVITY STREAM QUIET. SYSTEM AWAITING INPUT.</div>`;
}

async function refreshAll() {
  await Promise.all([refreshInfo(), loadFiles(), loadPlaylists(), loadCaptureAndPresets(), loadActivity()]);
}

$("#upload-form").addEventListener("submit", async event => {
  event.preventDefault();
  const form = new FormData(event.currentTarget);
  try {
    await api("/api/v1/files/upload", { method: "POST", body: form });
    event.currentTarget.reset();
    toast("AUDIO SIGNAL STORED");
    await refreshAll();
  } catch (error) { toast(error.message, true); }
});

$("#playlist-form").addEventListener("submit", async event => {
  event.preventDefault();
  const name = new FormData(event.currentTarget).get("name");
  try {
    const playlist = await api("/api/v1/playlists", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ name }) });
    event.currentTarget.reset();
    state.activePlaylist = playlist;
    toast("PLAYLIST DECK CREATED");
    await Promise.all([loadPlaylists(playlist.id), refreshInfo(), loadActivity()]);
  } catch (error) { toast(error.message, true); }
});

$("#add-track-form").addEventListener("submit", async event => {
  event.preventDefault();
  if (!state.activePlaylist) return;
  try {
    await api(`/api/v1/playlists/${state.activePlaylist.id}/tracks`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ audio_file_id: Number($("#track-select").value) }) });
    toast("TRACK LOADED TO DECK");
    await loadPlaylists(state.activePlaylist.id);
  } catch (error) { toast(error.message, true); }
});

$("#import-form").addEventListener("submit", async event => {
  event.preventDefault();
  try {
    const playlist = await api("/api/v1/playlists/import", { method: "POST", body: new FormData(event.currentTarget) });
    event.currentTarget.reset();
    toast("PLAYLIST MANIFEST IMPORTED");
    await Promise.all([loadPlaylists(playlist.id), refreshInfo(), loadActivity()]);
  } catch (error) { toast(error.message, true); }
});

$("#capture-form").addEventListener("submit", async event => {
  event.preventDefault();
  const data = Object.fromEntries(new FormData(event.currentTarget));
  try {
    await api("/api/v1/audio-capture/sessions", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ ...data, sample_rate: 44100, channels: 2 }) });
    event.currentTarget.reset(); toast("CAPTURE SESSION PLANNED"); await Promise.all([loadCaptureAndPresets(), loadActivity()]);
  } catch (error) { toast(error.message, true); }
});

$("#sound-form").addEventListener("submit", async event => {
  event.preventDefault();
  const form = new FormData(event.currentTarget);
  const data = Object.fromEntries(form);
  ["bass_boost", "treble_boost", "gain", "crossfade_seconds"].forEach(key => data[key] = Number(data[key]));
  data.compression_enabled = form.has("compression_enabled");
  data.limiter_enabled = form.has("limiter_enabled");
  try {
    await api("/api/v1/sound-settings", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data) });
    event.currentTarget.reset(); toast("SOUND PRESET STORED"); await Promise.all([loadCaptureAndPresets(), loadActivity()]);
  } catch (error) { toast(error.message, true); }
});

document.addEventListener("click", async event => {
  const target = event.target.closest("button");
  if (!target) return;
  try {
    if (target.dataset.playlist) await selectPlaylist(Number(target.dataset.playlist));
    if (target.dataset.download) window.location.href = `/api/v1/files/${target.dataset.download}/download`;
    if (target.dataset.favorite) {
      const file = state.files.find(f => f.id === Number(target.dataset.favorite));
      await api(`/api/v1/files/${file.id}`, { method: "PATCH", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ is_favorite: !file.is_favorite }) });
      await loadFiles();
    }
    if (target.dataset.deleteFile && confirm("Permanently delete this local audio file?")) {
      await api(`/api/v1/files/${target.dataset.deleteFile}`, { method: "DELETE" }); toast("AUDIO SIGNAL DELETED"); await refreshAll();
    }
    if (target.dataset.removeTrack && state.activePlaylist) {
      await api(`/api/v1/playlists/${state.activePlaylist.id}/tracks/${target.dataset.removeTrack}`, { method: "DELETE" }); toast("TRACK EJECTED"); await loadPlaylists(state.activePlaylist.id);
    }
    if (target.dataset.export && state.activePlaylist) window.location.href = `/api/v1/playlists/${state.activePlaylist.id}/export?format=${target.dataset.export}`;
    if (target.id === "share-button" && state.activePlaylist) {
      let token = state.activePlaylist.share_token;
      if (!state.activePlaylist.is_shared) token = (await api(`/api/v1/playlists/${state.activePlaylist.id}/share`, { method: "POST" })).share_token;
      await navigator.clipboard.writeText(`${location.origin}/api/v1/shared/${token}`);
      toast("PUBLIC SHARE LINK COPIED"); await loadPlaylists(state.activePlaylist.id);
    }
    if (target.dataset.tab) {
      $$(".tab").forEach(t => t.classList.toggle("active", t === target));
      $$(".tab-content").forEach(content => content.classList.toggle("active", content.id === `${target.dataset.tab}-tab`));
    }
  } catch (error) { toast(error.message, true); }
});

let searchTimer;
$("#file-search").addEventListener("input", () => { clearTimeout(searchTimer); searchTimer = setTimeout(loadFiles, 250); });
$("#format-filter").addEventListener("change", loadFiles);
$$('input[type="range"]').forEach(input => input.addEventListener("input", () => input.parentElement.querySelector("output").value = input.value));
setInterval(() => $("#clock").textContent = new Date().toLocaleTimeString([], { hour12: false }), 1000);
refreshAll().catch(error => toast(error.message, true));

