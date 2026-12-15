# Produktbacklogg – Mynt-sidan

## Datum : 2026-12-03
### Medlem:Barris, Noa, Victor, Ignacio, Khilkhil Frånvarande: Dante Sjuk: Morgan

**Produktmål:** En webbsida (Flask) där användaren kan handla mynt och får ett beräknat totalvärde i vald valuta, baserat på aktuell växelkurs(för silver) genom att webscraping(hitta information direkt från ur websidan HTML).

Webscraping  = "https://www.libertysilver.se/"

---

## Roller och möten

| Roll / möte | Ansvar / regel |
|---|---|

| **Product Owner (PO)** | Uppdaterar och prioriterar backloggen inför nästa tillfälle |
- Khilkhil

| **Scrum Master (SM)** | 15 min avstämning med PO inför varje tillfälle |
- Ignacio

| **Utvecklare** | Arbetar med sprintens stories |
- Victor, Noah, Barris 

| **Daily Scrum** | Max 15 min, utvecklarna: *Vad gjorde jag? Vad gör jag nu? Finns hinder?* |
```
|Vad gjorde jag?|Svar:|
|Vad gör jag nu?|Svar:|
|Finns det hinder?|Svar:|

```

## Tillfällen (7 st)
```
| # | Datum | Tid | Fokus (preliminärt) |
Uppstart: repo, Flask, Trello, backlogg |
|---|---|---|---|
| 1 | 2026-12-03 | kl 10 | Plannering , Trello, backlog | (x)
| 2 | 2026-12-07|kl 10 | Beräkningsfunktion + tester | (x)
| 3 | 2026-12-08 | kl 10| Valuta-webscraping + validering |
| 4 | 2026-12-10|kl 10 | Mynt-sidan (formulär + resultat) |
| 5 | 2026-12-11 |kl 10 | Cache + felhantering |
| 6 | 2026-12-14|kl 10 | Integrationstester, buggfixar |
| 7 | 2026-12-15|kl 10 | Demo, review och retrospektiv |

```
---

## Parametrar (webscraping-anrop / formulär)

| Parameter | Typ | Beskrivning |
|---|---|---|
| `antal` | `int` | Antal mynt |
| `namn` | `str` | Namn på myntet |
| `valuta` | `str` | Valutakod, t.ex. `skilling`, `penning`, `öre`, `dilar`, `mark` |
| `vikt` | `float` | Vikt i gram(silver) |
| `ålder` | `int` | Myntets ålder / årtal(2026) |
| `silver_pris` | `float` | Priset för silver / (tidpunkt: nu, alltså den senaste prisändringen) |

## Beräkning

```
valutaconvert = valuta(växelkurs) × penning
total_värde   = valutaconvert × antal × vikt + ((2026 − ålder) × 10)

```

---

## Backlogg (prioriterad) Tickets

| Prio | ID | Story | MoSCoW | Storlek |
|---|---|---|---|---|
| 1 | MS-01 | Sätta upp Flask-projekt och Git-repo | Must | S |
| 2 | MS-02 | Sätta upp Trello-board (To do / In progress / Done) | Must | S |
| 3 | MS-03 | Implementera beräkningsfunktionen `total_värde` | Must | S |
| 4 | MS-04 | Enhetstester för beräkningen (pytest) | Must | S |
| 5 | MS-05 | Hämta växelkurs från valuta-webscaping | Must | M |
| 6 | MS-06 | Validera inparametrar | Must | M |
| 7 | MS-07 | Mynt-sidan: formulär och resultatvisning | Must | M |
| 8 | MS-08 | Cache för växelkurser | Should | M |
| 9 | MS-09 | Felhantering när hemsidan inte svarar | Should | S |
| 10 | MS-10 | JSON-endpoint `/api/mynt` | Should | M |
| 11 | MS-11 | Integrationstester med mockat webscraping | Should | M |
| 12 | MS-12 | Använda aktuellt år i stället för hårdkodat 2026 | Could | S |
| 13 | MS-13 | Driftsätta sidan på en server | Could | M |

---

## Tickets
---
SPRINT1
### MS-01 – Flask-projekt och repo(x)
*Som utvecklare vill jag ha ett gemensamt Flask-projekt så att alla kan arbeta i samma kodbas.*
- [ ] Repo skapat, alla i teamet har åtkomst
- [ ] `requirements.txt` med Flask (och pytest)
- [ ] Startsidan går att köra lokalt med `flask run`
- [ ] README med instruktioner för att starta projektet

### MS-02 – Trello-board (x)
*Som team vill vi ha en tavla så att vi ser vem som gör vad.*
- [ ] Kolumner: Backlog, To do, In progress, Done
- [ ] Alla stories i denna backlogg finns som kort

### MS-03 – Beräkningsfunktion (x)
*Som användare vill jag få ett totalvärde så att jag vet vad mina mynt är värda.*
- [ ] Funktion `berakna_total_varde(antal, kurs, vikt, alder)` i egen modul
- [ ] Följer formeln ovan
- [ ] Ingen Flask-kod i funktionen (lätt att testa)

### MS-04 – Enhetstester (x)
*Som utvecklare vill jag ha tester så att jag vet att beräkningen stämmer.*
- [ ] Minst 3 testfall med kända svar
- [ ] Test för gränsfall (antal = 0, vikt = 0)
- [ ] Alla tester passerar med `pytest`

---
---
SPRINT2
### MS-05 – Web scraping av källsidan
*Som användare vill jag att värdet bygger på aktuella siffror så att resultatet blir relevant.*
- [ ] Källsidans URL dokumenterad i README
- [ ] Kontrollerat att scraping är tillåten (sidans villkor och `robots.txt`)
- [ ] Sidan hämtas med `requests` och läses med `BeautifulSoup`
- [ ] Rätt HTML-element identifierat (t.ex. via "Inspektera" i webbläsaren) och dokumenterat
- [ ] Funktion som returnerar värdet som `float` för en given valuta
- [ ] Skrapningskoden ligger i en egen modul, skild från beräkningen

### MS-06 – Validering
*Som användare vill jag få tydliga felmeddelanden så att jag förstår vad jag skrivit fel.*
- [ ] `antal` är heltal ≥ 0
- [ ] `vikt` är decimaltal > 0
- [ ] `ålder` är heltal inom rimligt intervall
- [ ] `valuta` är en giltig valutakod
- [ ] Felmeddelande visas på sidan, appen kraschar inte

### MS-07 – Mynt-sidan
*Som användare vill jag fylla i ett formulär så att jag kan räkna ut värdet utan att skriva kod.*
- [ ] Formulär med fälten antal, valuta (dropdown), vikt, ålder
- [ ] Resultatet visas på samma sida efter att formuläret skickats

---
---
Sprint3
### MS-08 – Cache
*Som användare vill jag att sidan svarar snabbt så att jag inte behöver vänta på API:t varje gång.*
- [ ] Växelkurser sparas i cache (t.ex. Flask-Caching eller en enkel dict med tidsstämpel)
- [ ] Cachen gäller en bestämd tid (t.ex. 1 timme)
- [ ] Upprepade anrop med samma valuta, webscraping? 

### MS-09 – Felhantering vid scraping
*Som användare vill jag få ett vänligt meddelande om värdena inte går att hämta.*
- [ ] Timeout på hämtningen
- [ ] Hanterar att elementet saknas (källsidan har ändrat sin HTML)
- [ ] Hanterar att texten inte går att göra om till tal (t.ex. "12,50 kr" → 12.5)
- [ ] Senast cachade värde används om det finns
- [ ] Annars visas ett tydligt felmeddelande
---
---
SPRINT4

### MS-10 – JSON-endpoint
*Som utvecklare vill jag kunna anropa beräkningen via API så att andra program kan använda den.*
- [ ] `GET /api/mynt?antal=..&valuta=..&vikt=..&alder=..`
- [ ] Returnerar JSON med `total_varde` och använd `kurs`
- [ ] Felaktiga parametrar ger statuskod 400 med felmeddelande

### MS-11 – Integrationstester
- [ ] En kopia av källsidans HTML sparas i `tests/` och används i testerna (ingen nätverkstrafik)
- [ ] Test att skrapningen hittar rätt värde i den sparade filen
- [ ] Test av formulärflödet och JSON-endpointen
---
---
SPRINT5
### MS-12 – Dynamiskt år
- [ ] `2026` ersätts med `datetime.date.today().year`

### MS-13 – Driftsättning
- [ ] Sidan nås via en publik URL? Osäker om detta behövs
---
---
SPRINT6
### MS-14 - Slutversion - Projektdokumentation
[ ] Rätta, fixa sista som gruppen anser behöver fixas: BUGGAR, läggas till. Slutversion:Intergration 
[ ] Skapa PowerPoint 6-slides
[ ] Fixa README.md - Hur man startar och använder programmet.

---

## Definition of Done
- Koden är pushad till main-grenen
- Tester skrivna och gröna
- Någon annan i teamet har granskat koden
- Kortet är flyttat till **Done** i Trello

---

## Öppna frågor (till PO)
1. **`ålder`** – är det myntets ålder i år eller tillverkningsår? Formeln `2026 − ålder` fungerar bara om det är **årtal**. Svar: Tillverkining året
2. **`penning`** – vad är grundvärdet som multipliceras med växelkursen? Pris per gram (t.ex. metallpris)? Svar: silverpris/gram 
3. **Enheter** – formeln blandar värde (valuta) med ålderstillägg `× 10`. Ska tillägget också räknas om till vald valuta? Svar: Ja efter man har haft med valutaväxeln(alltså silver per gram(som ändrats i pris))
4. **Cache** – ska den bara gälla växelkurser från webscraping (antagande i MS-08)? Svar: Ja
5. **Testramverk** – pytest eller unittest? (Antagande: pytest) 
Svar: beror på aktuella Python versioner som gruppen har. 
6. **Datum och tider** för de 7 tillfällena behöver fyllas i. Svar: Ja, Avklarat. 

## Sammanfattning - ProductionLog- Sprint 1 
1. **`tickets`**- som blev klara MS- 01-04 
2. **`backlog`**- producerat en allmän backlog för att sen ta tickets ifrån , framtida Scrum Mastern
3. **`Mål`**- Vi ville ha en bas för projectet. Samt skapa projektet med Trello och GitHub -KLAR
4. **`plannering`**- | 1 | 2026-12-03 | kl 10 | Plannering , Trello, backlog | KLAR  


