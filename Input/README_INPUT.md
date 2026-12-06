# Folder `Input/`

Umieść w tym katalogu plik wideo (`.mp4` / `.mkv` / `.mov`), który ma zostać przerobiony na animację.

### Wskazówka optymalizacyjna (opcjonalna):
- Możesz wrzucić główny plik `1080p` (do ekstrakcji ostrych klatek kluczowych i dźwięku master) oraz jego lżejszą wersję `480p` (jako przewodnik ruchu dla VideoVAE oszczędzający VRAM).
- Jeśli wrzucisz wyłącznie jeden plik (np. `1080p`), skrypt `tools/stage1_scene_audit.py` sam wygeneruje w katalogu roboczym lekkie proxy `480p` do prowadzenia ruchu.
