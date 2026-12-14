# Coding by the language model

Recommendations of claude-opus-5-5, then claude-sonnet-5-5 (the strongest that coded each work; protocol/model.toml, prompt protocol/model-prompt.md), runs 2026-11-13T1830, 2026-11-13T1837, 2026-11-13T1857, 2026-11-13T1907, 2026-11-13T1916, 2026-11-14T1241, 2026-11-14T1356, 2026-12-14T0336, 2026-12-14T0337, 2026-11-13T1830b, 2026-11-13T1837b; computed by `scripts/model_code.py ingest`. **Recommendations, not results**: a reader decides (protocol § 5, pilotage review/105).

- Works coded: 1785; failed requests: {'refusal': 1}; texts that are not the work (`no` or `unsure`): 20
- Values outside the codebook, dropped: {'extensions.how: value outside the codebook': 7, 'question missing': 1, 'domain: value outside the codebook': 1}
- Quotations found verbatim in the body (whitespace, case and hyphenation aside): 11881 of 12049 (98.6 %)
- Tokens: 35,232,533 input, 19,508,055 read from the cache, 59,295 written to it, 2,138,071 output; cost at the prices of protocol/model.toml: 56.99 dollars

## Engagement recommended, by stratum

| stratum | E0 | E1 | E2 | E3 | E4 | E5 | unknown |
|---|---|---|---|---|---|---|---|
| A | 212 | 229 | 150 | 143 | 269 | 4 | 0 |
| B | 204 | 215 | 97 | 50 | 94 | 1 | 0 |
| D | 22 | 12 | 9 | 35 | 39 | 0 | 0 |

## Against the script's rules

Rows: the script's recommendation; columns: the model's. The script's E0 means no occurrence of SOSA/SSN in the body; E1, named only in background sections.

| script | E0 | E1 | E2 | E3 | E4 | E5 | unknown |
|---|---|---|---|---|---|---|---|
| E0 | 147 | 7 | 0 | 1 | 1 | 0 | 0 |
| E1 | 1 | 34 | 6 | 0 | 2 | 0 | 0 |

## Texts the model does not take for the work

To check (wrong PDF, front matter, proceedings):

- `openalex:W2945277624` (unsure): Applying Evaluation Criteria to Ontology Modules.
- `openalex:W2963607264` (unsure): Conférence Nationale d'Intelligence Artificielle Année 2017
- `openalex:W3086008622` (no): Short Papers of the 8th Conference on Cloud Computing Conference, Big Data & Emerging Topics (JCC-BD&ET 2020)
- `openalex:W3120061314` (unsure): La centralité des ontologies, du Web Sémantique des utilisateurs au Web Sémantique des objets
- `openalex:W3129698675` (no): Middleware Solutions for Wireless Internet of Things
- `openalex:W3162839248` (unsure): End-User Development in the Internet of Things
- `openalex:W4206701980` (no): Russian Supercomputing Days: Proceedings of the International Conference. September 21–22, 2020
- `openalex:W4212764240` (no): State-of-the-Art Sensors Technology in Spain 2017
- `openalex:W4226148669` (unsure): Process Mining Workshops
- `openalex:W4254403118` (no): Communication Papers of the 2019 Federated Conference on Computer Science and Information Systems
- `openalex:W4283398549` (no): Proceedings of the 29th EG-ICE International Workshop on Intelligent Computing in Engineering
- `openalex:W4311148875` (unsure): Multi-Level Visual Tours of Weather Linked Data
- `openalex:W4382997491` (unsure): Concepts and Design Thinking Innovation Addressing the Global Financial Needs: The INFINITECH Way Foundations
- `openalex:W4383499536` (no): Short Papers of the 11th Conference on Cloud Computing Conference, Big Data & Emerging Topics (JCC-BD&ET 2023)
- `openalex:W4396874574` (unsure): 
- `openalex:W4400235824` (no): Advances in Intelligent Sensors and IoT Solutions
- `openalex:W7137727602` (no): Smart Cities
- `openalex:W7211923623` (unsure): Advances and Challenges in Software Architecture for IoT-based Smart Computing in Environmental Applications: A Review
- `openalex:W7217177120` (unsure): Proceedings of the Joint Ontology Workshops 2018 Episode IV: The South African Spring
- `s2orc:208086021` (unsure): Manual of Digital Earth
