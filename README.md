# 🏗️ DayZ Base Planner 2D

[🇵🇱 Polski](#-polski) | [🇬🇧 English](#-english)

---

## 🇵🇱 Polski

Lekka aplikacja desktopowa CAD napisana w Pythonie, stworzona specjalnie do projektowania, planowania oraz dokumentowania baz i airlocków w grze **DayZ**.

### ✨ Główne funkcje

* **Dedykowane elementy DayZ:**
  * 🟧 **Ściana (Fence)** – rysowanie pod dowolnym kątem (idealne do projektowania airlocków i trójkątnych śluz).
  * 🟥 **Brama (Gate) + Kod zamka** – automatyczne generowanie odnośników z 4- lub 6-cyfrowymi kodami do zamków szyfrowych.
  * ⬛ **Obrys i bryły budynków** – szybkie odwzorowanie murów, pomieszczeń oraz schodów istniejących lokacji (np. garaży, magazynów, wieżowców).
  * 📝 **Notatki i etykiety** – oznaczanie miejsc na namioty, beczki, skrzynie czy flagi.
* **Skala dopasowana do gry:**
  * Siatka z podziałką na **1 metr** oraz **0.5 metra (półmetr)** z opcją przyciągania (*Snap to Grid*).
  * Podgląd długości w czasie rzeczywistym z przelicznikiem na standardową szerokość ściany w DayZ (~3.0 m).
* **Kalkulator zasobów:**
  * Automatyczne zliczanie liczby ścian, bram, łącznej długości zabudowy oraz szacunkowej liczby potrzebnych zestawów (*Fence Kit*).
* **Import i Eksport:**
  * **Import podkładu (Tła):** Wgrywanie zrzutów ekranu rzutów budynków lub tapet z płynną regulacją skali, **rozmycia (Blur)** oraz **jasności**.
  * **Eksport do PNG:** Zapisywanie czystego schematu bazy (bez siatki pomocniczej) gotowego do wysłania ekipie na Discordzie.
  * **Zapis i odczyt projektów (`.json`):** Pełna edycja zapisanych planów w przyszłości.
* **Tryb ciemny (Dark Mode):**
  * Przełącznik motywu zapewniający wysoki kontrast i wygodną pracę w nocy.

### 🚀 Instalacja i uruchomienie

**Wymagania:** Python 3.8+ oraz biblioteka `Pillow`.

1. Sklonuj repozytorium:
   ```bash
   git clone [https://github.com/TWOJ_NICK/DayZ-Base-Planner-2D.git](https://github.com/TWOJ_NICK/DayZ-Base-Planner-2D.git)
   cd DayZ-Base-Planner-2D
