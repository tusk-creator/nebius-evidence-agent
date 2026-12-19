# PREFLIGHT — isi semua. Isian path harus ada di disk. Pisahkan banyak path dengan koma.
ENTRI: Nebius Evidence Agent — agent yang membuktikan dirinya (sudut 1, di-gas Mad 19 Des 2026)
ARENA: Nebius AI Builder Hackathon (Devpost)
ARENA_URL: https://nebiusaibuilderhackathon.devpost.com/
JENIS_LOMBA: JURI

## GERBANG BUILD — wajib lulus sebelum satu baris kode
ATM_DOSSIER: ~/workspace/emmi/entries/nebius/ATM_DOSSIER.md
ATM_SECTION: Nebius AI Builder Hackathon 2026-2027
TOP5_DIBEDAH: Say vs Do, Citation Needed, Fine Print Evidence-Marked Due Diligence, FastFind Cited Answers, AgentKernel
HERMES_RISET: ~/workspace/emmi/devpost/nebius-research.md
ASET_DIPAKAI: ~/workspace/ASET_GUDANG.md, ~/workspace/emmi/ransel/harness2, ~/workspace/emmi/ransel/langgraph, ~/workspace/emmi/ransel/crewAI
POLA_DITIRU: Keluarga agen riset bersitasi edisi sebelumnya (extract-search-verdict) dimodifikasi jadi lompatan: evidence pack per jawaban yang bisa diaudit ulang + harness evaluasi terbuka yang menerbitkan failure log-nya sendiri.
ALAT_DIPAKAI: TIDAK_DIPAKAI: keenam alat tidak semuanya dipakai dalam alur build ini — keadaan jujur 19 Des 2026: riset dari dossier builder membaca halaman resmi + Official Rules langsung (~/workspace/emmi/devpost/nebius-research.md); OpenClaude 0.37.0 belum login, butuh kunci/backend Mad (lihat OPENCLAUDE_LOG.md); Gemini CLI mentok butuh login OAuth Google Mad; NotebookLM butuh login Google Mad; Consensus di-skip perintah Mad 6 Des 2026; Perplexity/Arena.ai tersedia lewat profil browser cloud tapi tidak dipakai untuk build ini. Repo gudang dipakai sebagai pola (langgraph/crewAI orkestrasi multi-agen, harness2 metode), kode entri ditulis sendiri stdlib Python.
HARNESS2: DIPAKAI: metode Propose-Probe-Compose dari harness2 — Propose: lompatan dari celah 5 pola rival (tidak ada evidence pack + harness terbuka); Probe: pipeline mode mock fixture terekam diuji evaluate.py (unit test ekstrem + groundedness); Compose: evidence pack JSON/Markdown disusun dari hasil ukur verifier. Catatan: ~/workspace/emmi/entries/nebius/HARNESS2_LESSON.md. Run model-backed harness2 ditahan (Vertex AI berbayar).
ARAH_SKOR: TINGGI
SKOR_PERINGKAT5: N/A

## GERBANG SUBMIT — wajib lulus sebelum kirim
OPENCLAUDE_LOG: ~/workspace/emmi/entries/nebius/OPENCLAUDE_LOG.md
OPTUNA_STUDY: N/A
EVALUATE_PY: ~/workspace/emmi/entries/nebius/evaluate.py
BENCHMARK_LOG: ~/workspace/emmi/entries/nebius/tests/evaluate-log.md
SKOR_TIRUAN: 7.5
SKOR_FINAL: 8.25
SKOR_ENTRY_LAMA: N/A
UJI_BUTA: N/A
RUBRIK_REVIEW: ~/workspace/emmi/entries/nebius/RUBRIK_FINAL.md
BUKTI_VISUAL: ~/workspace/emmi/entries/nebius/eval/demo-evidence-pack.png

## BLOCKER
(biarkan kosong kalau tidak ada. Kalau ada: alat apa, error apa, kapan dilapor ke Mad)
