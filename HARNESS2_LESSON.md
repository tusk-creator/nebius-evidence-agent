# HARNESS2 Lesson — Nebius Evidence Agent

Metode Harness² (google-research/harness2) yang dipakai: Propose-Probe-Compose.
Run model-backed harness2 tetap ditahan (butuh Vertex AI berbayar); yang dipakai metodenya.

- **Propose**: lompatan dirumuskan dari celah 5 pola rival edisi sebelumnya
  (lihat ATM_DOSSIER.md) — tidak ada yang menerbitkan evidence pack per jawaban
  + harness evaluasi terbuka dengan failure log.
- **Probe**: pipeline diuji mode mock dengan fixture terekam; evaluate.py
  menjalankan unit test ekstrem + harness groundedness. Kegagalan probe dicatat
  apa adanya di log benchmark, bukan disembunyikan.
- **Compose**: evidence pack (JSON + Markdown) disusun dari hasil ukur verifier,
  bukan dari klaim model. Skor harness diterbitkan di repo termasuk kegagalan.

Pelajaran berbasis bukti (19 Des 2026, setelah evaluate.py jalan):
- Probe pertama menemukan bug nyata: splitter klaim memecah "3.5" dan domain
  (api.tokenfactory.nebius.com) jadi fragmen, q3 groundedness 0.333. Diperbaiki
  dengan proteksi titik di dalam kata; q3 naik 2/3, harness 12/22 supported.
- Stemming ringan (documents->document) menaikkan recall verifier tanpa
  meloloskan halusinasi tertanam: citation accuracy tetap 1.0, abstention 1.0.
- Compose terbukti: klaim halusinasi demo (H100 gratis 90 hari) terdrop dari
  jawaban final dan tercatat di failure log evidence pack.
