# Scoping figures of the candidate corpus

Harvest `2026-11-07T1337` (OpenAlex, forward citations of the seeds in `protocol/seeds.toml`). No screening yet: these are **candidates**, not included studies.

- Candidate records: 2765; linked to another OpenAlex record of their work (scripts/dedupe.py): 25; **distinct candidate works: 2740**, which the figures below count
- By seed group: lineage only 1658 (60.5 %), 2017+ only 825 (30.1 %), lineage and 2017+ 257 (9.4 %)
- With an abstract in OpenAlex: 2106 (76.9 %)
- With a DOI: 2441 (89.1 %)
- Retracted: 1
- Naming SOSA or SSN in the title: 22 (0.8 %); in the title or abstract: 165 (6.0 %)
- Likely secondary studies (survey, review, state of the art, systematic, mapping study, bibliometric in the title): 128 (4.7 %)
- Records sharing a normalised title with another record (before duplicate resolution): 47

## Strata (review/101; stratum D, found by full-text search, is not harvested yet)

| stratum | works | diamond | gold | hybrid | green | bronze | closed | unknown | open access |
|---|---|---|---|---|---|---|---|---|---|
| A: cites a 2017+ seed | 1082 | 109 | 194 | 164 | 268 | 39 | 308 | 0 | 71.5 % |
| B: lineage seeds only, 2018+ | 747 | 68 | 123 | 70 | 170 | 23 | 293 | 0 | 60.8 % |
| C: lineage seeds only, before 2018 | 911 | 38 | 85 | 22 | 257 | 44 | 465 | 0 | 49.0 % |

## Per seed

| seed | role | citing works | citing this seed only |
|---|---|---|---|
| ssn-xg-report-2011 | lineage | 216 | 135 |
| sso-2010 | lineage | 152 | 62 |
| compton-2012 | lineage | 1660 | 1297 |
| cox-2017-oosf | lineage | 56 | 25 |
| w3c-rec-2017 | core | 147 | 95 |
| w3c-rec-2017-hal | variant | 24 | 21 |
| janowicz-2019 | core | 641 | 368 |
| janowicz-2018-ssrn | variant | 39 | 14 |
| haller-2019 | core | 374 | 205 |
| taylor-2019-revamped | core | 27 | 16 |

## By year and seed group

| year | lineage only | lineage and 2017+ | 2017+ only | total |
|---|---|---|---|---|
| 2010 | 1 | 0 | 0 | 1 |
| 2011 | 22 | 0 | 0 | 22 |
| 2012 | 64 | 0 | 1 | 65 |
| 2013 | 90 | 2 | 0 | 92 |
| 2014 | 133 | 1 | 1 | 135 |
| 2015 | 180 | 0 | 2 | 182 |
| 2016 | 204 | 1 | 4 | 209 |
| 2017 | 217 | 4 | 5 | 226 |
| 2018 | 182 | 10 | 26 | 218 |
| 2019 | 130 | 27 | 56 | 213 |
| 2020 | 92 | 34 | 73 | 199 |
| 2021 | 88 | 34 | 97 | 219 |
| 2022 | 60 | 32 | 98 | 190 |
| 2023 | 55 | 28 | 96 | 179 |
| 2024 | 52 | 35 | 114 | 201 |
| 2025 | 50 | 25 | 101 | 176 |
| 2026 | 38 | 24 | 149 | 211 |

## By OpenAlex type

| type | works | share |
|---|---|---|
| article | 1161 | 42.4 % |
| conference-paper | 1055 | 38.5 % |
| dissertation | 207 | 7.6 % |
| book-chapter | 152 | 5.5 % |
| preprint | 80 | 2.9 % |
| review | 29 | 1.1 % |
| book | 28 | 1.0 % |
| other | 8 | 0.3 % |
| data-paper | 5 | 0.2 % |
| conference-abstract | 3 | 0.1 % |
| paratext | 3 | 0.1 % |
| reference-entry | 3 | 0.1 % |

## By language

| language | works | share |
|---|---|---|
| en | 2572 | 93.9 % |
| fr | 99 | 3.6 % |
| de | 19 | 0.7 % |
| es | 15 | 0.5 % |
| pt | 11 | 0.4 % |
| el | 8 | 0.3 % |
| ru | 4 | 0.1 % |
| id | 2 | 0.1 % |

## By OpenAlex domain (primary topic)

| domain | works | share |
|---|---|---|
| Physical Sciences | 2433 | 88.8 % |
| Social Sciences | 196 | 7.2 % |
| Health Sciences | 59 | 2.2 % |
| Life Sciences | 49 | 1.8 % |
| (none) | 3 | 0.1 % |

## By OpenAlex field (primary topic)

| field | works | share |
|---|---|---|
| Computer Science | 1931 | 70.5 % |
| Engineering | 409 | 14.9 % |
| Social Sciences | 116 | 4.2 % |
| Environmental Science | 70 | 2.6 % |
| Business, Management and Accounting | 43 | 1.6 % |
| Agricultural and Biological Sciences | 42 | 1.5 % |
| Health Professions | 39 | 1.4 % |
| Medicine | 20 | 0.7 % |
| Decision Sciences | 16 | 0.6 % |
| Arts and Humanities | 14 | 0.5 % |
| Neuroscience | 7 | 0.3 % |
| Mathematics | 5 | 0.2 % |
| Earth and Planetary Sciences | 5 | 0.2 % |
| Psychology | 5 | 0.2 % |
| Physics and Astronomy | 4 | 0.1 % |

## By OpenAlex subfield (primary topic)

| subfield | works | share |
|---|---|---|
| Artificial Intelligence | 1256 | 45.8 % |
| Information Systems | 242 | 8.8 % |
| Computer Networks and Communications | 231 | 8.4 % |
| Computer Vision and Pattern Recognition | 125 | 4.6 % |
| Industrial and Manufacturing Engineering | 113 | 4.1 % |
| Building and Construction | 107 | 3.9 % |
| Electrical and Electronic Engineering | 75 | 2.7 % |
| Control and Systems Engineering | 68 | 2.5 % |
| Urban Studies | 46 | 1.7 % |
| Software | 41 | 1.5 % |
| Management, Monitoring, Policy and Law | 38 | 1.4 % |
| Health Information Management | 38 | 1.4 % |
| Geography, Planning and Development | 33 | 1.2 % |
| Plant Science | 32 | 1.2 % |
| Management Information Systems | 31 | 1.1 % |
| Civil and Structural Engineering | 16 | 0.6 % |
| Sociology and Political Science | 16 | 0.6 % |
| Environmental Engineering | 15 | 0.5 % |
| Computer Science Applications | 12 | 0.4 % |
| Information Systems and Management | 11 | 0.4 % |

## Top venues

| venue | works | share |
|---|---|---|
| Lecture notes in computer science | 163 | 5.9 % |
| (none) | 106 | 3.9 % |
| Sensors | 75 | 2.7 % |
| CEUR Workshop Proceedings | 68 | 2.5 % |
| theses.fr (ABES) | 67 | 2.4 % |
| HAL | 48 | 1.8 % |
| Semantic Web | 36 | 1.3 % |
| Springer eBooks | 36 | 1.3 % |
| Communications in computer and information science | 35 | 1.3 % |
| arXiv | 33 | 1.2 % |
| Procedia Computer Science | 29 | 1.1 % |
| IEEE Access | 27 | 1.0 % |
| IEEE Internet of Things Journal | 26 | 0.9 % |
| Future Generation Computer Systems | 24 | 0.9 % |
| Journal of Web Semantics | 22 | 0.8 % |
| Advances in intelligent systems and computing | 19 | 0.7 % |
| Journal of Ambient Intelligence and Humanized Computing | 19 | 0.7 % |
| Automation in Construction | 19 | 0.7 % |
| Applied Sciences | 17 | 0.6 % |
| arXiv (Cornell University) | 16 | 0.6 % |
| IEEE World Forum on Internet of Things (WF-IoT) | 16 | 0.6 % |
| Elsevier eBooks | 16 | 0.6 % |
| International Journal of Distributed Sensor Networks | 15 | 0.5 % |
| IFIP advances in information and communication technology | 15 | 0.5 % |
| Sensors and Materials | 15 | 0.5 % |

## Top publishers (host organisation)

| publisher | works | share |
|---|---|---|
| (none) | 756 | 27.6 % |
| Elsevier BV | 324 | 11.8 % |
| Springer Science+Business Media | 322 | 11.8 % |
| Multidisciplinary Digital Publishing Institute | 191 | 7.0 % |
| Institute of Electrical and Electronics Engineers | 176 | 6.4 % |
| Springer Nature | 95 | 3.5 % |
| German Informatics Society | 68 | 2.5 % |
| IOS Press | 64 | 2.3 % |
| Centre pour la Communication Scientifique Directe | 48 | 1.8 % |
| IGI Global | 46 | 1.7 % |
| Association for Computing Machinery | 38 | 1.4 % |
| Springer International Publishing | 35 | 1.3 % |
| arXiv | 33 | 1.2 % |
| Wiley | 32 | 1.2 % |
| Taylor & Francis | 30 | 1.1 % |

## Publishers on the risk list (DOI prefix)

| publisher | works | share |
|---|---|---|
| MDPI | 194 | 7.1 % |

## Author countries (a work counts once per country)

| country | works | share |
|---|---|---|
| DE | 355 | 13.0 % |
| FR | 350 | 12.8 % |
| US | 278 | 10.1 % |
| IT | 264 | 9.6 % |
| GB | 217 | 7.9 % |
| ES | 182 | 6.6 % |
| CN | 182 | 6.6 % |
| AU | 130 | 4.7 % |
| IE | 102 | 3.7 % |
| GR | 98 | 3.6 % |
| IN | 97 | 3.5 % |
| NL | 89 | 3.2 % |
| BE | 77 | 2.8 % |
| AT | 72 | 2.6 % |
| KR | 61 | 2.2 % |

## Changes since the previous harvest (`2026-11-07T0956`)

- Distinct works: 2227 then 2304: 77 added, 0 gone
- Seeds added: cox-2017-oosf; works added that cite only added seeds: 23; the others (54) come from changes in the index between the two harvests

| seed | citing works, 2026-11-07T0956 | citing works, 2026-11-07T1337 |
|---|---|---|
| ssn-xg-report-2011 | 142 | 142 |
| sso-2010 | 131 | 131 |
| compton-2012 | 1421 | 1447 |
| cox-2017-oosf | — | 45 |
| w3c-rec-2017 | 147 | 147 |
| w3c-rec-2017-hal | 0 | 0 |
| janowicz-2019 | 527 | 550 |
| janowicz-2018-ssrn | 36 | 37 |
| haller-2019 | 268 | 282 |
| taylor-2019-revamped | 10 | 10 |

