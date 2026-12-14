# MD5 od zera

Implementacja MD5 (RFC 1321) w czystym Pythonie, bez `hashlib`, oraz jej zmodyfikowana wersja
z innymi funkcjami rund F, G, H, I. Aplikacja porównuje cztery implementacje:

- **MD5 (własne)**: implementacja 1:1 zgodna z RFC 1321,
- **MD5 zmodyfikowane**: nowe funkcje rund, zbalansowane i nieliniowe,
- **MD5 słabe**: wszystkie funkcje rund to `b ^ c ^ d` (liniowe),
- **hashlib.md5**: implementacja z biblioteki standardowej (C).

## Pliki

| Plik | Zawartość |
|---|---|
| `md5_core.py` | algorytm MD5 z wymiennymi funkcjami rund |
| `analysis.py` | pomiary: szybkość, efekt lawinowy, dyfuzja, kolizje |
| `app.py` | aplikacja Streamlit |
| `test_md5.py` | testy: wektory z RFC 1321 i porównanie z `hashlib` |
| `requirements.txt` | wymagane biblioteki |
| `.streamlit/config.toml` | motyw aplikacji |

## Wymagania

Python 3.10 lub nowszy.

## Uruchomienie: macOS / Linux

W terminalu, w folderze `implementacja`:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python test_md5.py
python -m streamlit run app.py
```

## Uruchomienie: Windows

W PowerShell, w folderze `implementacja`. Przy instalacji Pythona zaznacz „Add python.exe to PATH”.

```powershell
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python test_md5.py
.venv\Scripts\python -m streamlit run app.py
```

## Po uruchomieniu

- Test powinien wypisać `all tests passed`.
- Aplikację otwiera się w przeglądarce pod adresem **http://localhost:8501**.
- Zatrzymanie aplikacji: `Ctrl+C` w terminalu.
- Jeśli port 8501 jest zajęty, dodaj na końcu polecenia `--server.port 8502`
  i otwórz http://localhost:8502.

## Zakładki aplikacji

| Zakładka | Co pokazuje |
|---|---|
| Skrót | skróty wpisanego tekstu ze wszystkich implementacji i zgodność z `hashlib` |
| Funkcje rund | funkcje F, G, H, I każdego wariantu |
| Szybkość | liczba skrótów na sekundę dla różnych rozmiarów wiadomości |
| Efekt lawinowy | ile bitów wyjścia zmienia się po zmianie 1 bitu wejścia i po ilu krokach |
| Polowanie na kolizje | atak urodzinowy na pierwsze *n* bitów skrótu w porównaniu z teorią |
