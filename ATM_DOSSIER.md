# ATM Dossier — Nebius AI Builder Hackathon

## Nebius AI Builder Hackathon 2026-2027

Sumber: dossier riset `~/workspace/emmi/devpost/nebius-research.md` (halaman resmi + Official Rules dibaca 19 Des 2026) + galeri edisi sebelumnya Nebius x NVIDIA Global AI Hackathon (2.439 proyek, dicek via pencarian web 19 Des 2026).

### Lapangan

- Edisi ini: galeri belum terbit, rival belum terlihat. Deadline Jum 12 Mar 2027 03:00 WIB.
- Edisi sebelumnya ±29.834 peserta / 2.439 proyek. Asumsi: lapangan akhir sangat ramai.
- Kriteria juri 4x25%: Technological Implementation, Presentation & Documentation, Potential Impact, Quality of the Idea. Stage One pass/fail: pemakaian Nebius masuk akal.

### Lima pola rival terdekat (edisi sebelumnya, dibedah dari galeri)

1. **Say vs Do / SayDo** — fact-check klaim live: Nemotron ekstrak klaim, Tavily cari bukti, Nemotron vonis. Pola: extract → search → verdict. Kelemahan untuk ditiru-lewati: vonis tanpa artefak bukti yang bisa diaudit ulang, tanpa skor evaluasi terbuka.
2. **Citation Needed** — deep research agent untuk due diligence enterprise (Token Factory + Tavily). Pola: laporan riset bersitasi. Kelemahan: sitasi ditampilkan, tapi tidak diverifikasi klaim-per-klaim terhadap kutipan sumber.
3. **Fine Print: Evidence-Marked Due Diligence** — due diligence dengan penanda bukti. Pola: highlight bukti di dokumen. Kelemahan: domain sempit, tidak ada harness benchmark publik.
4. **FastFind: Cited Answers over arXiv Papers** — jawaban bersitasi atas korpus paper. Pola: RAG + sitasi. Kelemahan: korpus tertutup, groundedness tidak diukur terbuka.
5. **AgentKernel** — "make them prove it": Nemotron usul patch, sandbox stress-test sebelum dipercaya. Pola: bukti eksekusi untuk kode. Kelemahan: bukti hanya untuk patch kode, bukan untuk jawaban/riset umum.

### Celah dan lompatan (ATM: amati, tiru pola, modifikasi jadi lompatan)

Pola keluarga pemenang/rival: agen + grounding + sitasi/vonis. Yang TIDAK ada di kelimanya:
- evidence pack per jawaban yang bisa difile-kan dan diaudit ulang (klaim, kutipan sumber persis, verdict supported/unsupported, failure log);
- harness evaluasi terbuka dengan set pertanyaan tetap + skor groundedness/akurasi sitasi yang diterbitkan termasuk kegagalannya;
- abstention jujur: klaim tanpa dukungan sumber ditandai unsupported, bukan ditebak.

Lompatan entri ini ("agent yang membuktikan dirinya"): pipeline planner → researcher (Tavily) → verifier klaim-per-klaim → jawaban + evidence pack JSON/Markdown, di atas Token Factory langsung (Nemotron 3.5 Super VL untuk bonus NVIDIA), mode mock terekam supaya bisa diverifikasi tanpa API key, dan benchmark terbuka yang menerbitkan kegagalannya sendiri. Ini pola bukti-terukur tim (QNX evidence pack) dipindah ke domain agen riset.
