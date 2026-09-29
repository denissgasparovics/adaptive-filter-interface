# Lietotāja darbību modelis un adaptācijas slieksnis

Šajā dokumentā ir aprakstīta pāreju matrica un adaptācijas lēmuma aprēķins adaptīvam filtru interfeisam personāla datu pārvaldībai.

## U1: matrica no dotā žurnāla

### Darbību kopa noliktavas terminālī

| Kods | Darbība |
| --- | --- |
| S | Skenēt preci |
| P | Pārvietot |
| C | Pārbaudīt atlikumu |
| N | Norakstīt |

**Žurnāls ar 30 darbībām:**

```text
S C S C S C S P S C S C S C N C S C S C S P S C S C S C S C
```

### 1. Saskaitītās pārejas

| No \\ Uz | S | C | P | N | Rindā kopā |
| --- | ---: | ---: | ---: | ---: | ---: |
| S | 0 | 12 | 2 | 0 | 14 |
| C | 11 | 0 | 0 | 1 | 12 |
| P | 2 | 0 | 0 | 0 | 2 |
| N | 0 | 1 | 0 | 0 | 1 |

Pārbaude: skaitījumu kopsumma ir $14 + 12 + 2 + 1 = 29$.

### 2. Pāreju varbūtības

| No \\ Uz | S | C | P | N | Summa |
| --- | ---: | ---: | ---: | ---: | ---: |
| S | 0 | 0,857 | 0,143 | 0 | 1,000 |
| C | 0,917 | 0 | 0 | 0,083 | 1,000 |
| P | 1,000 | 0 | 0 | 0 | 1,000 |
| N | 0 | 1,000 | 0 | 0 | 1,000 |

Pārbaude: visu rindu summas ir 1.

### 3. Rindu ticamība

Kritērijs: ja $n \geq 5$, datu pietiek lēmumiem; ja $n < 5$, datu ir par maz.

| Rinda | $n$ | Vai pietiek? | Pamatojums |
| --- | ---: | --- | --- |
| S | 14 | Jā | $14 \geq 5$ |
| C | 12 | Jā | $12 \geq 5$ |
| P | 2 | Nē | $2 < 5$ |
| N | 1 | Nē | $1 < 5$ |

## U2: prognoze un ietaupījums

Ja lietotājs tikko pabeidza darbību **C** (pārbaudīja atlikumu), visdrīzāk nākamā būs darbība **S** (skenēt preci) ar varbūtību **91,7 %**.

Sistēma var iepriekš sagatavot ar darbību S saistīto informāciju. Ja tas ietaupa vienu mentālo operatoru, tad ietaupījums vienā pārejā ir 1,35 s.

| Rādītājs | Aprēķins |
| --- | ---: |
| Ietaupījums vienā pārejā | 1,35 s |
| Pārejas reižu skaits dienā (novērtējums) | 12 |
| Ietaupījums dienā | 16,2 s |
| Ietaupījums gadā (240 darba dienas) | 64,8 min |

## U3: projekta pāreju matrica

### Projekts un darbību kodi

| Lauks | Vērtība |
| --- | --- |
| Projekts | Adaptīvs filtru interfeiss personāla datu pārvaldībai |
| Komanda | Deniss Gasparovičs |
| Žurnāla garums $n$ | 30 |
| Pāreju skaits | $n - 1 = 29$ |

| Kods | Darbība |
| --- | --- |
| T | Atvērt darbinieku datu tabulu |
| I | Ievadīt vai mainīt filtra izteiksmi |
| F | Izpildīt filtru |
| A | Izmantot adaptīvo filtra šablonu |

### Skaitījumi

| No \\ Uz | T | I | F | A | Rindā kopā |
| --- | ---: | ---: | ---: | ---: | ---: |
| T | 0 | 1 | 0 | 0 | 1 |
| I | 0 | 0 | 11 | 0 | 11 |
| F | 0 | 11 | 0 | 3 | 14 |
| A | 0 | 0 | 3 | 0 | 3 |

### Varbūtības

| No \\ Uz | T | I | F | A | Summa |
| --- | ---: | ---: | ---: | ---: | ---: |
| T | 0 | 1,000 | 0 | 0 | 1,000 |
| I | 0 | 0 | 1,000 | 0 | 1,000 |
| F | 0 | 0,786 | 0 | 0,214 | 1,000 |
| A | 0 | 0 | 1,000 | 0 | 1,000 |

Pārbaude: skaitījumu kopsumma ir 29 un visu rindu summas ir 1.

## U4: adaptācijas slieksnis

Adaptācija ir izdevīga, kamēr sagaidāmā lietderība ir pozitīva:

$$
EU = p \times G - (1 - p) \times C > 0
$$

Lūzuma punkts jeb adaptācijas slieksnis ir:

$$
p^* = \frac{C}{G + C}
$$

kur $G$ ir ieguvums sekundēs, ja prognoze ir pareiza, $C$ ir zaudējums sekundēs, ja prognoze ir nepareiza, un $p$ ir varbūtība no pāreju matricas.

### 1. Adaptācijas varianti

| Variants   | Ko sistēma izdara | Lietotāja darbība kļūdainas prognozes gadījumā |
|------------| --- | --- |
| A - drošs  | Parāda ieteikumu par nākamo iespējamo darbību, nemainot interfeisa izkārtojumu. | Ignorē ieteikumu vai aizver to ar vienu klikšķi. |
| B - riskants | Automātiski pārkārto filtru interfeisu un izceļ filtra rediģēšanas elementu kā nākamo ieteicamo darbību. | Atjauno iepriekšējo interfeisa stāvokli. |

### 2. KLM operatori

Atgādne: $M = 1{,}35$ s, $K = 0{,}28$ s, $P = 1{,}10$ s, $H = 0{,}40$ s un klikšķis = $0{,}20$ s.

| Lielums | Operatori | Kopā, s |
| --- | --- | ---: |
| $G$ | M | 1,35 |
| $C$ variantam A | Klikšķis | 0,20 |
| $C$ variantam B | M + P + klikšķis | 2,65 |

### 3. Slieksnis un lēmums

| Variants     | $G$ | $C$ | $p^* = C/(G+C)$ | Varbūtība $p$ no matricas |
|--------------| ---: | ---: | ---: | ---: |
| A - drošs    | 1,35 s | 0,20 s | 0,129 | 0,786 |
| B - riskants | 1,35 s | 2,65 s | 0,6625 | 0,786 |

Abiem variantiem izmērītā varbūtība $p = 78{,}6\%$ pārsniedz aprēķināto slieksni $p^*$. Tāpēc pēc sagaidāmās lietderības kritērija ir attaisnojams gan drošais A variants, gan riskantais B variants.

Ja varbūtība samazinātos par 0,2, tā būtu $p = 58{,}6\%$. Drošajam A variantam tā joprojām pārsniegtu slieksni 12,9 %, bet riskantajam B variantam 58,6 % būtu mazāk par 66,25 % slieksni. Tāpēc A variants joprojām būtu attaisnojams, bet B variants vairs nebūtu.

### 4. Minimālais novērojumu skaits

Minimālais novērojumu skaits ir $n = 5$. Sistēma sāk adaptēties tikai tad, ja konkrētajai darbībai ir vismaz pieci novērojumi. Ja novērojumu ir mazāk, pārejas varbūtība var būt nestabila un daži novērojumi var nesamērīgi ietekmēt rezultātu.