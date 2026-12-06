# WERKcrew State & Transition Matrix v1.0

*Cztery niezależne osie stanów systemu — co wprowadza, co wyprowadza, jak długo próg musi być przekroczony, co robimy przy braku danych.*

| Wersja | Status | Data | Stoi na |
|---|---|---|---|
| v1.0 | Do rozstrzygnięcia z właścicielem | 2 września 2026 | WERKcrew Constitution v1.0 |

## 0. Jak czytać tę macierz

W trzech kontraktach źródłowych nakładają się cztery osobne klasyfikacje. Są poprawne merytorycznie, ale nigdzie nie są jawnie opisane jako **cztery niezależne osie**, które mogą przyjmować różne wartości jednocześnie i niezależnie od siebie:

| Oś | Pytanie | Gdzie żyje | Kto ją zmienia |
|---|---|---|---|
| **A — Twardość deklaracji** | Co obiecaliśmy klientowi? | ODC, warstwa 2/3 | Agent klasyfikuje, właściciel/klient nadaje treść |
| **B — Wykonalność obietnicy** | Czy dana obietnica ma plan? | Promise Guard, warstwa 3 | Agent liczy, właściciel może wymusić FORCED |
| **C — Odporność planu** | Czy plan tygodnia przeżyje typowe zakłócenie? | Operating Envelope | Agent liczy z testu ciosu |
| **D — Zdrowie obudowy** | Czy firma jako całość jest w swojej trwałej zdolności? | Operating Envelope, warstwa 7 | Agent liczy, właściciel ustala progi (Policy Profile) |

**Ważne:** to nie jest jedna drabina. Firma może mieć dziś jeden PROMISE w stanie FORCED (oś B) w tygodniu, którego plan jest STABLE (oś C), podczas gdy cała obudowa jest TIGHT (oś D). Żadna z tych wartości nie wynika automatycznie z pozostałych — każda ma własne wejście, wyjście i histerezę.

Osobno od czterech osi: **postawa firmy** (STABILITY / GROWTH / CASH_PROTECTION / QUALITY_FIRST / RECOVERY_POSTURE / PEAK_SEASON) nie jest stanem systemu — to wybór właściciela, który zmienia *progi* na czterech osiach (patrz §5).

Zmiany nazw względem dokumentów źródłowych (żeby usunąć nakładanie się znaczeń):

| Nazwa źródłowa | Problem | Nowa nazwa |
|---|---|---|
| TIGHT (Promise Guard) | To samo słowo co TIGHT w Envelope, inne znaczenie | **CONDITIONAL_PROMISE** |
| TIGHT (Envelope health) | — | zostaje **TIGHT** (oś D) |
| RECOVERY (postawa) | To samo słowo co stan systemowy | **RECOVERY_POSTURE** |
| RECOVERY_REQUIRED (stan Envelope) | — | zostaje **RECOVERY_REQUIRED** (oś D) |

---

## 1. Oś A — Twardość deklaracji wobec klienta

| Stan | Definicja | Wejście | Wyjście |
|---|---|---|---|
| **INTENT** | Wewnętrzny plan, nieujawniony klientowi. | Domyślny stan każdego nowego planu. | Ujawnienie klientowi → WINDOW lub PROMISE, w zależności od sformułowania. |
| **FIELD_TALK** | Coś powiedziane klientowi ustnie w terenie, poza systemem. | Worker mówi coś klientowi bez wpisu do systemu. | Agent dopytuje: albo podnosi do PROMISE/WINDOW (świadome potwierdzenie), albo prostuje wobec klienta. Nie zostaje w tym stanie dłużej niż do końca dnia roboczego. |
| **WINDOW** | Widełki czasowe zakomunikowane klientowi. | Domyślna klasa, gdy firma nie oznaczy inaczej przy wysyłce wiadomości. | Wypadnięcie z okna → automatyczne ASK do klienta (nowe WINDOW) — nigdy ciche przesunięcie. |
| **PROMISE** | Twarda data zakomunikowana klientowi. | Świadome oznaczenie przez właściciela/system przy wysyłce — nigdy domyślnie. | Zmiana tylko za zgodą klienta lub decyzją OWNER. Nie da się „wyjść" biernie — wymaga aktu. |

**Reguła braku danych:** jeśli wiadomość do klienta nie ma jawnej klasy, system przyjmuje **WINDOW**, nigdy PROMISE. Brak oznaczenia nie jest sam w sobie osobnym stanem — to reguła domyślna dla stanu WINDOW.

---

## 2. Oś B — Wykonalność obietnicy (Promise Guard)

| Stan | Definicja |
|---|---|
| **SAFE_PROMISE** | Bufor tygodnia zostaje powyżej progu postawy. Skill i pojazd istnieją. Brak kolizji z innym PROMISE. |
| **CONDITIONAL_PROMISE** *(dawne TIGHT)* | Wykonalne, ale zjada rezerwę albo wymaga nadgodzin / przesunięcia INTENT. |
| **INFEASIBLE** | Nie ma planu bez złamania istniejącego PROMISE, BHP, lub 100%-owego SPOF. |
| **FORCED_PROMISE** | Właściciel złożył obietnicę wbrew ostrzeżeniu Guard. System zapisuje i planuje, nie udaje że jest SAFE. |

### Reguły przejścia

- **Wejście do CONDITIONAL_PROMISE:** Guard liczy przy każdej propozycji nowego terminu. Wejście następuje natychmiast, gdy rezerwa tygodnia po uwzględnieniu nowej obietnicy spada poniżej progu postawy, ale plan wciąż istnieje.
- **Wejście do INFEASIBLE:** brak planu, który nie łamie istniejącego PROMISE/BHP/SPOF na 100%. Guard odmawia etykiety SAFE i CONDITIONAL.
- **Wejście do FORCED_PROMISE:** wyłącznie po jawnym potwierdzeniu właściciela wobec ostrzeżenia Guard (`DECISION_OVERRIDE`, patrz §7 Constitution / ODC §3.3). Agent nigdy nie oznacza obietnicy jako FORCED bez tego potwierdzenia — bez potwierdzenia obietnica zostaje INFEASIBLE i się jej nie planuje.
- **Wyjście z FORCED_PROMISE:** obietnica jest zrealizowana, albo renegocjowana z klientem do WINDOW/nowego PROMISE. FORCED nie „cichnie" samo — zawsze podnosi `PROMISE_OVERLOAD` na osi D dopóki nie zostanie zrealizowana lub zamknięta.
- **Histereza:** stan obietnicy jest liczony na nowo przy każdej istotnej zmianie planu (nowy PROMISE, wypadnięcie zasobu, ESTIMATE_MISS) — nie na sztywnym interwale. Nie ma potrzeby histerezy czasowej per-obietnica, bo każda obietnica ma jeden cykl życia (powstanie → realizacja/zamknięcie).

**Reguła braku danych:** jeśli agent nie ma potwierdzonych danych o skill/pojeździe/dostępności wymaganych do oceny (np. nowe zlecenie bez rozpoznanego zakresu), obietnica nie dostaje etykiety SAFE. Domyślna etykieta przy niepewności: **CONDITIONAL_PROMISE** z jawnym zaznaczeniem `INSUFFICIENT_DATA` w karcie — nigdy milczące SAFE.

---

## 3. Oś C — Odporność planu (test jednego ciosu)

| Stan | Definicja |
|---|---|
| **INFEASIBLE** | Nie da się wykonać bez złamania PROMISE, BHP lub fizyki zasobów. |
| **FEASIBLE_BUT_FRAGILE** *(potocznie FRAGILE)* | Da się wykonać — pod warunkiem, że nie wydarzy się żadna zwykła rzecz. |
| **STABLE** | Da się wykonać i firma przeżyje typowe odchylenie (choroba dnia, +2h, materiał +1 dzień). |
| **RESILIENT** | Da się wykonać nawet po jednym typowym zakłóceniu, bez łamania PROMISE. |

### Reguły przejścia

- **Test wejścia:** codziennie przed briefem (krótko) i raz w tygodniu (głęboko) agent uruchamia test jednego ciosu — katalog typowych zakłóceń (kluczowy skill-holder znika 24–48h, bus nie odpala, materiał +1 dzień, task +2h, brak dostępu klienta, awaria poziomu 1–2). Klasa tygodnia = **najgorszy wynik z katalogu, nie średnia**.
- **RESILIENT → STABLE → FRAGILE → INFEASIBLE:** przejście w dół następuje natychmiast po teście, bez okresu obserwacji — to test symulacyjny, nie trend, więc nie wymaga histerezy.
- **Wyjście z FRAGILE w górę:** wymaga realnej zmiany planu (dodana rezerwa, zdjęty WIP, potwierdzony backup zasobu) — nie samego upływu czasu ani „braku incydentu w tym tygodniu".
- **Zasada nadrzędna:** planner nie ma prawa pokazać zielonego koloru dla tygodnia FRAGILE. Zielony = STABLE lub RESILIENT wyłącznie. FRAGILE dostaje kolor ostrzegawczy i jedno zdanie uzasadnienia.

**Reguła braku danych:** jeśli katalog ciosów nie może być w pełni oceniony (np. nowa firma bez historii typowego „ciosu"), stan planu nie może zostać oznaczony STABLE ani RESILIENT — domyślnie **FEASIBLE_BUT_FRAGILE z flagą INSUFFICIENT_DATA**, dopóki nie zbierze się minimum obserwacji (patrz §6).

---

## 4. Oś D — Zdrowie obudowy (Operating Envelope)

| Stan | Definicja |
|---|---|
| **HEALTHY** | W obudowie. Test ciosu RESILIENT/STABLE. Dług nie rośnie. |
| **TIGHT** | Plan trzyma, rezerwa maleje, zbliżamy się do krawędzi. Jeszcze nie gasimy intake. |
| **STRAINED** | Regularnie jemy bufor. Test ciosu wychodzi FRAGILE. Nowy SAFE jest rzadki. |
| **UNSTABLE** | Typowy cios łamie commitments. Zieleń na ekranie jest pozorem. |
| **RECOVERY_REQUIRED** | Nie zwiększamy obciążenia. Oddajemy dług. Właściciel może override'ować → `FORCED_WEEK`. |

### Warunki bycia w obudowie (HEALTHY) — wszystkie jednocześnie

- wąskie skille/ludzie mają rezerwę ≥ minimum postawy,
- istnieje ≥1 absorbująca półdniówka w horyzoncie 5 dni roboczych,
- liczba aktywnych jobów ≤ MAX_CONCURRENT (parametr Policy Profile),
- żadna osoba/bus nie jest jedyną drogą dla >30% nadchodzących PROMISE-godzin (próg startowy — do zatwierdzenia),
- żaden dług z §4.1 nie rośnie 3 tygodnie z rzędu,
- FORCED_PROMISE w oknie 14 dni poniżej progu (parametr Policy Profile),
- test jednego ciosu (oś C) ≥ STABLE.

### Reguły przejścia i histereza

- **Wejście do TIGHT:** złamanie **dowolnego jednego** z warunków obudowy powyżej, gdy pozostałe trzymają.
- **Wejście do STRAINED:** test ciosu (oś C) wychodzi FRAGILE **w dwóch kolejnych tygodniowych pomiarach** (histereza — jeden zły tydzień nie wystarcza, żeby uniknąć skakania HEALTHY↔TIGHT↔HEALTHY co dwa dni).
- **Wejście do UNSTABLE:** typowy cios (nie ekstremalny) łamie ≥2 PROMISE w teście, **potwierdzone przez rzeczywiste zdarzenie lub dwa kolejne testy symulacyjne** — pojedynczy zły wynik testu przy braku potwierdzenia w terenie zatrzymuje się na STRAINED.
- **Wejście do RECOVERY_REQUIRED:** UNSTABLE utrzymuje się przez okres obserwacji (parametr Policy Profile, propozycja startowa: 2 tygodnie) **lub** zdarzenie krytyczne (≥2 PROMISE realnie złamane jednocześnie).
- **Wyjście w górę wymaga zawsze:** (a) realnej zmiany, nie samego upływu czasu — spłaty długu, zamknięcia WIP, oddania FLEX; (b) minimalnego okresu utrzymania nowego, lepszego stanu (propozycja: 1 pełny tygodniowy cykl) zanim system podniesie klasyfikację — to zapobiega efektowi „jeden dobry tydzień i już STABILITY".
- **RECOVERY_REQUIRED → niżej:** nigdy automatycznie. Wymaga jawnej rekomendacji agenta ("okres GROWTH/PEAK dobiegł końca, rekomendacja: N tygodni RECOVERY_POSTURE") i zatwierdzenia właściciela. Patrz Constitution §6 (GROWTH musi mieć `exit_condition`).

### Co robi każdy stan z niższymi warstwami (wiązanie stan → progi)

| Stan D | Efekt na Guard (oś B) | Efekt na WIP | Efekt na Change Budget |
|---|---|---|---|
| HEALTHY | Normalne progi | Normalny limit | Normalny |
| TIGHT | Guard częściej CONDITIONAL | Bez zmian | Bez zmian |
| STRAINED | Guard częściej CONDITIONAL, karta tygodnia obowiązkowa | Bez zmian | Ciaśniejszy |
| UNSTABLE | Brak nowych SAFE_PROMISE. Min. rezerwa rośnie (np. 15%→25%, parametr Policy Profile). Intake na skill-SPOF = OWNER | WIP cap −1 | Freeze kosmetyki |
| RECOVERY_REQUIRED | Nowy intake = CONDITIONAL lub INFEASIBLE wprost | Domykać, nie otwierać | Freeze poza 1–3 z drabiny wartości |

**Zasada:** Health (warstwa 7) nigdy nie podejmuje decyzji operacyjnej dnia (to ODC). Zmienia wyłącznie progi niższych warstw, które właściciel wcześniej podpisał w Policy Profile.

**Reguła braku danych:** dla nowej firmy bez historii — system nie zakłada HEALTHY. Startowy stan to `INSUFFICIENT_DATA` (patrz §6), traktowany operacyjnie jak TIGHT (ostrożniejsze progi Guard), dopóki nie zbierze się minimum obserwacji do oceny testu ciosu i długu.

### 4.1 Dług operacyjny — wejście do rachunku stanu D

| Dług | Rośnie gdy | Spłaca się przez |
|---|---|---|
| FLEXIBILITY_DEBT | Soboty, zostawanie, skoki | Oddane wolne, lżejszy tydzień |
| REWORK_DEBT | Poprawki jadą za nowymi płatnymi jobami | Slot QA w rezerwie |
| PROMISE_DEBT | Ten tydzień uratowany ciasnym następnym | Mniej nowych PROMISE, więcej WINDOW |
| RESOURCE_DEBT | Bus/narzędzie na styk, bez serwisu | Wyjęty dzień zasobu na serwis |
| PLANNING_DEBT / WIP | Za dużo otwartych budów naraz | Domykać, nie otwierać |

Dług rosnący 3 tygodnie z rzędu = jeden z warunków wyjścia z HEALTHY (patrz wyżej).

---

## 5. Postawa firmy jako modyfikator progów (nie stan systemu)

Postawa (STABILITY / GROWTH / CASH_PROTECTION / QUALITY_FIRST / **RECOVERY_POSTURE** / PEAK_SEASON) jest wyborem właściciela, a nie wynikiem pomiaru. Nie ma "wejścia" ani "wyjścia" w sensie automatycznym — zmienia ją wyłącznie decyzja OWNER, każdorazowo z trzema polami (`started_at`, `review_at`, `exit_condition`, patrz Constitution §5–6).

**Różnica względem osi D:** RECOVERY_POSTURE to świadomy wybór "zwalniamy tempo, oddajemy dług" — może być ogłoszony, gdy stan D jest wciąż HEALTHY (prewencyjnie). RECOVERY_REQUIRED to wymuszony wynik pomiaru na osi D — właściciel może go zignorować tylko przez jawny `FORCED_WEEK`, logowany jak każdy override.

Rekomendacja agenta po zakończeniu okresu GROWTH/PEAK zawsze podaje aktualny stan osi D i C przed zaproponowaniem następnej postawy — nigdy nie wraca do STABILITY automatycznie, jeśli wiszą długi (§4.1).

---

## 6. INSUFFICIENT_DATA — reguła wspólna dla wszystkich czterech osi

System nie ma prawa udawać pewności, której nie ma. Ogólna zasada:

1. Gdy dane wymagane do oceny stanu na danej osi są niepełne, nieaktualne lub sprzeczne, system nie wybiera "optymistycznego domyślnego" stanu.
2. Domyślne zachowanie przy niedostatku danych na każdej osi to **stan bezpieczniejszy o jeden stopień** niż najbardziej optymistyczny możliwy wynik (np. brak historii testu ciosu → nie RESILIENT/STABLE, tylko FRAGILE z flagą).
3. Karta tygodnia/dnia pokazuje osobno `INFORMATION_QUALITY` — udział założeń potwierdzonych vs. przyjętych na wiarę — niezależnie od samego stanu. To nie jest confidence modelu, to jakość wejścia.
4. Dla nowej firmy (brak historii): system jawnie się do tego przyznaje właścicielowi zamiast milcząco zakładać typowe progi branżowe. Minimalny okres zbierania danych przed pierwszą pełnoprawną oceną osi C i D — parametr do ustalenia w Policy Profile (propozycja startowa: 4–6 tygodni operacji).

---

## 7. Zasady histerezy — wspólne parametry do ustalenia w Policy Profile

Żeby uniknąć skakania między stanami co kilka dni, każde przejście **w dół** (pogorszenie) może być natychmiastowe przy twardym zdarzeniu (np. realnie złamany PROMISE), ale każde przejście **w górę** (poprawa) wymaga:

- minimalnego okresu utrzymania lepszego wyniku (propozycja: 1 pełny cykl tygodniowy),
- oraz braku otwartego długu operacyjnego rosnącego w tym okresie.

Konkretne liczby (ile tygodni, ile epizodów, jakie progi procentowe) **nie są tu rozstrzygane** — to zadanie Company Policy Profile. Ta macierz definiuje tylko kształt reguły: że histereza musi istnieć, i że jest asymetryczna (łatwiej spaść, trudniej wrócić) — co jest zamierzone, bo koszt fałszywego "wszystko OK" jest wyższy niż koszt fałszywego ostrzeżenia.

---

## 8. Powiązanie z pamięcią operacyjną (Learning)

Wzorce leżące u podstaw ocen na osiach B, C, D (np. "Peter historycznie zaniża estymaty o 20%") podlegają memory decay niezależnie od tej macierzy:

- 60–90 dni bez powtórzenia → waga spada o połowę; po dwóch okresach znika z planera, zostaje w statystyce.
- Incydent BHP i FORCED_PROMISE gasną wolniej.
- Wzorzec nie zmienia przyszłego zachowania systemu, dopóki nie ma minimum N niezależnych epizodów (propozycja: 4, nierozłącznych czasowo) lub potwierdzenia przez właściciela.

Te parametry (N, okres półtrwania) należą do Company Policy Profile — tu ustalona jest tylko zasada, że próg musi istnieć i być jawny.

---

## 9. Do rozstrzygnięcia z właścicielem (parametry tej macierzy)

- Długość okresu obserwacji przed RECOVERY_REQUIRED (propozycja: 2 tygodnie UNSTABLE).
- Minimalny okres utrzymania lepszego stanu przed podniesieniem klasyfikacji (propozycja: 1 cykl tygodniowy).
- Próg % PROMISE-godzin pod jedną osobą/busem kwalifikujący jako SPOF (propozycja: 30%).
- Minimalny okres zbierania danych dla nowej firmy przed pierwszą pełną oceną osi C/D (propozycja: 4–6 tygodni).
- Czy `INSUFFICIENT_DATA` powinno być widoczne właścicielowi jako osobna etykieta, czy tylko wpływać cicho na progi.

*Koniec State & Transition Matrix v1.0. Kolejny krok: Company Policy Profile z konkretnymi liczbami dla powyższych progów.*
