# P1 - Darbinieku saraksta pārvaldība

P1 turpina N1 tēmu *Adaptīvs filtru interfeiss personāla datu pārvaldībai*, izmantojot darbinieku sarakstu kā projekta daļu.

[Projekta repozitorijs](https://github.com/denissgasparovics/adaptive-filter-interface)

## Palaišana

1. Izpakojiet ZIP arhīvu vienā mapē.
2. Atveriet `index.html` tīmekļa pārlūkā. Instalēšana un serveris nav vajadzīgi.
3. Ievadiet komandu un nospiediet **Izpildīt** vai Enter.

Saraksts, darbību vēsture un makro glabājas atmiņā. Pārlādējot lapu, programma atkal sāk ar tukšu sarakstu.

## Komandas

| Komanda | Rezultāts |
|---|---|
| `pievienot Anna Ozola \| IT` | Pievieno darbinieku un piešķir unikālu numuru. Abas teksta vērtības ir obligātas. |
| `saraksts` | Parāda sarakstu ar darbinieku numuriem vai paziņojumu par tukšu sarakstu. |
| `dzest 2` | Dzēš darbinieku ar numuru 2. Der arī komandas forma `dzēst 2`. |

Ja ievade nav derīga, programma paskaidro problēmu un sarakstu nemaina.

## Triādes un atsaukšana

Komandai `pievienot Anna Ozola | IT` atbilst triāde `(PIEVIENOT, "Anna Ozola", "IT")`. Dzēšanas triādes piemērs ir `(DZEST, 2, null)`.

`commands.js` pārbauda komandu un nodod triādi kopīgajai izpildes metodei `#executeOperation`. To izmanto arī makro. Poga **Atsaukt** atceļ pēdējo veiksmīgo izmaiņu. Pievienošanas vēsturē saglabā piešķirto numuru, bet dzēšanas vēsturē saglabā pilnu ierakstu un tā vietu sarakstā. Skatīšana un kļūdas vēsturi nemaina. Saskarnes attēlošana un pogu apstrāde atrodas `ui.js`.

## Makro

1. Nospiediet **Sākt ierakstu**.
2. Izpildiet vismaz divas pievienošanas vai dzēšanas komandas.
3. Nospiediet **Beigt ierakstu**. Saglabātais makro aizstāj iepriekšējo.
4. Nospiediet **Palaist makro**. Katru veiksmīgo soli var atsaukt atsevišķi.

Ieraksta laikā darbības uzreiz maina sarakstu. Saraksta skatīšanu un kļūdas makro nesaglabā. Pievienošana katrā palaišanā piešķir jaunus numurus. Dzēšana izmanto ierakstīto numuru. Ja tas vairs nepastāv, makro apstājas un jau pabeigtos soļus var atsaukt.

## P1 pārbaužu rezultāti

Visas astoņas pārbaudes izpildītas Google Chrome tīmekļa pārlūkā no lokāli atvērta `index.html`.

| Nr. | Pārbaude | Rezultāts |
|---|---|---|
| 1 | Pievienot darbinieku | Izpildīta. Tabulā parādījās darbinieks ar numuru. |
| 2 | Parādīt sarakstu | Izpildīta. Redzami ieraksti un numuri. Tukšam sarakstam redzams paziņojums. |
| 3 | Dzēst esošu darbinieku | Izpildīta. Ieraksts pazuda no tabulas. |
| 4 | Ievadīt nezināmu komandu vai izlaist datus | Izpildīta. Parādījās kļūda un saraksts nemainījās. |
| 5 | Dzēst neesošu darbinieku | Izpildīta. Parādījās kļūda un saraksts nemainījās. |
| 6 | Atsaukt trīs izmaiņas, tostarp dzēšanu | Izpildīta. Atjaunojās sākotnējais saraksts, ieraksta numurs un vieta tabulā. |
| 7 | Ierakstīt divas pievienošanas un palaist makro divreiz | Izpildīta. Katrā palaišanā tika pievienoti divi ieraksti ar jauniem numuriem. Soļus varēja atsaukt atsevišķi. |
| 8 | Palaist makro ar neizpildāmu dzēšanu otrajā solī | Izpildīta. Makro apstājās, trešais solis netika veikts un pirmo soli varēja atsevišķi atsaukt. |

## Izmantotie materiāli un rīki

- Kursa tehniskais uzdevums un tajā dotie komandu un triāžu piemēri.
- ChatGPT (Codex) izmantots programmas koda un README sagatavošanai.
