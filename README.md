<img src="assets/beeldmerk.svg" alt="" width="64" height="64">

# Stappenplan Energiehubs als Claude-skill

**Versie 3.0.3** · inhoud: Stappenplan Energiehubs versie 3.0 (energiehubs.nl, december 2026) · [wijzigingen](CHANGELOG.md)

*English summary: see [English](#english) below.*

## In het kort

**Wat is een skill?** Een soort spiekbriefje voor een AI-assistent zoals Claude. Hierin staat het Stappenplan Energiehubs. De assistent weet dan precies wat erin staat en hoeft niet te gokken.

**Hoe werk je ermee?** Download het bestand `stappenplan-energiehubs.skill` bij [Releases](../../releases/latest) en zet het in Claude, bij Instellingen › Skills. Daarna stel je gewoon je vraag, bijvoorbeeld *"Wij zijn met vijf bedrijven, wat is onze volgende stap?"* Claude pakt het spiekbriefje er zelf bij.

**Wat heb je eraan?** Antwoorden die kloppen met wat op energiehubs.nl staat, met de juiste stap, taak en link erbij. Je hoeft niet zelf alles door te lezen. En de skill is openbaar: iedereen mag hem gebruiken.

**Werkt het ook in ChatGPT?** Ja, als je een zakelijk abonnement hebt (Business, Enterprise of Edu): ChatGPT gebruikt hetzelfde soort skills. Zie [Installeren](#installeren).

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
- de **oriëntatie-check** (wizard) bij taak 0.1: twee vragen over je situatie en 14 uitslagen, met de stap waar je instapt, wat je eerst doet, wat je leest en welke tools helpen. De rode draad: wat kun je zelf doen, en wanneer ga je samenwerken? Claude neemt de check af als gesprek.

## Installeren

Download `stappenplan-energiehubs.skill` bij de nieuwste [release](../../releases/latest).

**Claude (web en desktop-app).** Ga naar Instellingen, onderdeel Skills, en upload het bestand. Zie je die optie niet, dan staan skills voor jouw account nog uit; in een organisatie regelt de beheerder dat.

**ChatGPT.** Skills werken ook in ChatGPT, voorlopig alleen bij Business, Enterprise, Healthcare en Edu. Kies in ChatGPT bij Skills voor toevoegen en upload vanaf je computer (zie de [uitleg van OpenAI](https://help.openai.com/en/articles/20001066-skills-in-chatgpt)). Een `.skill`-bestand is een zip; hernoem het zo nodig naar `stappenplan-energiehubs.zip`. Wij hebben de skill vooral in Claude getest.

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
    └── wizard.md               oriëntatie-check: vragen en uitslagen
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

`SKILL.md` wordt met de hand bijgehouden. `references/wizard.md` bouw je met `python scripts/build_wizard.py` uit `scripts/wizard.json` (de uitwerking van de check), na `build_skill.py`. Wijzigingen staan in [CHANGELOG.md](CHANGELOG.md).

## Versies

Het versienummer heeft de vorm **3.0.x**:

- **3.0** is de versie van het stappenplan op energiehubs.nl waarop de skill is gebaseerd. Zolang de skill op stappenplan versie 3.0 is gebaseerd, begint het versienummer met 3.0.
- **x** telt de verbeteringen aan de skill zelf: betere instructies, aanvullingen zoals de oriëntatie-check, of lessen uit het gebruik.

Verschijnt er een nieuwe versie van het stappenplan op de website, dan volgt de skill: bij stappenplan 3.1 wordt het 3.1.0. Elke versie staat als [release](../../releases) met het bijbehorende `.skill`-bestand.

## Let op

Deze skill is een momentopname. Regels en producten van netbeheerders veranderen snel; [energiehubs.nl/stappenplan](https://energiehubs.nl/stappenplan) is altijd leidend. Claude kan fouten maken: controleer belangrijke beslissingen bij je netbeheerder, adviseur of procesregisseur.

Zie je iets wat niet klopt in het stappenplan? Laat het weten via de feedbackknop op [energiehubs.nl/stappenplan](https://energiehubs.nl/stappenplan) of via [info@energiehubs.nl](mailto:info@energiehubs.nl).

## Licentie

[![CC BY-SA 4.0](https://img.shields.io/badge/licentie-CC%20BY--SA%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by-sa/4.0/deed.nl)

Deze repository valt onder [Creative Commons Naamsvermelding-GelijkDelen 4.0 Internationaal (CC BY-SA 4.0)](https://creativecommons.org/licenses/by-sa/4.0/deed.nl). Je mag de skill en de inhoud vrij gebruiken, delen en aanpassen, ook commercieel, als je:

- **de bron vermeldt**: Stappenplan Energiehubs, Kennisplatform Energiehubs, met een link naar https://energiehubs.nl/stappenplan en naar de licentie, en aangeeft wat je hebt veranderd;
- **gelijk deelt**: deel je een aangepaste versie, dan doe je dat onder dezelfde licentie. Zo blijft het stappenplan altijd openbaar.

Naam en logo van het Kennisplatform Energiehubs vallen niet onder de licentie. De volledige tekst staat in [LICENSE](LICENSE).

## Over het Kennisplatform Energiehubs

Het [Kennisplatform Energiehubs](https://energiehubs.nl) helpt ondernemers, overheden en adviseurs op weg met praktische kennis, tools en voorbeelden over energiehubs. Een initiatief van het Ministerie van Economische Zaken en Klimaat, Rijksdienst voor Ondernemend Nederland (RVO), Netbeheer Nederland en het Programma Verduurzaming Bedrijventerreinen (PVB).

---

## English

This repository contains the [Stappenplan Energiehubs](https://energiehubs.nl/stappenplan) (energy hub roadmap) of the Dutch Kennisplatform Energiehubs, packaged as a skill for [Claude](https://claude.ai). With the skill installed, Claude knows the complete roadmap: every step, every checklist item and the guidance that goes with it. It answers in the language of your question and links to the relevant pages on energiehubs.nl. The content itself is in Dutch.

An energy hub is a group of businesses, often on a business park, that share grid capacity and coordinate how they generate, store and use electricity. In the Netherlands this is one of the main answers to grid congestion.

**Version.** 3.0.3. The version number follows the roadmap: 3.0 is the version of the Stappenplan on energiehubs.nl that the skill is based on, and the last number counts improvements to the skill itself. A new roadmap version on the website (for example 3.1) restarts the count (3.1.0).

**What's included.** Version 3.0 of the roadmap, as published on energiehubs.nl on December 8, 2026:

- 10 steps in 5 phases: Orientation (0), Exploration (1–3), Plan & Design (4–5), Realization (6–7) and Operation (8–9)
- 187 checklist items: a general checklist for every step and, from step 3 onward, additional tasks per solution type: group transmission agreement (GTO), group capacity restriction contract (G-CSC), closed distribution system, cable pooling and direct line
- for each step: the goal, when the step is complete, and practical notes
- for each task: an explanation, how to do it, which experts can help, tips and warnings, and related tools and articles
- a reading guide, a comparison table of the solution types and an overview of roles
- the orientation check (wizard): two questions about your situation and 14 outcomes, each with the step to start at, first actions, reading list and tools. Its common thread: what can you do on your own, and when should you team up? Claude runs the check as a conversation.

**Example questions.** "We are eight companies and just finished the analysis. What is our next step?" · "Make a task list for step 4 if we go for a GTO." · "What is the difference between cable pooling and a direct line?"

**Installation.** Download `stappenplan-energiehubs.skill` from the latest [release](../../releases/latest). In Claude (web or desktop app), upload it under Settings → Skills. In Claude Code, copy the folder `stappenplan-energiehubs/` to `~/.claude/skills/`. ChatGPT supports the same skill format on Business, Enterprise, Healthcare and Edu plans: upload it under Skills (rename the file to `.zip` if needed). We have mainly tested the skill in Claude.

**Please note.** The skill is a snapshot. Grid operator rules and products change quickly, so [energiehubs.nl/stappenplan](https://energiehubs.nl/stappenplan) is always leading. Claude can make mistakes: check important decisions with your grid operator, advisor or process manager. Feedback is welcome at [info@energiehubs.nl](mailto:info@energiehubs.nl).

**License.** This repository is licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). You may use, share and adapt it, also commercially, as long as you credit "Stappenplan Energiehubs, Kennisplatform Energiehubs" with a link to energiehubs.nl/stappenplan, and share adapted versions under the same license. The name and logo of the Kennisplatform Energiehubs are not covered by the license.

**About.** The Kennisplatform Energiehubs helps entrepreneurs, governments and advisors with practical knowledge, tools and examples on energy hubs. It is an initiative of the Dutch Ministry of Economic Affairs and Climate Policy, the Netherlands Enterprise Agency (RVO), Netbeheer Nederland and the Programma Verduurzaming Bedrijventerreinen (PVB). [About us (EN)](https://energiehubs.nl/en-en/knowledge-platform-energyhubs)
