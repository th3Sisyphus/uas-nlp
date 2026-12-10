/* Pemutar backsound dan efek suara persisten.
   State disimpan di window.__celotehBgm agar musik latar tidak terputus saat Streamlit rerun.
   Otomatis mute saat mikrofon aktif dan mengecil (ducking) saat narator berbicara. */

export default function (component) {
  const { data } = component;

  if (!window.__celotehBgm) {
    const bgm = new Audio();
    bgm.loop = true;
    bgm.preload = "auto";
    const sfx = new Audio();
    sfx.loop = false;
    sfx.preload = "auto";
    window.__celotehBgm = {
      bgm,
      sfx,
      mode: "",
      vol: 0.25,
      mikAktif: false,
      naratorAktif: false,
      lastNonce: 0,
      terdaftar: false,
    };
  }

  const st = window.__celotehBgm;

  const terapkan = () => {
    if (st.mikAktif || st.vol <= 0) {
      st.bgm.muted = true;
      st.bgm.volume = 0;
      st.sfx.muted = true;
      st.sfx.volume = 0;
      if (st.vol <= 0 && !st.bgm.paused) st.bgm.pause();
      return;
    }
    st.bgm.muted = false;
    st.sfx.muted = false;
    st.bgm.volume = st.naratorAktif ? st.vol * 0.35 : st.vol;
    st.sfx.volume = Math.min(1, st.vol * 1.15);
    if (st.bgm.paused && st.bgm.src) st.bgm.play().catch(() => {});
  };

  if (!st.terdaftar) {
    st.terdaftar = true;
    window.addEventListener("celoteh-audio", (e) => {
      const { sumber, aktif } = e?.detail || {};
      if (sumber === "mik") st.mikAktif = Boolean(aktif);
      else if (sumber === "narator") st.naratorAktif = Boolean(aktif);
      terapkan();
    });
    const bukaKunci = () => {
      if (st.vol > 0 && !st.mikAktif && st.bgm.src && st.bgm.paused) {
        st.bgm.play().catch(() => {});
      }
    };
    window.addEventListener("pointerdown", bukaKunci, { passive: true });
    window.addEventListener("keydown", bukaKunci, { passive: true });
  }

  st.vol = Math.max(0, Math.min(1, Number(data?.volume ?? 0.25)));
  if (data?.mode && data.mode !== st.mode) {
    st.mode = data.mode;
    st.bgm.src = "/app/static/backsound/" + st.mode + ".mp3";
    st.bgm.currentTime = 0;
  }
  terapkan();

  const nonce = Number(data?.nonce_sfx || 0);
  if (data?.sfx && nonce !== st.lastNonce) {
    st.lastNonce = nonce;
    if (st.vol > 0 && !st.mikAktif) {
      st.sfx.src = "/app/static/backsound/" + data.sfx + ".mp3";
      st.sfx.currentTime = 0;
      st.sfx.volume = Math.min(1, st.vol * 1.15);
      st.sfx.muted = false;
      st.sfx.play().catch(() => {});
    }
  }

  return () => {};
}
