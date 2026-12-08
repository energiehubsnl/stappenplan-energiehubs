<img src="assets/beeldmerk.svg" alt="" width="64" height="64">

# Stappenplan Energiehubs als Claude-skill

Het [Stappenplan Energiehubs](https://energiehubs.nl/stappenplan) van het Kennisplatform Energiehubs, als skill voor [Claude](https://claude.ai). Met deze skill kent Claude het hele stappenplan: alle stappen, alle checklist-items en de uitleg erbij. Je kunt dan bijvoorbeeld vragen:

- *"We zijn met acht bedrijven en hebben net de analyse gedaan. Wat is onze volgende stap?"*
- *"Maak een takenlijst voor stap 4 als we voor een groepstransportovereenkomst (GTO) gaan."*
- *"Wat is het verschil tussen cable pooling en een directe lijn?"*
- *"Wie doet wat bij een energiehub, en wanneer komt de netbeheerder in beeld?"*

Claude antwoordt op basis van de inhoud van het stappenplan en verwijst naar de pagina's op energiehubs.nl, zodat je verder kunt lezen.

## Wat zit erin

Versie 3.0 van het stappenplan, zoals het op 8 december 2026 op energiehubs.nl stond:

| Fase | Stappen |
| --- | --- |
| Oriënteren | 0 Oriëntatie |
| Verkennen | 1 Initiatief · 2 Groepsvorming · 3 Analyse |
| Plan & Ontwerp | 4 Businessplan · 5 Energiehubbesluit |
| Realiseren | 6 Contract · 7 Implementatie |
| Exploiteren | 8 Operatie · 9 Doorontwikkeling |

- **187 checklist-items**: een algemene checklist per stap, en vanaf stap 3 aanvullende taken per oplossingsrichting: GTO, G-CSC (groepscapaciteitsbeperkingscontract), gesloten systeem, cable pooling en directe lijn
- per stap het doel, *wanneer is deze stap compleet* en *goed om te weten*
- per taak de uitleg, *hoe doe je dit?*, welke experts kunnen helpen, tips en aandachtspunten, tools en artikelen
- de leeswijzer, de vergelijkingstabel van de oplossingsrichtingen en het rollenoverzicht

Nog niet opgenomen: de **oriëntatie-check** (wizard) over wat je zelf kunt doen en wanneer je gaat samenwerken. Die volgt in een volgende versie. Tot die tijd gebruikt de skill de inhoud van stap 0.

## Installeren

Download `stappenplan-energiehubs.skill` bij de nieuwste [release](../../releases/latest).

**Claude (web en desktop-app).** Ga naar Instellingen, onderdeel Skills, en upload het bestand. Zie je die optie niet, dan staan skills voor jouw account nog uit; in een organisatie regelt de beheerder dat.

**Claude Code.** Zet de map `stappenplan-energiehubs/` in je skills-map:

```bash
git clone https://github.com/energiehubsnl/stappenplan-energiehubs.git
```

```bash
cp -r stappenplan-energiehubs/stappenplan-energiehubs ~/.claude/skills/
```

Daarna pakt Claude de skill vanzelf op zodra je een vraag over energiehubs stelt.

## Opbouw van deze repository

```
stappenplan-energiehubs/        de skill
├── SKILL.md                    instructies voor Claude
└── references/                 de inhoud van het stappenplan
    ├── overzicht.md            alle stappen op een rij
    ├── checklist-index.md      alle 187 taken in één tabel
    ├── stap-0-orientatie.md … stap-9-doorontwikkeling.md
    ├── leeswijzer.md
    ├── vergelijking-oplossingsrichtingen.md
    ├── rollen.md
    └── wizard.md               oriëntatie-check (volgt)
scripts/                        de inhoud opnieuw ophalen van energiehubs.nl
```

## Bijwerken

De inhoud komt rechtstreeks van energiehubs.nl. Na een wijziging in het stappenplan haal je alles opnieuw op met Google Chrome en Python 3:

```bash
pip install -r scripts/requirements.txt
```

```bash
python scripts/fetch_live.py /tmp/stappenplan-crawl && python scripts/build_skill.py /tmp/stappenplan-crawl
```

`SKILL.md` en `references/wizard.md` worden met de hand bijgehouden. Wijzigingen staan in [CHANGELOG.md](CHANGELOG.md).

## Let op

Deze skill is een momentopname. Regels en producten van netbeheerders veranderen snel; [energiehubs.nl/stappenplan](https://energiehubs.nl/stappenplan) is altijd leidend. Claude kan fouten maken: controleer belangrijke beslissingen bij je netbeheerder, adviseur of procesregisseur.

Zie je iets wat niet klopt in het stappenplan? Laat het weten via de feedbackknop op [energiehubs.nl/stappenplan](https://energiehubs.nl/stappenplan) of via [info@energiehubs.nl](mailto:info@energiehubs.nl).

## Over het Kennisplatform Energiehubs

Het [Kennisplatform Energiehubs](https://energiehubs.nl) helpt ondernemers, overheden en adviseurs op weg met praktische kennis, tools en voorbeelden over energiehubs. Een initiatief van het Ministerie van Economische Zaken en Klimaat, Rijksdienst voor Ondernemend Nederland (RVO), Netbeheer Nederland en het Programma Verduurzaming Bedrijventerreinen (PVB).

---

*English: a Claude skill containing the full Dutch roadmap for setting up an energy hub (Stappenplan Energiehubs, version 3.0) by the Dutch knowledge platform on energy hubs. Claude answers in the language of your question. [About us (EN)](https://energiehubs.nl/en-en/knowledge-platform-energyhubs)*
