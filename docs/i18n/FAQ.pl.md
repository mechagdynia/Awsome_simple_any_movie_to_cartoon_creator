<div align="right">

**🌐 Language:** [English](../../FAQ.md) | **Polski**

</div>

# FAQ — Najczęściej zadawane pytania

### 1. Dlaczego postacie w animacjach AI ruszają ustami, gdy w tle gra telewizor, dzwoni telefon albo słychać hałas ulicy? Jak ten projekt to naprawia?
Większość modeli wideo (szczególnie generujących jednocześnie obraz i dźwięk, jak `MiniMax-H3 Ref2VA` czy modele audio-driven) traktuje każdą wzmiankę o dialogu lub obecność twarzy w kadrze jako sygnał do animowania ust — nawet wtedy, gdy w rzeczywistości mówi rozmówca po drugiej stronie słuchawki telefonicznej, spiker z telewizora w tle albo narrator zza kadru (*voiceover*).

W tym repozytorium rozwiązuje to krok **`tools/transcribe_and_build_lipsync_map.py`**:
1. Najpierw wykonuje transkrypcję **Voice-to-Text (Whisper)** z dokładnymi znacznikami czasu słów (`audio_transcript.json`).
2. Następnie sprawdza na klatkach filmu referencyjnego w danym przedziale czasu, czy w kadrze znajduje się twarz i czy w obszarze ust występuje rzeczywista artykulacja mowy, dzieląc film na scenariusz (`dialogue_lip_map.json`):
   - **`on_screen_speech`** — postać na ekranie faktycznie mówi (lip-sync dozwolony wyłącznie dla tej postaci; słuchacze obok mają usta zamknięte),
   - **`off_screen_voice`** — słychać głos z telefonu, TV w tle lub lektora zza kadru, ale aktor na ekranie milczy (wstrzykiwana jest blokada `mouth completely closed, listening silently`),
   - **`no_speech_ambient`** — muzyka, cisza lub hałas otoczenia (całkowity zakaz otwierania i kłapania ustami).

---

### 2. Czy repozytorium pobiera samo gigabajty modeli dla wszystkich 4 kart graficznych (8/16/20/32 GB)?
**Nie.** Skrypt `tools/detect_gpu_and_select_workflow.py` wykrywa Twoją kartę graficzną, wybiera jeden właściwy profil (`8gb`, `16gb`, `20gb` lub `32gb`) i jedynie sprawdza, czy w Twoim katalogu modeli ComfyUI znajdują się wagi potrzebne dla **Twojej** karty. Nic nie jest pobierane ani doinstalowywane na siłę.

---

### 3. Mam kartę 8 GB lub 16 GB VRAM — czy wyjściowy film nadal będzie w 1080p?
**Tak.** Na kartach 8 GB i 16 GB generacja dyfuzyjna odbywa się w niższej rozdzielczości bazowej (`480×272` lub `512×288`) oraz krótszych oknach czasowych (`25` lub `39` klatek), aby uniknąć błędów `Out Of Memory`, a następnie każda klatka przechodzi przez szybki upscaler Vulkan (`realesrgan-ncnn-vulkan` z modelem `realesr-animevideov3`) i konformowanie `lanczos` w FFmpeg do pełnego `1920×1080`.

---

### 4. Jak wyeliminować błąd OOM przy przełączaniu między enkoderem tekstu a modelem wideo na kartach AMD ROCm i NVIDIA?
1. Uruchamiaj ComfyUI z flagą `--cache-none` (a na AMD ROCm dodatkowo `--disable-dynamic-vram --reserve-vram 2` i `PYTORCH_ALLOC_CONF=garbage_collection_threshold:0.8,max_split_size_mb:512` — gotowy wzór znajdziesz w `install/comfyui_compose.example.yaml`).
2. Na kartach 32 GB VRAM używaj profilu `workflow_32gb_vram.json`, który stosuje kwantyzowany enkoder `NVFP4-AWQ` (~15 GB zamiast 26 GB) oraz bariery etapowe `CreateList` → `GetItemFromList`, dzięki czemu ComfyUI koduje całą paczkę 15 ujęć naraz, raz ładuje model wideo i raz dekoduje VAE (oszczędzając ~100–160 sekund na każdym ujęciu).
3. Wrzucaj lub pozwalaj pipeline'owi wygenerować lekki klip przewodnika w `480p` (`512×288`) zamiast `1080p` — redukuje to skok alokacji `F.conv3d` w VideoVAE o ponad połowę bez utraty jakości wyjściowej.

---

### 5. Jak zmienić styl animacji (np. z South Park na Anime z lat 90. albo plastelinowy Claymation)?
Wystarczy podać opis stylu w rozmowie z agentem korzystającym z `SYSTEM_PROMPT.md` lub przekazać parametr `--style "..."` do generatora `bible.json`. Cała architektura spójności (karty postaci, puste tła, warstwy RGBA, mapa lipsyncu i kontrola QC) jest w 100% niezależna od wybranego stylu.

---

### 6. Dlaczego napisy na planszach tytułowych lub koszulkach nie mają literówek AI?
Modele dyfuzyjne wideo często przekręcają pojedyncze litery w ruchu. Dlatego pipeline traktuje plansze tytułowe oraz nadruki z tekstem jako precyzyjne warstwy wektorowe SVG z nałożoną fakturą docelowego stylu (np. ziarno papieru i skokowy ruch kamery), co gwarantuje 100% czytelności napisów.
