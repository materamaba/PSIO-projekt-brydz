
# Projekt PSIO – Asystent Gry w Brydża

System wspomagający rozgrywkę w brydża w czasie rzeczywistym lub na podstawie nagrania wideo. Aplikacja rozpoznaje licytację głosową, śledzi karty wykładane na stół, kontroluje poprawność rozgrywki oraz zapisuje protokół rozdania do pliku JSON.


## Wymagania wstępne

* [Anaconda](https://www.anaconda.com/download) lub [Miniconda](https://docs.conda.io/en/latest/miniconda.html)


## Instalacja i konfiguracja środowiska

1. **Sklonuj repozytorium:**

```bash
   git clone https://github.com/materamaba/PSIO-projekt-brydz.git
   cd PSIO-projekt-brydz
   ```

2. **Utwórz środowisko Conda na podstawie pliku `environment.yml`:**

```bash
   conda env create -f environment.yml
   ```

   *(Komenda automatycznie zainstaluje Pythona 3.10 oraz wszystkie wymagane biblioteki: OpenCV, NumPy, Vosk, sounddevice, pyttsx3 oraz Flask).*

3. **Aktywuj środowisko:**

```bash
   conda activate brydz
   ```
