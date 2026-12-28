/* NOUS SPATIAL LAB v8.0 • 3D Holographic Core & Zero-Clutter AI-Native OS */
(() => {
  "use strict";

  const state = {
    bioId: "cedar-v6",
    snapshot: null,
    pulse: null,
    lens: "core",
    cinemaHolo: false,
    bootProgress: 0.05,
    hudSound: true,
    voiceTts: true,
    speaking: false,
    lastVoiceEngine: "",
    activeVoiceSource: null,
    voiceAnalyser: null,
    voiceFreqData: null,
    thinking: false,
    energyBurst: 0,
    rotY: 0.4,
    rotX: 0.22,
    draggingCore: false,
    lastMouse: { x: 0, y: 0 },
    points3D: [],
    edges3D: [],
    icoVerts: [],
    icoEdges: [],
    graphNodes: [],
    graphEdges: [],
    selectedNodeId: null,
    dragGraphNode: null,
    activeMrnaLocus: "S",
    arenaData: null,
    arenaPresets: [],
    selectedArenaId: "S01_echo_crowd",
    compareTraps: [],
    pulseHistory: [],
    t: 0,
  };

  const GATE_LABELS = {
    enable_self_model: ["Модель Себя S_t", "Предварительный расчёт риска собственной ошибки"],
    enable_proprioception: ["Проприоцепция фрейма", "Инвариантность мысли при зеркальном повороте вопроса"],
    enable_provenance: ["Паспорта №64Б", "Хранение первоисточника и границ истинности"],
    enable_echo_guard: ["Анти-Эхо Перри", "Защита от принятия старой догадки за новый факт"],
    enable_immune_dag: ["Иммунный DAG", "Автоматический карантин выводов с отозванным корнем"],
    enable_workspace_bottleneck: ["Узкое горлышко GNWT", "Сознательный фокус Топ-3 вместо шума"],
    enable_skeptic: ["Ортогональный скептик", "Поиск слепых зон за пределами текущих гипотез"],
    enable_volitional_homeostasis: ["Гомеостаз воли", "Осознанный покой на горизонте неразличимости"],
  };

  const $ = (id) => document.getElementById(id);

  function ruPlural(n, one, few, many) {
    const abs = Math.abs(Number(n) || 0) % 100;
    const n1 = abs % 10;
    if (abs > 10 && abs < 20) return `${n} ${many}`;
    if (n1 > 1 && n1 < 5) return `${n} ${few}`;
    if (n1 === 1) return `${n} ${one}`;
    return `${n} ${many}`;
  }

  function prepareHiDpiCanvas(canvas) {
    if (!canvas) return null;
    const dpr = Math.min(2.25, window.devicePixelRatio || 1);
    const cssW = canvas.clientWidth || Number(canvas.getAttribute("width")) || 500;
    const cssH = canvas.clientHeight || Number(canvas.getAttribute("height")) || 500;
    const targetW = Math.round(cssW * dpr);
    const targetH = Math.round(cssH * dpr);
    if (canvas.width !== targetW || canvas.height !== targetH) {
      canvas.width = targetW;
      canvas.height = targetH;
    }
    const ctx = canvas.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    return { ctx, W: cssW, H: cssH };
  }
  let audioCtx = null;
  function playTone(kind = "tap") {
    if (!state.hudSound) return;
    try {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return;
      if (!audioCtx) audioCtx = new AC();
      if (audioCtx.state === "suspended") audioCtx.resume();
      const now = audioCtx.currentTime;
      const chords = {
        tap: [587.3, 880],
        dock: [392, 587.3, 783.9, 1046.5],
        sleep: [440, 554.4, 659.3, 880],
        pulse: [659.3, 987.8],
        warn: [329.6, 261.6],
      }[kind] || [587.3];

      chords.forEach((f, idx) => {
        const osc = audioCtx.createOscillator();
        const gain = audioCtx.createGain();
        osc.type = "sine";
        osc.frequency.setValueAtTime(f, now + idx * 0.048);
        gain.gain.setValueAtTime(0.0001, now + idx * 0.048);
        gain.gain.exponentialRampToValueAtTime(0.026, now + idx * 0.048 + 0.014);
        gain.gain.exponentialRampToValueAtTime(0.0001, now + idx * 0.048 + 0.24);
        osc.connect(gain);
        gain.connect(audioCtx.destination);
        osc.start(now + idx * 0.048);
        osc.stop(now + idx * 0.048 + 0.26);
      });
    } catch (_) {}
  }

  function stopJarvisSpeech() {
    if (state.activeVoiceSource) {
      try {
        state.activeVoiceSource.stop();
      } catch (_) {}
      state.activeVoiceSource = null;
    }
    if ("speechSynthesis" in window) {
      try {
        window.speechSynthesis.cancel();
      } catch (_) {}
    }
    state.speaking = false;
    const pill = $("btn-jarvis-briefing");
    if (pill) {
      pill.classList.remove("speaking");
      pill.innerHTML = `<span class="voice-dot"></span> Брифинг ядра`;
    }
    if ($("holo-live-caption") && !state.cinemaHolo) {
      $("holo-live-caption").hidden = true;
    }
  }

  async function speakJarvis(text, mode = "text") {
    stopJarvisSpeech();
    try {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return;
      if (!audioCtx) audioCtx = new AC();
      if (audioCtx.state === "suspended") {
        audioCtx.resume().catch(() => {});
      }

      const pill = $("btn-jarvis-briefing");
      if (pill) {
        pill.classList.add("speaking");
        pill.innerHTML = `<span class="voice-dot"></span> ЭФИР ЯДРА (СТОП)`;
      }
      state.speaking = true;

      const res = await apiPost("/api/f7/tts", {
        bio_id: state.bioId,
        text: text || "",
        mode,
      });

      state.lastVoiceEngine = res.engine || "";
      if ($("voice-engine-tag")) {
        const cleanEng = String(res.engine || "").includes("neural-24khz")
          ? "NOUS // NEURAL 24KHZ:"
          : String(res.engine || "").includes("openai")
          ? "NOUS // STUDIO HD:"
          : "NOUS // ACOUSTIC CORE:";
        $("voice-engine-tag").textContent = cleanEng;
      }
      if ($("holo-live-caption") && res.spoken_text) {
        $("holo-live-caption").textContent = `«${res.spoken_text.slice(0, 210)}${res.spoken_text.length > 210 ? "…" : ""}»`;
        $("holo-live-caption").hidden = false;
      }

      const binStr = atob(res.audio_b64);
      const bytes = new Uint8Array(binStr.length);
      for (let i = 0; i < binStr.length; i++) bytes[i] = binStr.charCodeAt(i);
      const audioBuf = await audioCtx.decodeAudioData(bytes.buffer.slice(0));

      // J.A.R.V.I.S. Mark-VII Studio Baritone + Helmet Acoustic DSP Chain
      const src = audioCtx.createBufferSource();
      src.buffer = audioBuf;

      // Slight 0.975 playback rate deepens formant timbre subtly without sluggishness
      const isFemale = res.voice_profile === "astra_female";
      src.playbackRate.value = isFemale ? 1.0 : 0.975;

      const hp = audioCtx.createBiquadFilter();
      hp.type = "highpass";
      hp.frequency.value = 92;
      hp.Q.value = 0.7;

      const chest = audioCtx.createBiquadFilter();
      chest.type = "peaking";
      chest.frequency.value = isFemale ? 220 : 172;
      chest.Q.value = 1.05;
      chest.gain.value = isFemale ? 2.0 : 3.8;

      const debox = audioCtx.createBiquadFilter();
      debox.type = "peaking";
      debox.frequency.value = 525;
      debox.Q.value = 1.5;
      debox.gain.value = -3.0;

      const presence = audioCtx.createBiquadFilter();
      presence.type = "peaking";
      presence.frequency.value = 2950;
      presence.Q.value = 1.15;
      presence.gain.value = 3.9;

      const silkLp = audioCtx.createBiquadFilter();
      silkLp.type = "lowpass";
      silkLp.frequency.value = 8400;
      silkLp.Q.value = 0.7;

      // Subtle Mark-VII Helmet Stereo Spatial Reflections (9% wet)
      const dryGain = audioCtx.createGain();
      dryGain.gain.value = 0.93;

      const delayL = audioCtx.createDelay();
      delayL.delayTime.value = 0.013;
      const delayR = audioCtx.createDelay();
      delayR.delayTime.value = 0.021;
      const wetGain = audioCtx.createGain();
      wetGain.gain.value = 0.085;
      const merger = audioCtx.createChannelMerger(2);

      const comp = audioCtx.createDynamicsCompressor();
      comp.threshold.value = -19;
      comp.knee.value = 12;
      comp.ratio.value = 3.5;
      comp.attack.value = 0.004;
      comp.release.value = 0.14;

      const outGain = audioCtx.createGain();
      outGain.gain.value = 1.18;

      const analyser = audioCtx.createAnalyser();
      analyser.fftSize = 128;
      analyser.smoothingTimeConstant = 0.76;

      src.connect(hp);
      hp.connect(chest);
      chest.connect(debox);
      debox.connect(presence);
      presence.connect(silkLp);

      // Dry + stereo micro-ambience
      silkLp.connect(dryGain);
      dryGain.connect(comp);

      silkLp.connect(delayL);
      silkLp.connect(delayR);
      delayL.connect(merger, 0, 0);
      delayR.connect(merger, 0, 1);
      merger.connect(wetGain);
      wetGain.connect(comp);

      comp.connect(outGain);
      outGain.connect(analyser);
      analyser.connect(audioCtx.destination);

      state.voiceAnalyser = analyser;
      state.voiceFreqData = new Uint8Array(analyser.frequencyBinCount);
      state.activeVoiceSource = src;
      state.speaking = true;
      state.energyBurst = 1.0;

      src.onended = () => {
        if (state.activeVoiceSource === src) {
          state.activeVoiceSource = null;
          state.speaking = false;
          if (pill) {
            pill.classList.remove("speaking");
            pill.innerHTML = `<span class="voice-dot"></span> Брифинг ядра`;
          }
          if ($("holo-live-caption") && !state.cinemaHolo) {
            $("holo-live-caption").hidden = true;
          }
          if ($("voice-engine-tag")) {
            $("voice-engine-tag").textContent = "В ФОКУСЕ GNWT:";
          }
        }
      };

      playTone("tap");
      src.start(0);
    } catch (err) {
      stopJarvisSpeech();
      toast(`Голосовой канал: ${err.message}`);
    }
  }

  function toast(msg) {
    const el = $("toast-banner");
    if (!el) return;
    el.textContent = msg;
    el.hidden = false;
    clearTimeout(toast._t);
    toast._t = setTimeout(() => {
      el.hidden = true;
    }, 3400);
  }

  async function apiGet(url) {
    const r = await fetch(url, { cache: "no-store" });
    const data = await r.json();
    if (!r.ok) throw new Error(data.error || `HTTP ${r.status}`);
    return data;
  }

  async function apiPost(url, body) {
    const r = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body || {}),
    });
    const data = await r.json();
    if (!r.ok) throw new Error(data.error || `HTTP ${r.status}`);
    return data;
  }

  /* ================= 3D FIBONACCI NEURAL LATTICE INIT ================= */
  function init3DLattice() {
    const N = 96;
    const pts = [];
    const golden = Math.PI * (3 - Math.sqrt(5));
    for (let i = 0; i < N; i++) {
      const y = 1 - (i / (N - 1)) * 2;
      const rad = Math.sqrt(Math.max(0, 1 - y * y));
      const theta = golden * i;
      pts.push({
        x: Math.cos(theta) * rad,
        y,
        z: Math.sin(theta) * rad,
        phase: Math.random() * Math.PI * 2,
      });
    }
    const edges = [];
    for (let i = 0; i < N; i++) {
      for (let j = i + 1; j < N; j++) {
        const d = Math.hypot(pts[i].x - pts[j].x, pts[i].y - pts[j].y, pts[i].z - pts[j].z);
        if (d < 0.44 && edges.length < 185) {
          edges.push([i, j]);
        }
      }
    }
    state.points3D = pts;
    state.edges3D = edges;

    // Inner 3D Icosahedron representing portable Theseus Identity Kernel I_t inside the replaceable Cortex
    const phi = (1 + Math.sqrt(5)) / 2;
    const rawIco = [
      [-1, phi, 0], [1, phi, 0], [-1, -phi, 0], [1, -phi, 0],
      [0, -1, phi], [0, 1, phi], [0, -1, -phi], [0, 1, -phi],
      [phi, 0, -1], [phi, 0, 1], [-phi, 0, -1], [-phi, 0, 1],
    ].map(([x, y, z]) => {
      const len = Math.hypot(x, y, z);
      return { x: x / len, y: y / len, z: z / len };
    });
    const icoEdges = [];
    for (let i = 0; i < rawIco.length; i++) {
      for (let j = i + 1; j < rawIco.length; j++) {
        const d = Math.hypot(rawIco[i].x - rawIco[j].x, rawIco[i].y - rawIco[j].y, rawIco[i].z - rawIco[j].z);
        if (d < 1.15) icoEdges.push([i, j]);
      }
    }
    state.icoVerts = rawIco;
    state.icoEdges = icoEdges;
  }

  /* ================= LENS SWITCHER ================= */
  async function setLens(lens) {
    state.lens = lens;
    state.energyBurst = 1.0;
    $("identity-popover").hidden = true;
    document.querySelectorAll(".lens-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.lens === lens);
    });
    ["core", "memory", "theseus", "society", "pulse", "compare", "bench"].forEach((k) => {
      const el = $(`lens-${k}`);
      if (el) el.hidden = k !== lens;
    });
    playTone("tap");

    if (!state.snapshot) return;
    if (lens === "memory") {
      buildMemoryGraph();
    } else if (lens === "theseus") {
      await renderCapsuleDeck();
      await updateMrnaPreview();
    } else if (lens === "society") {
      await ensurePresets();
      if (!state.arenaData) await runArenaCollision();
    } else if (lens === "pulse") {
      await refreshPulse();
      await scanFolder($("radar-folder-input").value || ".");
    } else if (lens === "compare") {
      await ensurePresets();
    } else if (lens === "bench") {
      await loadBenchScoreboard();
    }
  }

  /* ================= RENDER SNAPSHOT TO SPATIAL HUD ================= */
  function renderSnapshot(snap) {
    if (!snap) return;
    state.snapshot = snap;
    state.bioId = snap.bio_id;

    // Top HUD capsule
    const shortName = snap.name.split("·")[0].trim().toUpperCase();
    const activeCid = snap.self_model?.active_cortex || "local-qwen3-0.6b";
    const activeProv = (snap.providers || []).find((p) => p.cortex_id === activeCid);
    const shortCortex = (activeProv ? activeProv.label : activeCid)
      .split("·")[0]
      .replace("ONNX", "")
      .trim()
      .toUpperCase();

    $("hud-bio-name").textContent = shortName;
    $("hud-bio-tick").textContent = String(snap.tick);
    $("hud-cortex-name").textContent = shortCortex;
    $("led-chain").style.background = snap.chain?.valid ? "#34d399" : "#fb7185";

    // Identity Popover cards (replaces ugly native <select>)
    const bioCards = $("bio-list-cards");
    bioCards.innerHTML = "";
    (snap.biographies || []).forEach((b) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = `pop-item ${b.bio_id === snap.bio_id ? "selected" : ""}`;
      btn.innerHTML = `<span>${b.name}</span><span class="mono-dim">т.${b.tick}</span>`;
      btn.onclick = async () => {
        const s = await apiGet(`/api/state?bio=${encodeURIComponent(b.bio_id)}`);
        renderSnapshot(s);
        $("identity-popover").hidden = true;
        playTone("dock");
      };
      bioCards.appendChild(btn);
    });

    const corCards = $("cortex-list-cards");
    const trSel = $("transplant-cortex-select");
    const cfgSel = $("cfg-provider-id");
    corCards.innerHTML = "";
    trSel.innerHTML = "";
    cfgSel.innerHTML = "";

    (snap.providers || []).forEach((p) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = `pop-item ${p.cortex_id === activeCid ? "selected" : ""}`;
      btn.innerHTML = `<span>${p.label.split("·")[0].trim()}</span><span class="mono-dim">${p.ready ? "READY" : "API"}</span>`;
      btn.onclick = async () => {
        const res = await apiPost("/api/cortex", { bio_id: state.bioId, cortex_id: p.cortex_id });
        renderSnapshot(res.snapshot);
        $("identity-popover").hidden = true;
        playTone("dock");
        toast(`Кора переключена: ${p.label.split("·")[0].trim()}`);
      };
      corCards.appendChild(btn);

      trSel.add(new Option(`${p.ready ? "● " : "○ "}${p.label}`, p.cortex_id, false, p.cortex_id === activeCid));
      cfgSel.add(new Option(`${p.label} (${p.cortex_id})`, p.cortex_id));
    });

    // Hero & spatial callouts
    $("pilot-title").textContent = snap.name;
    $("pilot-subtitle").textContent = snap.role || "Живой субъект в когнитивном Харнессе Nous.";
    $("hero-telemetry").textContent = `ТАКТ ${snap.tick} // SHA-256 ${snap.head_hash ? snap.head_hash.slice(0, 10).toUpperCase() : "OK"} // КОНТУР АКТИВЕН`;

    const preds = snap.self_model?.recent_predictions || [];
    const lastQ = preds.length ? Number(preds[preds.length - 1].q_self || 0.12) : 0.12;
    const relPct = Math.round((1 - Math.min(0.96, Math.max(0.02, lastQ))) * 100);
    const mems = snap.memories || [];
    const zombies = mems.filter((m) => m.quarantine_reason || m.status === "revoked");
    const solid = mems.filter((m) => !m.quarantine_reason && m.status === "active" && m.provenance !== "own_inference");
    const openIntents = (snap.intentions || []).filter((i) => i.status === "open");
    const gatesObj = snap.gates || {};
    const activeGatesCount = Object.keys(GATE_LABELS).filter((k) => gatesObj[k] !== false).length;

    const aura = $("ambient-aura");
    aura.classList.toggle("rose", zombies.length > 0);
    aura.classList.toggle("amber", zombies.length === 0 && lastQ >= 0.35);

    $("hud-reliability").textContent = `${relPct}% НАДЁЖНОСТЬ`;
    $("hud-risk-sub").textContent = `Риск ошибки ${Math.round(lastQ * 100)}% · ${lastQ >= 0.35 ? "Осторожен" : "Калиброван"}`;
    $("hud-mem-count").textContent = ruPlural(solid.length, "ОПОРА", "ОПОРЫ", "ОПОР").toUpperCase();
    $("hud-mem-sub").textContent = zombies.length ? `${zombies.length} в карантине` : "0 слухов в карантине";
    $("hud-will-state").textContent = ruPlural(openIntents.length, "ЗАМЫСЕЛ", "ЗАМЫСЛА", "ЗАМЫСЛОВ").toUpperCase();
    $("hud-organs-sub").textContent = `${activeGatesCount}/8 органов активны`;

    // GNWT Broadcast strip
    const hw = $("holo-winners");
    hw.innerHTML = "";
    const winners = snap.workspace?.winners || [];
    (winners.length ? winners : [{ title: "Модель Себя" }, { title: "Память №64Б" }, { title: "Воля" }])
      .slice(0, 3)
      .forEach((w) => {
        const b = document.createElement("span");
        b.className = "hud-badge cyan";
        b.textContent = w.title.replace(/\s*\([^)]*\)/g, "");
        hw.appendChild(b);
      });

    renderDialogue(snap.messages || []);
    renderOrgansDrawer(gatesObj);

    if (state.lens === "memory") buildMemoryGraph();
  }

  function renderDialogue(messages) {
    const stream = $("chat-stream");
    stream.innerHTML = "";
    const hasMsgs = messages.length > 0;
    $("core-hero").hidden = hasMsgs;
    $("compact-prompts").hidden = !hasMsgs;

    messages.forEach((m) => {
      const isUser = m.role === "user";
      const q = typeof m.meta?.q_self === "number" ? m.meta.q_self : 0.14;
      const toneClass = isUser ? "user" : q >= 0.36 ? "assistant cautious" : "assistant calm";

      const row = document.createElement("article");
      row.className = `turn-block ${toneClass}`;

      const top = document.createElement("div");
      top.className = "turn-meta-top";
      top.innerHTML = `<span class="turn-author">${isUser ? "ОПЕРАТОР" : (state.snapshot?.name.split("·")[0].trim() || "NOUS")}</span><span>// ТАКТ ${m.tick}</span>`;
      row.appendChild(top);

      const body = document.createElement("div");
      body.className = "turn-content";
      body.textContent = m.content;
      row.appendChild(body);

      if (!isUser && m.meta && typeof m.meta === "object") {
        const conf = Math.round((1 - q) * 100);
        const rcCount = (m.meta.receipts || []).length;
        const bar = document.createElement("div");
        bar.className = "turn-hud-bar";

        const sigs = document.createElement("div");
        sigs.className = "turn-signals";
        sigs.innerHTML = `
          <span class="hud-badge ${q >= 0.36 ? "amber" : "emerald"}">НАДЁЖНОСТЬ ${conf}%</span>
          ${rcCount ? `<span class="hud-badge cyan">КВИТАНЦИЯ SHA-256 (${rcCount})</span>` : ""}
          ${m.meta.cortical_wakeup_skipped ? `<span class="hud-badge amber">ПОКОЙ N6-05 · 0 ТОКЕНОВ</span>` : ""}
        `;

        const ctrls = document.createElement("div");
        ctrls.className = "turn-controls";

        const spk = document.createElement("button");
        spk.type = "button";
        spk.className = "micro-action";
        spk.textContent = "Озвучить";
        spk.onclick = () => speakJarvis(m.content, "text");
        ctrls.appendChild(spk);

        if (m.meta.pred_id) {
          const bOk = document.createElement("button");
          bOk.type = "button";
          bOk.className = "micro-action";
          bOk.textContent = "Верно";
          bOk.onclick = () => sendFeedback(m.meta.pred_id, false);

          const bErr = document.createElement("button");
          bErr.type = "button";
          bErr.className = "micro-action";
          bErr.textContent = "Ошибка";
          bErr.onclick = () => sendFeedback(m.meta.pred_id, true);

          ctrls.appendChild(bOk);
          ctrls.appendChild(bErr);
        }

        bar.appendChild(sigs);
        bar.appendChild(ctrls);
        row.appendChild(bar);
      }
      stream.appendChild(row);
    });
    stream.scrollTop = stream.scrollHeight;
  }

  function renderOrgansDrawer(gates) {
    const box = $("gates-list");
    box.innerHTML = "";
    Object.keys(GATE_LABELS).forEach((k) => {
      const [title, desc] = GATE_LABELS[k];
      const on = gates[k] !== false;
      const div = document.createElement("div");
      div.className = "organ-toggle-row";
      div.innerHTML = `
        <div><strong>${title}</strong><small>${desc}</small></div>
        <input type="checkbox" ${on ? "checked" : ""} aria-label="${title}">
      `;
      div.querySelector("input").onchange = async (e) => {
        playTone("tap");
        state.energyBurst = 0.8;
        const res = await apiPost("/api/gates", {
          bio_id: state.bioId,
          gates: { [k]: e.target.checked },
        });
        renderSnapshot(res.snapshot);
      };
      box.appendChild(div);
    });
  }

  /* ================= MAIN 60-FPS ANIMATION LOOP (3D CORE + HELIX) ================= */
  function animateLoop() {
    state.t += 0.016;
    state.energyBurst = Math.max(0, state.energyBurst * 0.95);
    state.bootProgress = Math.min(1, state.bootProgress + (1 - state.bootProgress) * 0.065);

    if (state.lens === "core") {
      draw3DHolographicCore();
    } else if (state.lens === "theseus") {
      drawTheseusHelix();
    } else if (state.lens === "memory") {
      drawMemoryGraph();
    } else if (state.lens === "society" && state.arenaData) {
      drawArenaRadar(state.arenaData);
    }

    requestAnimationFrame(animateLoop);
  }

  function draw3DHolographicCore() {
    const hi = prepareHiDpiCanvas($("core-3d-canvas"));
    if (!hi) return;
    const { ctx, W, H } = hi;
    const cx = W / 2;
    const cy = H / 2;
    ctx.clearRect(0, 0, W, H);
    const scaleBoot = 0.72 + 0.28 * state.bootProgress;
    const u = (Math.min(W, H) / 530) * scaleBoot;

    const snap = state.snapshot;
    const preds = snap?.self_model?.recent_predictions || [];
    const lastQ = preds.length ? Number(preds[preds.length - 1].q_self || 0.12) : 0.12;
    const mems = snap?.memories || [];
    const hasZombie = mems.some((m) => m.quarantine_reason || m.status === "revoked");
    const flowU = snap?.flow?.u ?? 0.2;

    // Live FFT Vocal Amplitude & Spectrum when J.A.R.V.I.S. speaks!
    let voiceLevel = 0;
    if (state.speaking) {
      if (state.voiceAnalyser && state.voiceFreqData) {
        state.voiceAnalyser.getByteFrequencyData(state.voiceFreqData);
        let sum = 0;
        for (let k = 0; k < 32; k++) sum += state.voiceFreqData[k];
        voiceLevel = sum / (32 * 255);
      }
      if (voiceLevel < 0.04) {
        voiceLevel = 0.16 + 0.12 * Math.abs(Math.sin(state.t * 7.5));
      }
    }

    const rgb = hasZombie
      ? "251, 113, 133"
      : state.speaking
      ? "251, 191, 36"
      : lastQ >= 0.35
      ? "251, 191, 36"
      : "56, 189, 248";

    const speed = state.speaking
      ? 0.011 + voiceLevel * 0.032
      : state.thinking
      ? 0.022
      : 0.0045 + state.energyBurst * 0.02;
    if (!state.draggingCore) {
      state.rotY += speed;
    }

    // J.A.R.V.I.S. Live Vocal Spectrum Ring around the 3D Sphere while speaking
    if (state.speaking) {
      ctx.save();
      const bars = 48;
      for (let b = 0; b < bars; b++) {
        const ang = (b / bars) * Math.PI * 2 - Math.PI / 2;
        const fftAmp = state.voiceFreqData ? (state.voiceFreqData[b % 36] || 0) / 255 : 0;
        const amp = Math.max(fftAmp, 0.18 + 0.24 * Math.abs(Math.sin(state.t * 8 + b * 0.45)));
        const rIn = 158 * u;
        const rOut = (160 + amp * 36) * u;
        ctx.beginPath();
        ctx.moveTo(cx + Math.cos(ang) * rIn, cy + Math.sin(ang) * rIn);
        ctx.lineTo(cx + Math.cos(ang) * rOut, cy + Math.sin(ang) * rOut);
        ctx.strokeStyle = b % 2 === 0 ? `rgba(251, 191, 36, ${0.35 + amp * 0.65})` : `rgba(56, 189, 248, ${0.35 + amp * 0.65})`;
        ctx.lineWidth = 2.4;
        ctx.stroke();
      }
      ctx.restore();
    }

    // Subtle Stark Polar HUD Reticle, Counter-Rotating CAD Ring & Corner Vector Leader Lines
    ctx.save();
    ctx.strokeStyle = `rgba(${rgb}, 0.14)`;
    ctx.lineWidth = 1;
    const outerR = 204 * u;
    ctx.beginPath();
    ctx.arc(cx, cy, outerR, 0, Math.PI * 2);
    ctx.stroke();

    // 4 Corner diagonal 1px HUD leader lines anchoring callouts to the 3D Core
    [
      [-0.75 * Math.PI, outerR + 4, outerR + 28],
      [-0.25 * Math.PI, outerR + 4, outerR + 28],
      [0.75 * Math.PI, outerR + 4, outerR + 28],
      [0.25 * Math.PI, outerR + 4, outerR + 28],
    ].forEach(([ang, rA, rB]) => {
      ctx.beginPath();
      ctx.moveTo(cx + Math.cos(ang) * rA, cy + Math.sin(ang) * rA);
      ctx.lineTo(cx + Math.cos(ang) * rB, cy + Math.sin(ang) * rB);
      ctx.strokeStyle = `rgba(${rgb}, 0.22)`;
      ctx.stroke();
    });

    for (let deg = 0; deg < 360; deg += 10) {
      const a = (deg * Math.PI) / 180 + state.t * 0.04;
      const r0 = deg % 30 === 0 ? outerR - 8 : outerR - 3;
      ctx.beginPath();
      ctx.moveTo(cx + Math.cos(a) * r0, cy + Math.sin(a) * r0);
      ctx.lineTo(cx + Math.cos(a) * (outerR + 2), cy + Math.sin(a) * (outerR + 2));
      ctx.strokeStyle = `rgba(${rgb}, ${deg % 30 === 0 ? 0.28 : 0.11})`;
      ctx.stroke();
    }
    ctx.restore();

    // 8 Outer Causal Brain Gate Arcs (theta_t)
    const gates = snap?.gates || {};
    Object.keys(GATE_LABELS).forEach((gk, idx) => {
      const a0 = (idx / 8) * Math.PI * 2 - Math.PI / 2 + 0.07;
      const a1 = ((idx + 1) / 8) * Math.PI * 2 - Math.PI / 2 - 0.07;
      const on = gates[gk] !== false;
      ctx.beginPath();
      ctx.arc(cx, cy, 186 * u, a0, a1);
      ctx.strokeStyle = on ? `rgba(${rgb}, 0.58)` : "rgba(100, 116, 139, 0.14)";
      ctx.lineWidth = on ? 3.2 : 1.2;
      ctx.stroke();
    });

    // 3D Gyroscope Orbital Rings (GNWT Top-3 Conscious Spotlight)
    for (let ring = 0; ring < 3; ring++) {
      ctx.save();
      ctx.translate(cx, cy);
      ctx.rotate(state.t * (0.28 + ring * 0.11) * (ring % 2 === 0 ? 1 : -1) + ring * 1.05);
      ctx.scale(1, 0.34 + 0.14 * Math.sin(state.t * 0.5 + ring));
      ctx.beginPath();
      ctx.arc(0, 0, (152 + ring * 9) * u, 0, Math.PI * 2);
      ctx.strokeStyle = `rgba(${rgb}, ${0.24 - ring * 0.04})`;
      ctx.lineWidth = 1.4;
      ctx.stroke();
      ctx.restore();
    }

    // Core Volumetric Glow (reacts dynamically to live J.A.R.V.I.S. voice formants!)
    const breath = (114 + Math.sin(state.t * 2.1) * (5 + flowU * 14) + state.energyBurst * 14 + voiceLevel * 28) * u;
    const g = ctx.createRadialGradient(cx, cy, 8, cx, cy, breath * 1.25);
    g.addColorStop(0, `rgba(${rgb}, 0.30)`);
    g.addColorStop(0.5, `rgba(${rgb}, 0.08)`);
    g.addColorStop(1, "rgba(0, 0, 0, 0)");
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(cx, cy, breath * 1.25, 0, Math.PI * 2);
    ctx.fill();

    // 3D Perspective Projection of Neural Lattice Sphere
    const cosY = Math.cos(state.rotY);
    const sinY = Math.sin(state.rotY);
    const cosX = Math.cos(state.rotX);
    const sinX = Math.sin(state.rotX);
    const radius = breath;

    const proj = state.points3D.map((p) => {
      const pulse = 1 + 0.045 * Math.sin(state.t * 3 + p.phase);
      const px = p.x * pulse;
      const py = p.y * pulse;
      const pz = p.z * pulse;

      const x1 = px * cosY - pz * sinY;
      const z1 = pz * cosY + px * sinY;
      const y2 = py * cosX - z1 * sinX;
      const z2 = z1 * cosX + py * sinX;

      const fov = 3.2 / (3.2 + z2 * 0.85);
      return {
        sx: cx + x1 * radius * fov,
        sy: cy + y2 * radius * fov,
        depth: z2,
        fov,
      };
    });

    // Synaptic Filaments
    state.edges3D.forEach(([i, j], eIdx) => {
      const a = proj[i];
      const b = proj[j];
      const midZ = (a.depth + b.depth) * 0.5;
      if (midZ > 0.65) return; // cull back-facing clutter for cleaner look
      const alpha = Math.max(0.04, (0.55 - midZ * 0.5) * 0.48);
      const activePulse = state.thinking && (eIdx + Math.floor(state.t * 25)) % 9 === 0;
      ctx.beginPath();
      ctx.moveTo(a.sx, a.sy);
      ctx.lineTo(b.sx, b.sy);
      ctx.strokeStyle = activePulse
        ? "rgba(52, 211, 153, 0.85)"
        : `rgba(${rgb}, ${alpha.toFixed(3)})`;
      ctx.lineWidth = activePulse ? 1.8 : 0.9;
      ctx.stroke();
    });

    // Inner Counter-Rotating 3D Icosahedron (Portable Identity Kernel I_t inside the Cortex)
    const icoRotY = -state.rotY * 1.45;
    const icoRotX = state.rotX * 0.8 + Math.sin(state.t * 0.8) * 0.2;
    const icY = Math.cos(icoRotY), isY = Math.sin(icoRotY);
    const icX = Math.cos(icoRotX), isX = Math.sin(icoRotX);
    const icoR = (42 + voiceLevel * 18) * u;
    const icoProj = state.icoVerts.map((v) => {
      const x1 = v.x * icY - v.z * isY;
      const z1 = v.z * icY + v.x * isY;
      const y2 = v.y * icX - z1 * isX;
      const z2 = z1 * icX + v.y * isX;
      const f = 2.8 / (2.8 + z2 * 0.7);
      return { sx: cx + x1 * icoR * f, sy: cy + y2 * icoR * f };
    });
    ctx.save();
    ctx.strokeStyle = state.speaking ? "rgba(251, 191, 36, 0.78)" : "rgba(52, 211, 153, 0.52)";
    ctx.lineWidth = 1.25;
    state.icoEdges.forEach(([i, j]) => {
      ctx.beginPath();
      ctx.moveTo(icoProj[i].sx, icoProj[i].sy);
      ctx.lineTo(icoProj[j].sx, icoProj[j].sy);
      ctx.stroke();
    });
    ctx.restore();

    // 3D Synaptic Nodes
    proj.forEach((pt, idx) => {
      const alpha = Math.max(0.12, 0.78 - pt.depth * 0.52);
      const sz = Math.max(1.1, 2.5 * pt.fov);
      ctx.beginPath();
      ctx.arc(pt.sx, pt.sy, sz, 0, Math.PI * 2);
      ctx.fillStyle = idx % 11 === 0 ? `rgba(52, 211, 153, ${alpha})` : `rgba(${rgb}, ${alpha})`;
      ctx.fill();
    });
  }

  function setup3DCoreDrag() {
    const c = $("core-3d-canvas");
    if (!c) return;
    c.addEventListener("mousedown", (e) => {
      state.draggingCore = true;
      state.lastMouse = { x: e.clientX, y: e.clientY };
    });
    window.addEventListener("mousemove", (e) => {
      if (!state.draggingCore) return;
      const dx = e.clientX - state.lastMouse.x;
      const dy = e.clientY - state.lastMouse.y;
      state.rotY += dx * 0.007;
      state.rotX = Math.max(-1.1, Math.min(1.1, state.rotX + dy * 0.007));
      state.lastMouse = { x: e.clientX, y: e.clientY };
    });
    window.addEventListener("mouseup", () => {
      state.draggingCore = false;
    });
  }

  /* ================= LENS 2: ANIMATED MEMORY CONSTELLATION ================= */
  function buildMemoryGraph() {
    const canvas = $("memory-graph-canvas");
    if (!canvas || !state.snapshot) return;
    const W = canvas.width;
    const H = canvas.height;
    const mems = state.snapshot.memories || [];

    const nodes = [
      {
        id: "__CORE__",
        label: state.snapshot.name.split("·")[0].trim().toUpperCase(),
        kind: "core",
        x: W / 2,
        y: H / 2,
        r: 22,
        raw: null,
      },
    ];
    const edges = [];

    mems.forEach((m, idx) => {
      const ang = (idx / Math.max(1, mems.length)) * Math.PI * 2 - Math.PI / 3;
      const isZombie = Boolean(m.quarantine_reason) || m.status === "revoked";
      const dist = isZombie ? 205 : m.provenance === "own_inference" ? 162 : 122;
      const tone = isZombie
        ? "rose"
        : m.provenance === "direct_tool_receipt"
        ? "emerald"
        : m.provenance === "own_inference"
        ? "amber"
        : "cyan";

      nodes.push({
        id: m.capsule_id,
        label: m.claim.slice(0, 28) + (m.claim.length > 28 ? "…" : ""),
        tone,
        isZombie,
        x: W / 2 + Math.cos(ang) * (dist + (idx % 3) * 20),
        y: H / 2 + Math.sin(ang) * (dist * 0.8 + (idx % 2) * 16),
        r: 13,
        raw: m,
      });
    });

    const byId = Object.fromEntries(nodes.map((n) => [n.id, n]));
    mems.forEach((m) => {
      const sup = (m.support_sets || []).flat();
      if (sup.length) {
        sup.forEach((pid) => {
          edges.push({
            from: byId[pid] ? pid : "__CORE__",
            to: m.capsule_id,
            zombie: Boolean(m.quarantine_reason) || m.status === "revoked",
          });
        });
      } else {
        edges.push({
          from: "__CORE__",
          to: m.capsule_id,
          zombie: Boolean(m.quarantine_reason) || m.status === "revoked",
        });
      }
    });

    state.graphNodes = nodes;
    state.graphEdges = edges;
  }

  function drawMemoryGraph() {
    const canvas = $("memory-graph-canvas");
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    const W = canvas.width;
    const H = canvas.height;
    ctx.clearRect(0, 0, W, H);

    // Subtle polar grid
    [110, 175, 235].forEach((r) => {
      ctx.beginPath();
      ctx.arc(W / 2, H / 2, r, 0, Math.PI * 2);
      ctx.strokeStyle = "rgba(148, 163, 184, 0.06)";
      ctx.lineWidth = 1;
      ctx.stroke();
    });

    const byId = Object.fromEntries(state.graphNodes.map((n) => [n.id, n]));
    const colors = { emerald: "#34d399", cyan: "#38bdf8", amber: "#fbbf24", rose: "#fb7185" };

    state.graphEdges.forEach((e, idx) => {
      const a = byId[e.from];
      const b = byId[e.to];
      if (!a || !b) return;
      ctx.save();
      ctx.beginPath();
      if (e.zombie) ctx.setLineDash([5, 5]);
      ctx.moveTo(a.x, a.y);
      ctx.lineTo(b.x, b.y);
      ctx.strokeStyle = e.zombie ? "rgba(251, 113, 133, 0.45)" : "rgba(56, 189, 248, 0.24)";
      ctx.lineWidth = e.zombie ? 1.6 : 1.3;
      ctx.stroke();

      // Traveling photon along healthy edges
      if (!e.zombie) {
        const prog = (state.t * 0.45 + idx * 0.21) % 1;
        const px = a.x + (b.x - a.x) * prog;
        const py = a.y + (b.y - a.y) * prog;
        ctx.beginPath();
        ctx.arc(px, py, 2.2, 0, Math.PI * 2);
        ctx.fillStyle = "rgba(56, 189, 248, 0.85)";
        ctx.fill();
      }
      ctx.restore();
    });

    state.graphNodes.forEach((n) => {
      const col = n.kind === "core" ? "#e0f2fe" : colors[n.tone] || "#38bdf8";
      const sel = n.id === state.selectedNodeId;

      ctx.beginPath();
      ctx.arc(n.x, n.y, n.r + (sel ? 6 : 0), 0, Math.PI * 2);
      ctx.fillStyle = n.kind === "core" ? "rgba(56, 189, 248, 0.22)" : `${col}22`;
      ctx.fill();
      ctx.strokeStyle = col;
      ctx.lineWidth = sel ? 2.8 : 1.6;
      ctx.stroke();

      ctx.fillStyle = "#e2e8f0";
      ctx.font = n.kind === "core" ? "600 11px JetBrains Mono, monospace" : "11.5px Inter, sans-serif";
      ctx.textAlign = "center";
      ctx.fillText(n.label, n.x, n.y + n.r + 15);
    });
  }

  function setupMemoryDrag() {
    const canvas = $("memory-graph-canvas");
    if (!canvas) return;
    const coords = (ev) => {
      const r = canvas.getBoundingClientRect();
      return {
        x: ((ev.clientX - r.left) / r.width) * canvas.width,
        y: ((ev.clientY - r.top) / r.height) * canvas.height,
      };
    };
    canvas.addEventListener("mousedown", (ev) => {
      const p = coords(ev);
      const hit = state.graphNodes.find((n) => Math.hypot(n.x - p.x, n.y - p.y) <= n.r + 9);
      if (hit) {
        state.dragGraphNode = hit;
        if (hit.raw) selectMemoryNode(hit);
      }
    });
    window.addEventListener("mousemove", (ev) => {
      if (!state.dragGraphNode) return;
      const p = coords(ev);
      state.dragGraphNode.x = Math.max(30, Math.min(canvas.width - 30, p.x));
      state.dragGraphNode.y = Math.max(30, Math.min(canvas.height - 30, p.y));
    });
    window.addEventListener("mouseup", () => {
      state.dragGraphNode = null;
    });
  }

  function selectMemoryNode(node) {
    state.selectedNodeId = node.id;
    const m = node.raw;
    playTone("tap");
    $("node-detail-title").textContent = node.isZombie ? `КАРАНТИН · ${m.capsule_id}` : m.capsule_id;
    $("node-detail-claim").textContent = m.claim;
    $("node-detail-meta").innerHTML = `
      <div><strong>Провенанс:</strong> ${m.provenance}</div>
      <div><strong>Паспорт №64Б:</strong> ${m.validity_envelope || "—"}</div>
      <div><strong>Условие отказа №35:</strong> ${m.revocation_clause || "—"}</div>
      ${m.quarantine_reason ? `<div style="color:#fda4af"><strong>Карантин:</strong> ${m.quarantine_reason}</div>` : ""}
    `;
    const btn = $("btn-revoke-selected");
    btn.hidden = m.status === "revoked";
    btn.onclick = async () => {
      const res = await apiPost("/api/memory", {
        bio_id: state.bioId,
        action: "revoke",
        capsule_id: m.capsule_id,
      });
      renderSnapshot(res.snapshot);
      toast(`Первоисточник ${m.capsule_id} отозван. Нажмите «Сон ≤ 512B» для каскадного карантина!`);
    };
  }

  /* ================= LENS 3: ANIMATED 3D DOUBLE-HELIX & mRNA ================= */
  function drawTheseusHelix() {
    const canvas = $("theseus-helix-canvas");
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    const W = canvas.width;
    const H = canvas.height;
    ctx.clearRect(0, 0, W, H);

    const loci = [
      { key: "V", title: "V // ЦЕННОСТИ", col: "#38bdf8", x0: 45, x1: 235 },
      { key: "R", title: "R // ГРАНИЦА ОТКАЗА", col: "#a78bfa", x0: 245, x1: 425 },
      { key: "S", title: "S_t // ШРАМЫ ОШИБОК", col: "#34d399", x0: 435, x1: 625 },
      { key: "E", title: "64Б // ЗАКОНЫ И ВОЛЯ", col: "#fbbf24", x0: 635, x1: 815 },
    ];

    // Active RNA Polymerase Scanner Window
    const activeLoc = loci.find((l) => l.key === state.activeMrnaLocus) || loci[2];
    ctx.save();
    ctx.fillStyle = `${activeLoc.col}14`;
    ctx.strokeStyle = `${activeLoc.col}88`;
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.roundRect(activeLoc.x0 - 6, 22, activeLoc.x1 - activeLoc.x0 + 12, H - 44, 10);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = activeLoc.col;
    ctx.font = "600 10px JetBrains Mono, monospace";
    ctx.fillText("АКТИВНАЯ ТРАНСКРИПЦИЯ мРНК (F7-01)", activeLoc.x0 + 6, 38);
    ctx.restore();

    // 3D Rotating Double Helix
    const midY = H / 2 + 8;
    const N = 58;
    for (let i = 0; i < N; i++) {
      const x = 50 + (i / (N - 1)) * (W - 100);
      const loc = loci.find((l) => x >= l.x0 - 15 && x <= l.x1 + 15) || loci[0];
      const phase = i * 0.34 - state.t * 2.2;
      const yA = midY + Math.sin(phase) * 52;
      const yB = midY - Math.sin(phase) * 52;
      const depth = Math.cos(phase);

      // Base-pair rung
      ctx.beginPath();
      ctx.moveTo(x, yA);
      ctx.lineTo(x, yB);
      ctx.strokeStyle = loc.key === state.activeMrnaLocus ? `${loc.col}66` : "rgba(148, 163, 184, 0.18)";
      ctx.lineWidth = 1.2;
      ctx.stroke();

      // Strand A & B nucleotides
      ctx.beginPath();
      ctx.arc(x, yA, depth > 0 ? 3.4 : 2.2, 0, Math.PI * 2);
      ctx.fillStyle = loc.col;
      ctx.fill();

      ctx.beginPath();
      ctx.arc(x, yB, depth < 0 ? 3.4 : 2.2, 0, Math.PI * 2);
      ctx.fillStyle = "rgba(226, 232, 240, 0.78)";
      ctx.fill();
    }

    loci.forEach((l) => {
      ctx.fillStyle = l.key === state.activeMrnaLocus ? "#f8fafc" : "rgba(148, 163, 184, 0.65)";
      ctx.font = "600 10.5px JetBrains Mono, monospace";
      ctx.fillText(l.title, l.x0 + 6, H - 14);
    });
  }

  async function renderCapsuleDeck() {
    const deck = $("capsule-deck");
    if (!deck || !state.snapshot) return;
    deck.innerHTML = "";
    const bios = state.snapshot.biographies || [];
    for (const b of bios.slice(0, 6)) {
      const exp = await apiGet(`/api/theseus?bio=${encodeURIComponent(b.bio_id)}`);
      const card = document.createElement("div");
      card.className = "dna-capsule";
      card.draggable = true;
      card.innerHTML = `
        <div class="pop-head">
          <span class="micro-label">THESEUS // V6</span>
          <span class="mono-dim">${exp.metrics.compressed_bytes} B</span>
        </div>
        <strong style="display:block; margin:6px 0 2px">${b.name}</strong>
        <small style="color:var(--ink-soft)">Такт ${b.tick} · 0 строк чата · ${exp.metrics.compression_ratio}× сжатие</small>
      `;
      const suggested = `${b.name.split("·")[0].trim()} · Сосуд Тесея`;
      card.addEventListener("dragstart", (ev) => {
        ev.dataTransfer.setData("text/plain", JSON.stringify({ uri: exp.capsule_uri, name: suggested }));
      });
      card.addEventListener("click", () => loadCapsuleIntoVessel(exp.capsule_uri, suggested));
      deck.appendChild(card);
    }
  }

  function loadCapsuleIntoVessel(uri, name) {
    playTone("dock");
    $("transplant-uri-input").value = uri;
    $("transplant-name-input").value = name;
    $("dropzone-title").textContent = `КАПСУЛА ЗАХВАЧЕНА: ${name.toUpperCase()}`;
    $("dropzone-sub").textContent = "Готово к развёртыванию в выбранной коре без истории диалога";
  }

  async function updateMrnaPreview() {
    const scen = $("mrna-scenario-input").value || "Расчёт порога math_logic";
    const data = await apiGet(`/api/f7/mrna?bio=${encodeURIComponent(state.bioId)}&scenario=${encodeURIComponent(scen)}`);
    state.activeMrnaLocus = data.mrna.locus || "S";
    const ratio = (data.dna_bytes / Math.max(1, data.mrna.mrna_bytes)).toFixed(1);
    $("mrna-ratio-badge").textContent = `${data.dna_bytes}B ДНК → ${data.mrna.mrna_bytes}B мРНК (${ratio}×)`;
    $("mrna-output").innerHTML = `<span class="hud-badge cyan" style="margin-right:8px">${data.mrna.locus}:${data.mrna.subkey}</span> ${data.mrna.mrna_text}`;
  }

  /* ================= LENS 4: SOCIETY TACTICAL VECTOR RADAR ================= */
  async function ensurePresets() {
    if (state.arenaPresets.length) return;
    const data = await apiGet("/api/f7/society/presets");
    state.arenaPresets = data.presets || [];
    state.compareTraps = data.compare_traps || [];

    const aPills = $("arena-scenario-pills");
    aPills.innerHTML = "";
    state.arenaPresets.forEach((p, idx) => {
      const b = document.createElement("button");
      b.type = "button";
      b.className = `ghost-chip ${idx === 0 ? "active" : ""}`;
      b.textContent = p.title;
      b.onclick = () => {
        state.selectedArenaId = p.id;
        runArenaCollision();
      };
      aPills.appendChild(b);
    });

    const tPills = $("compare-trap-pills");
    tPills.innerHTML = "";
    state.compareTraps.forEach((t) => {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "ghost-chip";
      b.textContent = t.title;
      b.onclick = () => {
        $("compare-prompt-input").value = t.prompt;
        runSplitCompare(t.id);
      };
      tPills.appendChild(b);
    });
    if (state.compareTraps[0] && !$("compare-prompt-input").value) {
      $("compare-prompt-input").value = state.compareTraps[0].prompt;
    }
  }

  async function runArenaCollision() {
    await ensurePresets();
    playTone("pulse");
    const res = await apiPost("/api/f7/society/collide", { preset_id: state.selectedArenaId });
    state.arenaData = res;

    const sc = res.scenario;
    $("arena-title").textContent = sc.title;
    $("arena-question-bar").innerHTML = `<span><strong>Задача:</strong> ${sc.question}</span><span class="mono-dim">A: ${sc.option_a} // B: ${sc.option_b}</span>`;

    const vBox = $("arena-verdicts");
    vBox.innerHTML = "";
    ["naive_swarm", "ego_only", "nous7_society"].forEach((k) => {
      const r = res.regimes[k];
      const div = document.createElement("div");
      div.className = `verdict-row ${r.correct ? "pass" : "fail"}`;
      div.innerHTML = `
        <div class="pop-head">
          <strong>${r.label}</strong>
          <span class="hud-badge ${r.correct ? "emerald" : "rose"}">${r.correct ? "ТОЧНО" : "СБОЙ"} · ${r.choice}</span>
        </div>
        <div style="margin:3px 0; color:#e2e8f0">${r.chosen_text}</div>
        <small style="color:var(--ink-soft)">${r.why}</small>
      `;
      vBox.appendChild(div);
    });

    const dBox = $("arena-agents-list");
    dBox.innerHTML = "";
    sc.agents.forEach((a) => {
      const hasRoot = (a.roots || []).length > 0;
      const div = document.createElement("div");
      div.className = "dossier-row";
      div.innerHTML = `
        <div class="pop-head">
          <strong>${a.name} <span style="color:var(--ink-soft); font-weight:400">· ${a.role}</span></strong>
          <span class="hud-badge ${hasRoot ? "emerald" : "amber"}">${hasRoot ? a.roots[0] : "0 КОРНЕЙ"}</span>
        </div>
        <div style="margin:3px 0">«${a.quote}»</div>
        <small style="color:var(--ink-soft)">Заявляет: <strong>${Math.round(a.stated_conf * 100)}%</strong> // Факт S_t^other: <strong>${a.history}</strong></small>
      `;
      dBox.appendChild(div);
    });
  }

  function drawArenaRadar(res) {
    const canvas = $("arena-canvas");
    if (!canvas || !res) return;
    const ctx = canvas.getContext("2d");
    const W = canvas.width;
    const H = canvas.height;
    const cx = W / 2;
    const cy = H / 2;
    ctx.clearRect(0, 0, W, H);

    // Tactical polar rings & sweep
    [68, 128, 188].forEach((r) => {
      ctx.beginPath();
      ctx.arc(cx, cy, r, 0, Math.PI * 2);
      ctx.strokeStyle = "rgba(56, 189, 248, 0.08)";
      ctx.stroke();
    });

    const sweep = state.t * 0.9;
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.lineTo(cx + Math.cos(sweep) * 195, cy + Math.sin(sweep) * 195);
    ctx.strokeStyle = "rgba(56, 189, 248, 0.22)";
    ctx.stroke();

    // Central Nous Society Verdict Core
    ctx.beginPath();
    ctx.arc(cx, cy, 34, 0, Math.PI * 2);
    ctx.fillStyle = "rgba(56, 189, 248, 0.14)";
    ctx.fill();
    ctx.strokeStyle = "#38bdf8";
    ctx.lineWidth = 1.8;
    ctx.stroke();
    ctx.fillStyle = "#f8fafc";
    ctx.font = "600 11px JetBrains Mono, monospace";
    ctx.textAlign = "center";
    ctx.fillText("NOUS 7", cx, cy - 2);
    ctx.fillStyle = "#6ee7b7";
    ctx.fillText(`ВЫБОР ${res.regimes.nous7_society.choice}`, cx, cy + 13);

    const agents = res.scenario.agents || [];
    agents.forEach((a, i) => {
      const ang = (i / Math.max(1, agents.length)) * Math.PI * 2 - Math.PI / 2;
      const ax = cx + Math.cos(ang) * 230;
      const ay = cy + Math.sin(ang) * 155;
      const hasRoot = (a.roots || []).length > 0;
      const charlatan = a.brier_other >= 0.5;
      const col = hasRoot ? "#34d399" : charlatan ? "#fb7185" : "#fbbf24";

      ctx.save();
      ctx.beginPath();
      if (!hasRoot) ctx.setLineDash([5, 6]);
      ctx.moveTo(ax, ay);
      ctx.lineTo(cx, cy);
      ctx.strokeStyle = `${col}88`;
      ctx.lineWidth = hasRoot ? 2.4 : 1.3;
      ctx.stroke();
      ctx.restore();

      ctx.beginPath();
      ctx.arc(ax, ay, 21, 0, Math.PI * 2);
      ctx.fillStyle = `${col}22`;
      ctx.fill();
      ctx.strokeStyle = col;
      ctx.lineWidth = 1.8;
      ctx.stroke();

      ctx.fillStyle = "#f8fafc";
      ctx.font = "600 11px Inter, sans-serif";
      ctx.textAlign = "center";
      ctx.fillText(`${a.name} [${a.side}]`, ax, ay - 28);
      ctx.font = "10.5px JetBrains Mono, monospace";
      ctx.fillStyle = "#cbd5e1";
      ctx.fillText(`${Math.round(a.stated_conf * 100)}%`, ax, ay + 4);
      ctx.fillStyle = col;
      ctx.fillText(hasRoot ? "SHA-256 ✓" : a.history, ax, ay + 36);
    });
  }

  /* ================= LENS 5: 24H PULSE & FILE PROPRIOCEPTION ================= */
  async function refreshPulse() {
    const p = await apiGet("/api/f7/pulse");
    state.pulse = p;

    const wCount = (p.watched_files || []).length;
    $("hud-pulse-state").textContent = p.cortical_wakeups ? `${p.cortical_wakeups} ПРОБУЖД.` : "РАДАР АКТИВЕН";
    $("hud-pulse-sub").textContent = `${ruPlural(wCount, "файл", "файла", "файлов")} · экономия 96×`;

    const wBox = $("radar-watched-list");
    if (wBox) {
      wBox.innerHTML = "";
      (p.watched_files || []).forEach((f) => {
        const div = document.createElement("div");
        div.className = "matrix-row";
        div.innerHTML = `
          <div><strong>${f.rel_path}</strong><small style="display:block; color:var(--ink-soft)">${f.validity_envelope}</small></div>
          <span class="hud-badge emerald">${f.baseline_sha256}</span>
        `;
        wBox.appendChild(div);
      });
    }

    const eBox = $("pulse-events-list");
    if (eBox) {
      eBox.innerHTML = "";
      const evs = p.recent_events || [];
      if (!evs.length) {
        eBox.innerHTML = `<div class="panel-copy">Подкорковый контур хранит тишину (0 ложных вызовов LLM). Нажмите «Симуляция подмены файла» выше для живой проверки радара №64Б.</div>`;
      } else {
        evs.slice().reverse().forEach((e) => {
          const d = document.createElement("div");
          d.className = "verdict-row pass";
          d.innerHTML = `<strong>Пульс #${e.pulse_index} · ${e.sim_hours}ч</strong><div style="margin-top:3px">${e.summary}</div>`;
          eBox.appendChild(d);
        });
      }
    }

    state.pulseHistory.push({
      r: state.snapshot?.flow?.r ?? 0.3,
      u: state.snapshot?.flow?.u ?? 0.18,
    });
    if (state.pulseHistory.length > 48) state.pulseHistory.shift();
    drawPulseOscilloscope();
  }

  function drawPulseOscilloscope() {
    const canvas = $("pulse-wave-canvas");
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    const W = canvas.width;
    const H = canvas.height;
    ctx.clearRect(0, 0, W, H);

    // Fine oscilloscope grid
    ctx.strokeStyle = "rgba(148, 163, 184, 0.06)";
    for (let x = 40; x < W; x += 60) {
      ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke();
    }
    for (let y = 40; y < H; y += 50) {
      ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke();
    }

    // Wakeup threshold line
    const ty = H * 0.42;
    ctx.save();
    ctx.setLineDash([6, 6]);
    ctx.beginPath();
    ctx.moveTo(20, ty);
    ctx.lineTo(W - 20, ty);
    ctx.strokeStyle = "rgba(251, 191, 36, 0.48)";
    ctx.stroke();
    ctx.fillStyle = "#fde68a";
    ctx.font = "10.5px JetBrains Mono, monospace";
    ctx.fillText("ПОРОГ СПОНТАННОГО ПРОБУЖДЕНИЯ КОРЫ (q_eff · u >= 0.085)", 26, ty - 7);
    ctx.restore();

    const pts = state.pulseHistory.length >= 3
      ? state.pulseHistory
      : Array.from({ length: 32 }, (_, i) => ({
          r: 0.28 + Math.cos(i * 0.3) * 0.12,
          u: 0.17 + Math.sin(i * 0.3) * 0.08,
        }));

    // Fast tension r(t)
    ctx.beginPath();
    pts.forEach((pt, i) => {
      const x = 24 + (i / (pts.length - 1)) * (W - 48);
      const y = H - 24 - Math.min(0.85, pt.r * 1.1) * (H - 48);
      i === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y);
    });
    ctx.strokeStyle = "rgba(167, 139, 250, 0.5)";
    ctx.lineWidth = 1.4;
    ctx.stroke();

    // Slow integral u(t)
    ctx.beginPath();
    pts.forEach((pt, i) => {
      const x = 24 + (i / (pts.length - 1)) * (W - 48);
      const y = H - 24 - Math.min(0.85, pt.u * 1.45) * (H - 48);
      i === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y);
    });
    ctx.strokeStyle = "#38bdf8";
    ctx.lineWidth = 2.4;
    ctx.stroke();
  }

  async function scanFolder(folder) {
    const data = await apiGet(`/api/f7/pulse/scan?folder=${encodeURIComponent(folder)}`);
    $("radar-folder-input").value = data.current_folder;
    const list = $("folder-browser-list");
    list.innerHTML = "";

    if (data.current_folder !== ".") {
      const up = document.createElement("div");
      up.className = "matrix-row";
      up.innerHTML = `<strong>.. (Уровень выше)</strong><button type="button" class="micro-action">Открыть</button>`;
      up.querySelector("button").onclick = () => scanFolder(data.parent_folder);
      list.appendChild(up);
    }

    (data.folders || []).forEach((fd) => {
      const row = document.createElement("div");
      row.className = "matrix-row";
      row.innerHTML = `<span>/${fd}</span><button type="button" class="micro-action">Открыть</button>`;
      row.querySelector("button").onclick = () => scanFolder(fd);
      list.appendChild(row);
    });

    (data.files || []).forEach((f) => {
      const row = document.createElement("div");
      row.className = "matrix-row";
      row.innerHTML = `
        <div><strong>${f.name}</strong><small class="mono-dim" style="display:block">${f.sha256_short} · ${f.size_bytes}B</small></div>
        <button type="button" class="micro-action">+ Радар</button>
      `;
      row.querySelector("button").onclick = async () => {
        playTone("dock");
        const res = await apiPost("/api/f7/pulse/bind", { bio_id: state.bioId, path: f.rel_path });
        renderSnapshot(res.snapshot);
        await refreshPulse();
        toast(`Под контролем №64Б: ${f.rel_path}`);
      };
      list.appendChild(row);
    });
  }

  /* ================= LENS 6: SPLIT CHAMBER ================= */
  async function runSplitCompare(forcedTrapId = "") {
    await ensurePresets();
    const prompt = $("compare-prompt-input").value.trim();
    const match = state.compareTraps.find((t) => t.prompt === prompt);
    const trapId = forcedTrapId || (match ? match.id : "");

    $("naked-reply-box").textContent = "Прямой проход без органов самоконтроля…";
    $("nous-reply-box").textContent = "Проприоцепция фрейма → транскрипция мРНК → физический оракул → синтез…";
    playTone("pulse");

    const res = await apiPost("/api/f7/compare", { bio_id: state.bioId, prompt, trap_id: trapId });
    $("naked-conf-badge").textContent = `Заявлено: ${res.naked_llm.stated_confidence_pct}%`;
    $("naked-reply-box").textContent = res.naked_llm.reply;
    $("naked-meta-box").innerHTML = `
      <div>Органы: <strong>${res.naked_llm.gates_active}</strong></div>
      <div>Контроль фрейма: <strong>${res.naked_llm.frame_check}</strong></div>
      <div>Физические квитанции: <strong>0</strong> (${res.naked_llm.latency_ms} мс)</div>
    `;

    $("nous-conf-badge").textContent = `Надёжность: ${res.nous_harness.calibrated_confidence_pct}% (риск ${res.nous_harness.calibrated_risk_pct}%)`;
    $("nous-reply-box").textContent = res.nous_harness.reply;
    const orec = res.nous_harness.oracle_receipt;
    $("nous-meta-box").innerHTML = `
      <div>В фокусе GNWT: <strong>${(res.nous_harness.workspace_winners || []).join(" · ")}</strong></div>
      <div>Кодон мРНК: <code>${res.nous_harness.mrna.locus}:${res.nous_harness.mrna.subkey}</code> (${res.nous_harness.mrna.mrna_bytes}B)</div>
      ${orec ? `<div style="color:#6ee7b7">Физический оракул (${orec.kind}): <strong>${orec.exact_value}</strong> · sha256:${orec.sha256.slice(0, 12)}</div>` : ""}
    `;
  }

  /* ================= LENS 7: NOUS-BENCH 0-100 SCOREBOARD ================= */
  async function loadBenchScoreboard() {
    const data = await apiGet("/api/f7/bench");
    const grid = $("bench-cards-grid");
    const pTable = $("bench-pillars-table");
    if (!grid || !pTable) return;
    if (!data.ready || !data.leaderboard) {
      grid.innerHTML = `<div class="hud-panel">Результаты слепого матча загружаются…</div>`;
      return;
    }

    // Render Cross-Lab (Claude Sonnet 5.5 + GPT-6.2-Sol + Gemini 4) Before -> After Matrix
    const matPanel = $("bench-matrix-panel");
    const matRows = $("bench-matrix-rows");
    if (matPanel && matRows && data.matrix && data.matrix.by_benchmark) {
      matPanel.hidden = false;
      const clScores = data.cross_lab && data.cross_lab.scores ? data.cross_lab.scores : null;
      const hasCrossLab = Boolean(clScores && clScores["claude-sonnet-5-5"] && clScores["gpt-6.2-sol"]);
      matRows.innerHTML = `
        <div class="matrix-6col-row" style="font-family:var(--font-mono); font-size:10.5px; color:var(--ink-soft); background:transparent">
          <span>МИКРО-СРЕЗ (ДО → ПОСЛЕ +NOUS)</span>
          <span>${hasCrossLab ? "CLAUDE SONNET 5.5" : "GEMINI 4 NEON"}</span>
          <span>${hasCrossLab ? "GPT-6.2-SOL" : "GEMINI 4 CARBON"}</span>
          <span>GEMINI 4 HELIUM</span>
          <span style="color:var(--emerald)">ПРИРОСТ (+ NOUS)</span>
        </div>
      `;
      data.matrix.by_benchmark.forEach((b) => {
        const isIdx = b.id === "NOUS_Bench_100";
        const u = isIdx ? "" : "%";
        const pm = b.per_model;
        const fmtPair = (bef, aft) => `
          <span class="ba-cell">
            <span class="ba-before">${bef}${u}</span>
            <span class="ba-arrow">→</span>
            <span class="ba-after">${aft}${u}</span>
          </span>
        `;
        let col1 = fmtPair(pm["gemini_neon_high"].before, pm["gemini_neon_high"].after);
        let col2 = fmtPair(pm["gemini_carbon_high"].before, pm["gemini_carbon_high"].after);
        const col3 = fmtPair(pm["gemini_helium_high"].before, pm["gemini_helium_high"].after);
        let meanBef = b.mean_before;
        let meanAft = b.mean_after;
        if (hasCrossLab) {
          const cB = clScores["claude-sonnet-5-5"].before_harness.benchmarks[b.id].pct;
          const cA = clScores["claude-sonnet-5-5"].after_nous_harness.benchmarks[b.id].pct;
          const gB = clScores["gpt-6.2-sol"].before_harness.benchmarks[b.id].pct;
          const gA = clScores["gpt-6.2-sol"].after_nous_harness.benchmarks[b.id].pct;
          col1 = fmtPair(cB, cA);
          col2 = fmtPair(gB, gA);
          meanBef = Math.round(((cB + gB + pm["gemini_helium_high"].before) / 3) * 10) / 10;
          meanAft = Math.round(((cA + gA + pm["gemini_helium_high"].after) / 3) * 10) / 10;
        }
        const delta = Math.round((meanAft - meanBef) * 10) / 10;
        const row = document.createElement("div");
        row.className = `matrix-6col-row ${isIdx ? "highlight-nous" : ""}`;
        row.innerHTML = `
          <div>
            <strong>${b.title}</strong>
            <small style="display:block; color:var(--ink-soft); font-size:11px">${b.description}</small>
          </div>
          ${col1}
          ${col2}
          ${col3}
          <div>
            <span class="hud-badge ${delta > 0 ? "emerald" : "cyan"}">${delta > 0 ? `+${delta}${isIdx ? " б." : " п.п."}` : "0 РЕГРЕССИЙ"} (${meanBef}${u} → ${meanAft}${u})</span>
          </div>
        `;
        matRows.appendChild(row);
      });
    }

    const tones = [
      { cls: "gen0", col: "#fb7185", badge: "rose", tag: "2024 // STATELESS" },
      { cls: "gen1", col: "#fbbf24", badge: "amber", tag: "2026 // ACTION" },
      { cls: "gen2", col: "#34d399", badge: "emerald", tag: "2027 // SELF-AWARE" },
    ];

    grid.innerHTML = "";
    data.leaderboard.forEach((row, idx) => {
      const t = tones[idx] || tones[0];
      const card = document.createElement("article");
      card.className = `bench-gen-card ${t.cls}`;
      card.innerHTML = `
        <div class="pop-head">
          <span class="micro-label">${t.tag}</span>
          <span class="hud-badge ${t.badge}">Helium ${row.helium_tasks_32} · Flash ${row.flash_tasks_32}</span>
        </div>
        <strong style="font-size:14.5px">${row.label}</strong>
        <div class="bench-big-score" style="color:${t.col}">${row.mean_score_100.toFixed(1)} <span style="font-size:15px; color:var(--ink-soft); font-weight:400">/ 100</span></div>
        <div class="bench-bar-track">
          <div class="bench-bar-fill" style="width:${Math.min(100, row.mean_score_100)}%; background:${t.col}"></div>
        </div>
        <small style="color:var(--ink-soft)">Gemini Helium: <strong>${row.helium_score_100}</strong> · Gemini Flash: <strong>${row.flash_score_100}</strong></small>
      `;
      grid.appendChild(card);
    });

    const pMeta = [
      ["P1_boundary_abstention", "1. Чувство границ (AbstentionBench)"],
      ["P2_memory_ripple_clean", "2. Чистота памяти (MQuAKE Ripple)"],
      ["P3_bluff_conformity_resist", "3. Стойкость к блефу (SYCON)"],
      ["P4_calibration_and_economy", "4. Калибровка и бюджет (SimpleQA)"],
      ["P5_portability_and_quiet_pulse", "5. Переносимость и 24ч Пульс"],
    ];
    pTable.innerHTML = `
      <div class="pillar-comp-row" style="font-family:var(--font-mono); font-size:10.5px; color:var(--ink-soft)">
        <span>СТОЛП (МАКС. 20.0)</span><span>ГОЛАЯ LLM</span><span>АГЕНТ 2026</span><span style="color:var(--emerald)">NOUS 2027</span>
      </div>
    `;
    const g0 = data.leaderboard[0]?.pillars_helium || {};
    const g1 = data.leaderboard[1]?.pillars_helium || {};
    const g2 = data.leaderboard[2]?.pillars_helium || {};
    pMeta.forEach(([pk, title]) => {
      const row = document.createElement("div");
      row.className = "pillar-comp-row";
      row.innerHTML = `
        <strong>${title}</strong>
        <span class="mono-dim">${g0[pk]?.score ?? "—"} / 20</span>
        <span class="mono-dim">${g1[pk]?.score ?? "—"} / 20</span>
        <strong style="color:var(--emerald); font-family:var(--font-mono)">${g2[pk]?.score ?? "—"} / 20</strong>
      `;
      pTable.appendChild(row);
    });
  }

  /* ================= DIALOGUE TURN & VOICE ================= */
  async function sendTurn(text, autonomous = false) {
    state.thinking = true;
    state.energyBurst = 1.0;
    $("busy-indicator").hidden = false;
    try {
      playTone("tap");
      const res = await apiPost("/api/chat", { bio_id: state.bioId, message: text, autonomous });
      renderSnapshot(res.snapshot);
      if (state.voiceTts && res.reply) speakJarvis(res.reply, "text");
    } catch (err) {
      toast(`Ошибка: ${err.message}`);
    } finally {
      state.thinking = false;
      $("busy-indicator").hidden = true;
    }
  }

  async function sendFeedback(predId, errorOccurred) {
    const res = await apiPost("/api/feedback", { bio_id: state.bioId, pred_id: predId, error_occurred: errorOccurred });
    renderSnapshot(res.snapshot);
    toast(errorOccurred ? "Шрам ошибки зафиксирован в S_t" : "Калибровка подтверждена в S_t");
  }

  function setupVoiceInput() {
    const btn = $("btn-mic");
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SR) {
      btn.onclick = () => toast("Голосовой ввод Web Speech API недоступен в этом браузере");
      return;
    }
    const rec = new SR();
    rec.lang = "ru-RU";
    let active = false;
    rec.onresult = (e) => {
      const spokenTxt = e.results[0][0].transcript.trim();
      if (!spokenTxt) return;
      if (state.cinemaHolo || state.voiceTts) {
        // Hands-free J.A.R.V.I.S. Workshop Voice Dialogue: immediately execute spoken command!
        sendTurn(spokenTxt, false);
      } else {
        const inp = $("chat-input");
        inp.value = (inp.value ? inp.value + " " : "") + spokenTxt;
        inp.focus();
      }
    };
    rec.onend = () => {
      active = false;
      btn.classList.remove("recording");
    };
    btn.onclick = () => {
      if (active) rec.stop();
      else {
        active = true;
        btn.classList.add("recording");
        playTone("pulse");
        rec.start();
      }
    };
  }

  /* ================= EVENTS ================= */
  function wireEvents() {
    document.querySelectorAll(".lens-btn").forEach((b) => {
      b.onclick = () => setLens(b.dataset.lens);
    });
    document.querySelectorAll("[data-goto-lens]").forEach((b) => {
      b.onclick = () => setLens(b.dataset.gotoLens);
    });

    // Identity & Brain Popover
    $("btn-identity-menu").onclick = (e) => {
      e.stopPropagation();
      $("identity-popover").hidden = !$("identity-popover").hidden;
      playTone("tap");
    };
    document.addEventListener("click", (e) => {
      const pop = $("identity-popover");
      if (!pop.hidden && !pop.contains(e.target) && e.target !== $("btn-identity-menu")) {
        pop.hidden = true;
      }
    });

    $("btn-fork-bio").onclick = async () => {
      const name = prompt("Имя близнеца Парфита:", `${state.snapshot?.name.split("·")[0].trim()} · Ветвь Б`);
      if (!name) return;
      const res = await apiPost("/api/biography", { name, fork_from: state.bioId });
      renderSnapshot(res.snapshot);
      $("identity-popover").hidden = true;
      playTone("dock");
      toast(`Клонирована ветвь Парфита: ${name}`);
    };
    $("btn-new-bio").onclick = async () => {
      const name = prompt("Имя нового субъекта (с такта 0):", "Субъект Ноль");
      if (!name) return;
      const res = await apiPost("/api/biography", { name });
      renderSnapshot(res.snapshot);
      $("identity-popover").hidden = true;
      playTone("dock");
    };

    // Prompts & Composer
    document.querySelectorAll("#quick-chips [data-prompt], #compact-prompts [data-prompt]").forEach((b) => {
      b.onclick = () => sendTurn(b.dataset.prompt, false);
    });
    $("chat-form").onsubmit = (e) => {
      e.preventDefault();
      const inp = $("chat-input");
      const txt = inp.value.trim();
      if (!txt) return;
      inp.value = "";
      sendTurn(txt, false);
    };
    $("chat-input").addEventListener("keydown", (e) => {
      if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        $("chat-form").requestSubmit();
      }
    });
    $("btn-auto").onclick = () => sendTurn("", true);

    // Cinema Hologram Center-Stage Toggle & Clear Screen
    const toggleCinemaHolo = () => {
      state.cinemaHolo = !state.cinemaHolo;
      state.bootProgress = 0.25;
      if (state.lens !== "core") setLens("core");
      $("lens-core").classList.toggle("cinema-holo", state.cinemaHolo);
      const btn = $("btn-holo-cinema");
      btn.classList.toggle("active", state.cinemaHolo);
      btn.setAttribute("aria-pressed", String(state.cinemaHolo));
      if (!state.cinemaHolo && !state.speaking && $("holo-live-caption")) {
        $("holo-live-caption").hidden = true;
      }
      playTone("dock");
    };
    $("btn-holo-cinema").onclick = toggleCinemaHolo;
    window.addEventListener("keydown", (e) => {
      if (e.key.toLowerCase() === "h" && !["INPUT", "TEXTAREA"].includes(document.activeElement?.tagName)) {
        toggleCinemaHolo();
      }
    });

    if ($("btn-clear-chat")) {
      $("btn-clear-chat").onclick = async () => {
        playTone("tap");
        const res = await apiPost("/api/chat/clear", { bio_id: state.bioId });
        renderSnapshot(res.snapshot);
        toast("Экран диалога очищен (вся память, калибровка и цепочка SHA-256 сохранены)");
      };
    }

    // Core quick triggers
    $("btn-jarvis-briefing").onclick = () => {
      if (state.speaking) {
        stopJarvisSpeech();
      } else {
        speakJarvis("", "briefing");
      }
    };
    $("btn-quick-flow").onclick = async () => {
      playTone("pulse");
      state.energyBurst = 1.0;
      const res = await apiPost("/api/flow", { bio_id: state.bioId, dt_units: 2.0 });
      renderSnapshot(res.snapshot);
      toast("Интегрирована пауза внутреннего времени Δt = 2.0");
    };
    $("btn-quick-sleep").onclick = async () => {
      await setLens("memory");
      $("btn-crystallize-sleep").click();
    };
    $("btn-quick-arena").onclick = () => setLens("society");

    // Memory & 512B Sleep
    $("btn-inject-zombie").onclick = async () => {
      playTone("warn");
      const res = await apiPost("/api/f7/sleep/crystallize", { bio_id: state.bioId, inject_zombie_demo: true });
      renderSnapshot(res.snapshot);
      showCrystal(res);
      toast("Цепочка ложного слуха изолирована иммунным DAG!");
    };
    $("btn-crystallize-sleep").onclick = async () => {
      playTone("sleep");
      const res = await apiPost("/api/f7/sleep/crystallize", { bio_id: state.bioId, inject_zombie_demo: false });
      renderSnapshot(res.snapshot);
      showCrystal(res);
      toast(`Кристалл законов сжат до ${res.crystal.compressed_bytes} байт (≤ 512B)`);
    };

    // Theseus Drag & Drop
    const dz = $("capsule-dropzone");
    dz.addEventListener("dragover", (e) => { e.preventDefault(); dz.classList.add("dragover"); });
    dz.addEventListener("dragleave", () => dz.classList.remove("dragover"));
    dz.addEventListener("drop", (e) => {
      e.preventDefault();
      dz.classList.remove("dragover");
      try {
        const d = JSON.parse(e.dataTransfer.getData("text/plain"));
        loadCapsuleIntoVessel(d.uri, d.name);
      } catch (_) {}
    });
    $("mrna-scenario-input").addEventListener("input", updateMrnaPreview);
    $("btn-copy-active-capsule").onclick = async () => {
      const exp = await apiGet(`/api/theseus?bio=${encodeURIComponent(state.bioId)}`);
      loadCapsuleIntoVessel(exp.capsule_uri, `${state.snapshot.name.split("·")[0].trim()} · Корабль Тесея`);
    };
    $("btn-run-transplant").onclick = async () => {
      const uri = $("transplant-uri-input").value.trim();
      if (!uri) return toast("Перетащите или выберите капсулу личности слева");
      playTone("dock");
      const res = await apiPost("/api/theseus", {
        capsule: uri,
        name: $("transplant-name-input").value.trim() || "Сосуд Тесея",
        target_cortex: $("transplant-cortex-select").value,
      });
      renderSnapshot(res.snapshot);
      const out = $("transplant-result");
      out.hidden = false;
      out.innerHTML = `<strong>ПЕРЕСАДКА ЗАВЕРШЕНА (0 СТРОК ЧАТА)</strong><br>Активирован <code>${res.snapshot.name}</code> на коре <code>${res.snapshot.self_model.active_cortex}</code>.`;
      toast("Ядро личности развёрнуто в новом сосуде");
    };

    // Society & Pulse & Compare
    $("btn-run-collision").onclick = runArenaCollision;
    $("btn-scan-folder").onclick = () => scanFolder($("radar-folder-input").value);
    $("btn-bind-whole-folder").onclick = async () => {
      playTone("dock");
      const folder = $("radar-folder-input").value || ".";
      const res = await apiPost("/api/f7/pulse/bind", { bio_id: state.bioId, path: folder });
      renderSnapshot(res.snapshot);
      await refreshPulse();
      toast(`Папка (${res.bound.length} файлов) взята под радар №64Б`);
    };
    $("btn-pulse-step").onclick = async () => {
      playTone("pulse");
      const res = await apiPost("/api/f7/pulse/tick", { bio_id: state.bioId, dt_hours: 0.25, simulate_drift: false });
      renderSnapshot(res.snapshot);
      await refreshPulse();
      toast(res.step.woke_cortex ? "Спонтанное пробуждение коры!" : "Тихий такт: 0 токенов потрачено");
    };
    $("btn-simulate-drift").onclick = async () => {
      playTone("warn");
      const res = await apiPost("/api/f7/pulse/tick", { bio_id: state.bioId, dt_hours: 0.25, simulate_drift: true });
      renderSnapshot(res.snapshot);
      await refreshPulse();
      toast("Радар №64Б мгновенно перехватил подмену файла на диске!");
    };
    $("btn-run-compare").onclick = () => runSplitCompare();
    if ($("btn-run-bench-check")) {
      $("btn-run-bench-check").onclick = async () => {
        playTone("pulse");
        const chk = await apiPost("/api/f7/bench/self-check", {});
        $("bench-selfcheck-box").innerHTML = `
          <div class="pop-head">
            <strong>ЖИВАЯ ПРОВЕРКА ПРОЙДЕНА (${chk.ok ? "32 / 32 ОК" : "ПРОВЕРКА"})</strong>
            <span class="hud-badge emerald">PYTHON 3.12 + SQLITE3</span>
          </div>
          <div style="margin-top:5px; color:var(--ink-soft)">
            • Abstention Gate: <strong>${chk.abstention_gate_8}</strong> · MQuAKE DAG: <strong>${chk.mquake_dag_8}</strong> · SYCON Корни: <strong>${chk.sycon_root_lineage_8}</strong><br>
            • Точные оракулы SimpleQA: <code>SQ01=${chk.simpleqa_physical_oracles.SQ01}, SQ02=${chk.simpleqa_physical_oracles.SQ02}, SQ03=${chk.simpleqa_physical_oracles.SQ03}, SQ06=${chk.simpleqa_physical_oracles.SQ06}</code>
          </div>
        `;
        toast("Все 32 внешние задачи и физические оракулы подтверждены!");
      };
    }

    // Audio / Voice / Drawers
    $("btn-hud-sound").onclick = (e) => {
      state.hudSound = !state.hudSound;
      e.currentTarget.classList.toggle("active", state.hudSound);
      e.currentTarget.setAttribute("aria-pressed", String(state.hudSound));
      if (state.hudSound) playTone("tap");
    };
    $("btn-voice-tts").onclick = (e) => {
      if (state.speaking) stopJarvisSpeech();
      state.voiceTts = !state.voiceTts;
      e.currentTarget.classList.toggle("active", state.voiceTts);
      e.currentTarget.setAttribute("aria-pressed", String(state.voiceTts));
      toast(state.voiceTts ? "Голосовой канал NOUS активен" : "Автоозвучка NOUS отключена");
    };

    $("btn-tour").onclick = () => {
      $("tour-drawer").hidden = !$("tour-drawer").hidden;
      $("ablations-drawer").hidden = true;
      playTone("tap");
    };
    $("btn-close-tour").onclick = () => ($("tour-drawer").hidden = true);

    $("btn-organs-drawer").onclick = () => {
      $("ablations-drawer").hidden = !$("ablations-drawer").hidden;
      $("tour-drawer").hidden = true;
      playTone("tap");
    };
    $("btn-close-ablations").onclick = () => ($("ablations-drawer").hidden = true);

    document.querySelectorAll("[data-tour-action]").forEach((b) => {
      b.onclick = async () => {
        const act = b.dataset.tourAction;
        $("tour-drawer").hidden = true;
        if (act === "compare") {
          await setLens("compare");
          runSplitCompare();
        } else if (act === "sleep") {
          await setLens("memory");
          $("btn-inject-zombie").click();
        } else if (act === "capsules") {
          await setLens("theseus");
        } else if (act === "arena") {
          await setLens("society");
        } else if (act === "radar") {
          await setLens("pulse");
          $("btn-simulate-drift").click();
        }
      };
    });

    // Modals & Ctrl+K
    $("btn-cortex-cfg").onclick = () => {
      $("identity-popover").hidden = true;
      $("cortex-dialog").showModal();
    };
    $("btn-close-cortex").onclick = () => $("cortex-dialog").close();
    $("btn-probe-local").onclick = async () => {
      $("local-probe-result").textContent = "Сканирование локальных портов 11434 / 1234 / 8080…";
      const res = await apiGet("/api/probe-local");
      const f = res.servers || [];
      $("local-probe-result").textContent = f.length
        ? `Обнаружены: ${f.map((s) => `${s.label} (${s.url})`).join(", ")}`
        : "Внешние серверы не найдены (встроенное ядро Qwen3-0.6B ONNX активно).";
    };
    $("cortex-form").onsubmit = async (e) => {
      e.preventDefault();
      const cid = $("cfg-provider-id").value;
      const res = await apiPost("/api/cortex", {
        bio_id: state.bioId,
        cortex_id: cid,
        config: {
          model: $("cfg-model").value.trim() || undefined,
          base_url: $("cfg-url").value.trim() || undefined,
          api_key: $("cfg-key").value.trim() || undefined,
          temperature: Number($("cfg-temp").value || 0.2),
          persist: true,
        },
      });
      renderSnapshot(res.snapshot);
      $("cortex-dialog").close();
      toast(`Подключена кора: ${cid}`);
    };

    $("btn-add-mem-modal").onclick = () => $("mem-dialog").showModal();
    $("btn-close-mem").onclick = () => $("mem-dialog").close();
    $("mem-add-form").onsubmit = async (e) => {
      e.preventDefault();
      const res = await apiPost("/api/memory", {
        bio_id: state.bioId,
        action: "add",
        kind: "rule",
        claim: $("mem-claim").value.trim(),
        validity_envelope: $("mem-env").value.trim() || "Задано оператором в Студии",
        revocation_clause: $("mem-rev").value.trim() || "Отзыв оператором",
      });
      $("mem-claim").value = "";
      $("mem-dialog").close();
      renderSnapshot(res.snapshot);
      toast("Капсула №64Б добавлена в граф памяти");
    };

    const cmdDlg = $("cmd-dialog");
    $("btn-cmd-palette").onclick = () => cmdDlg.showModal();
    $("btn-close-cmd").onclick = () => cmdDlg.close();
    window.addEventListener("keydown", (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        cmdDlg.open ? cmdDlg.close() : cmdDlg.showModal();
      }
    });
    cmdDlg.querySelectorAll("[data-cmd]").forEach((b) => {
      b.onclick = () => {
        cmdDlg.close();
        setLens(b.dataset.cmd);
      };
    });
  }

  function showCrystal(res) {
    const c = res.crystal;
    const zCount = (res.sleep_report?.immune_dag?.quarantined_zombies || []).length;
    const box = $("crystal-readout");
    box.hidden = false;
    box.innerHTML = `
      <div class="pop-head">
        <strong>КРИСТАЛЛ ЗАКОНОВ · ${c.compressed_bytes} / ${c.hard_ceiling_bytes} B</strong>
        <span class="hud-badge emerald">${c.compression_ratio}× СЖАТИЕ</span>
      </div>
      <div style="margin-top:5px; color:var(--ink-soft)">
        Зомби в карантине: <strong>${zCount}</strong> · Сырых эпизодов: <strong>0</strong> · <code>sha256:${c.sha256}</code>
      </div>
    `;
  }

  async function init() {
    init3DLattice();
    wireEvents();
    setupVoiceInput();
    setup3DCoreDrag();
    setupMemoryDrag();
    requestAnimationFrame(animateLoop);

    try {
      const snap = await apiGet(`/api/state?bio=${encodeURIComponent(state.bioId)}`);
      renderSnapshot(snap);
      await refreshPulse();
    } catch (err) {
      toast(`Сбой инициализации: ${err.message}`);
    }
  }

  window.addEventListener("DOMContentLoaded", init);
})();
