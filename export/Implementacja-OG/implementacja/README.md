# Shannon: entropia wejścia i bezpieczeństwo haseł

**Opis projektu:** [`Opis_projektu_OG.pdf`](Opis_projektu_OG.pdf) · **Jupyter:** [`shannon.ipynb`](shannon.ipynb) · **Prezentacja:** [`PowerPoint`](Shannon_entropia_wejscia.pptx) · [`PDF`](Shannon_entropia_wejscia.pdf)

Notebook zawiera kod, wyniki, wykresy i krótkie demo. Bada trzy odrębne pytania:

1. Ile bitów na znak potrzeba, by modelować tekst literacki? Pomiar obejmuje entropię znaków, modele n-gramowe na odłożonym tekście, kontrolę z tasowaniem i test na innym utworze.
2. Czy `2**H` przewiduje liczbę prób? Pełna, zamknięta przestrzeń fikcyjnych kodów pozwala policzyć faktyczną średnią pozycję i pokrycie słownika, enumeracji oraz modelu Markowa — bez odzyskiwania haseł ani wczytywania zewnętrznych skrótów.
3. Ile kosztuje pojedyncza weryfikacja? Oddzielny benchmark na znanym przykładzie porównuje MD5, SHA-256, warianty MD5 z części JK oraz solone PBKDF2-HMAC-SHA256. Moduł kolegi jest importowany bez kopiowania.

## Uruchomienie

Wymagany Python 3.10 lub nowszy. Uruchom z katalogu `Implementacja-OG`, wewnątrz pełnej kopii repozytorium:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m jupyterlab shannon.ipynb
```

W Windows użyj `py -m venv .venv`, a w PowerShell aktywuj przez `.\.venv\Scripts\Activate.ps1`. W Jupyterze wybierz **Kernel → Restart Kernel and Run All Cells**. Wszystkie dane wejściowe są lokalne; Internet jest potrzebny tylko do instalacji pakietów.

Weryfikacja bez otwierania interfejsu:

```bash
python -m jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=120 shannon.ipynb
```

## Do wystąpienia

- Prezentacja jest zaplanowana na ok. 5 minut i zawiera notatki prelegenta.
- Demo: po jednorazowym wykonaniu całości przejdź do **§ 6. Demo na żywo** i uruchom tylko komórkę z demem.
- Liczby na slajdach pochodzą z zapisanego uruchomienia notebooka. Czas operacji zależy od maszyny; entropia i wartości z pełnego rankingu są odtwarzalne.
- Źródła korpusu i warunki jego wykorzystania: [`dane/README.md`](dane/README.md).
