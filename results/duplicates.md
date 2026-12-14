# Duplicates: one work, one kept record

Computed by `scripts/dedupe.py` over the OpenAlex candidates, the works of stratum D, the Semantic Scholar records (harvest `2026-11-07T1353` and item metadata) and the full texts read (`screening/items.jsonl`); the map is `corpus/duplicate-of.csv` (record → kept record, rule), applied by every analysis through `strata.canonical`. Rules and the choice of the kept record: the header of the script.

- Aliases (a Semantic Scholar record that is an OpenAlex record, by DOI or arXiv DOI): 1799; not duplicates.
- Clusters of distinct records of one work: **280**, 593 records; records linked to a kept one: **313**
- Linked records by kind: Semantic Scholar and OpenAlex 258, within OpenAlex 31, within Semantic Scholar 24; a preprint and its published version: 35
- Linked records by rule: doi 7, arxiv 4, title 300, preprint 2; pairs of equal titles left apart because no author is shared: 2
- OpenAlex candidates (strata A to C): 2765; linked to another record: 28; distinct works after the merge: 2740 (A 1082, B 747, C 911)
- Works of stratum D: 615; linked to another record: 6; kept but citing a seed once merged: 0
- Works only Semantic Scholar has: 626; linked to an OpenAlex or other record: 276
- Clusters whose merged stratum differs from that of the kept record alone: 1 (B to A: 1); linked records whose own stratum differs from that of their work: 25 (C to B: 20, D to C: 2, D to B: 1, B to C: 1, B to A: 1)
- Full texts read (items): 1672, of 1611 distinct works; works read through two items or more: 60 (61 items beyond the first); same record, openalex+s2orc 37, versions, openalex+s2orc 18, versions, openalex 3, versions, s2orc 2

## Clusters by the types of their records

| types | clusters |
|---|---|
| article + conference-paper | 76 |
| article + article | 49 |
| article + other | 31 |
| dissertation + other | 30 |
| conference-paper + other | 24 |
| article + preprint | 15 |
| conference-paper + preprint | 12 |
| article + review | 6 |
| book-chapter + book-chapter | 6 |
| dissertation + review | 4 |
| conference-paper + review | 3 |
| book-chapter + preprint | 3 |
| article + book-chapter | 2 |
| preprint + preprint | 2 |
| other + preprint | 1 |
| data-paper + preprint | 1 |
| conference-abstract + preprint | 1 |
| conference-abstract + other | 1 |
| other + other | 1 |
| article + other + other | 1 |
| article + review + review | 1 |
| preprint + review | 1 |
| report + report | 1 |
| article + conference-paper + other + other + other + other + other + other + other + other | 1 |
| conference-paper + conference-paper | 1 |
| other + paratext | 1 |
| book-chapter + book-chapter + preprint | 1 |
| article + book-chapter + book-chapter | 1 |
| book + other | 1 |
| review + review + review + review + review + review + review + review + review + review + review + review + review + review + review + review + review + review + review + review + review + review | 1 |
| review + review + review | 1 |

## Clusters

| cluster | record | rule | type | year | DOI | items | stratum | title |
|---|---|---|---|---|---|---|---|---|
| 1 | openalex:W3123796372 | kept | article | 2021 | 10.1016/j.aei.2020.101233 | - | A→A | A case study comparing the completeness and expressiveness of two indu |
| 1 | s2:232246424 | doi | article | 2021 | 10.1016/j.aei.2020.101233 | - | A→A | A case study comparing the completeness and expressiveness of two indu |
| 2 | openalex:W2295899841 | kept | article | 2012 | - | - | C→C | A Conceptual Analysis of Resolution |
| 2 | s2:61840600 | title | other | 2012 | - | - | C→C | A Conceptual Analysis of Resolution |
| 3 | openalex:W7239680252 | kept | conference-paper | 2026 | - | openalex:W7239680252 | A→A | A Conceptual Meta-Model for Representing Proxy-Based Measurement in In |
| 3 | s2:292665047 | title | review |  | - | - | A→A | A Conceptual Meta-Model for Representing Proxy-Based Measurement in In |
| 4 | openalex:W1483408550 | kept | article | 2012 | - | - | C→C | A Distributed Hybrid Matchmaker for IoT Services |
| 4 | s2:12297244 | title | other | 2012 | - | - | C→C | A Distributed Hybrid Matchmaker for IoT Services |
| 5 | openalex:W7135432687 | kept | conference-paper | 2023 | - | openalex:W7135432687 | A→A | A Formal Framework for Disaster Risk Properties |
| 5 | s2:267682646 | title | article | 2023 | - | - | A→A | A Formal Framework for Disaster Risk Properties |
| 6 | openalex:W2403000910 | kept | article | 2012 | - | - | C→C | A Framework for Acquiring Semantic Sensor Descriptions (Short Paper). |
| 6 | s2:2029275 | title | article | 2012 | - | - | C→C | A Framework for Acquiring Semantic Sensor Descriptions (Short Paper) |
| 7 | openalex:W3153323501 | kept | article | 2021 | - | - | B→B | A Graph-Based Web Services Discovery Framework for IoT EcoSystem |
| 7 | s2:233272269 | title | article | 2021 | - | - | B→B | A Graph-Based Web Services Discovery Framework for IoT EcoSystem |
| 8 | openalex:W2941199983 | kept | conference-paper | 2018 | - | - | B→B | A Knowledge-based Planning and Acting System for Assistive Robots. |
| 8 | s2:140311436 | title | article | 2018 | - | - | B→B | A Knowledge-based Planning and Acting System for Assistive Robots |
| 9 | openalex:W2405071227 | kept | conference-paper | 2012 | - | - | C→C | A linked sensor data cube for a 100 year homogenised daily temperature |
| 9 | s2:15546604 | title | article | 2012 | - | - | C→C | A Linked Sensor Data Cube for a 100 Year Homogenised Daily Temperature |
| 10 | openalex:W2394748954 | kept | article | 2012 | - | - | C→C | A logic-based CoAP extension for resource discovery in semantic sensor |
| 10 | s2:5200212 | title | article | 2012 | - | - | C→C | A Logic-based CoAP Extension for Resource Discovery in Semantic Sensor |
| 11 | openalex:W3210927011 | kept | article | 2016 | 10.5281/zenodo.398828 | - | C→C | A Methodology To Develop A User-Behaviour Tool To Optimize Building Us |
| 11 | s2:250025277 | title | other |  | - | - | C→C | A Methodology to Develop a User-Behaviour Tool to Optimize Building Us |
| 12 | openalex:W4387007739 | kept | article | 2023 | 10.1016/j.pmcj.2023.101845 | openalex:W4387007739 | B→B | A model for automatic selection of IoT services in ambient assisted li |
| 12 | s2:256892891 | title | article | 2023 | 10.2139/ssrn.4357626 | - | B→B | A model for automatic selection of IoT services in ambient assisted li |
| 13 | openalex:W7239533087 | kept | conference-paper | 2025 | - | openalex:W7239533087 | A→A | A Modular Ontology Stack for Integrating OpenBIM and Bayesian Structur |
| 13 | s2:284278658 | title | article | 2025 | - | - | A→A | A Modular Ontology Stack for Integrating OpenBIM and Bayesian Structur |
| 14 | openalex:W2531567791 | kept | conference-paper | 2016 | - | - | C→C | A new formalisation for wireless sensor network adaptive context-aware |
| 14 | s2:63011451 | title | other | 2016 | - | - | C→C | A new formalisation for wireless sensor network adaptive context-aware |
| 15 | openalex:W2787431332 | kept | conference-paper | 2017 | - | - | C→C | A Pattern-based Ontology for the Internet of Things. |
| 15 | s2:27626032 | title | article | 2017 | - | - | C→C | A Pattern-based Ontology for the Internet of Things |
| 16 | openalex:W7131195730 | kept | article | 2021 | - | - | B→B | A Pattern for Modeling Causal Relations Between Events |
| 16 | s2:244895011 | title | article | 2021 | - | - | B→B | A Pattern for Modeling Causal Relations Between Events |
| 17 | s2:202775989 | kept | other | 2019 | - | - | B→B | A Performance Study of RDF Stores for Linked Sensor Data |
| 17 | openalex:W2970134615 | title | preprint | 2019 | - | - | B→B | A Performance Study of RDF Stores for Linked Sensor Data |
| 18 | openalex:W7148221653 | kept | conference-paper | 2025 | - | openalex:W7148221653 | A→A | A Process-Aware Model for Industrial IoT Integration and Analytics bas |
| 18 | s2:286507281 | title | article | 2025 | - | - | A→A | {A Process-Aware Model for Industrial IoT Integration and Analytics ba |
| 19 | openalex:W2988429021 | kept | dissertation | 2019 | - | - | B→B | A real time urban sustainability assessment framework for the smart ci |
| 19 | s2:211781607 | title | review | 2019 | - | - | B→B | A real time urban sustainability assessment framework for the smart ci |
| 20 | openalex:W7239484457 | kept | conference-paper | 2022 | - | openalex:W7239484457 | B→B | A Reasoner-Challenging Ontology from the Microelectronics Domain |
| 20 | s2:248765411 | title | article | 2021 | - | - | B→B | A Reasoner-Challenging Ontology from the Microelectronics Domain |
| 21 | openalex:W2009110945 | kept | article | 2012 | 10.1007/s13174-012-0064-0 | - | C→C | A reconfigurable component model with semantic type system for dynamic |
| 21 | s2:256071833 | doi | other |  | 10.1007/s13174-012-0064-0 | s2orc:256071833 | D→C | A reconfigurable component model with semantic type system for dynamic |
| 22 | openalex:W3021566294 | kept | article | 2019 | - | openalex:W3021566294 | B→B | A Roadmap for Semantically-Enabled Human Device Interactions. |
| 22 | s2:216555044 | title | article | 2019 | - | - | B→B | A Roadmap for Semantically-Enabled Human Device Interactions |
| 23 | openalex:W4407635770 | kept | data-paper | 2025 | 10.1038/s41597-025-04580-1 | - | A→A | A semantic approach to mapping the Provenance Ontology to Basic Formal |
| 23 | openalex:W4412609842 | title | preprint | 2025 | 10.2139/ssrn.5355833 | openalex:W4412609842 | A→A | A Semantic Approach to Mapping the Provenance Ontology to Basic Formal |
| 24 | openalex:W2947919372 | kept | article | 2019 | 10.1186/s13174-019-0109-8 | openalex:W2947919372 | B→B | A semantic-based discovery service for the Internet of Things |
| 24 | s2:256061953 | doi | other | 2019 | 10.1186/s13174-019-0109-8 | s2orc:256061953 | D→B | A semantic-based discovery service for the Internet of Things |
| 25 | openalex:W2289651638 | kept | conference-paper | 2015 | 10.13140/rg.2.2.14783.30884 | - | C→C | A Semantic Decision Support System to optimize the energy use of publi |
| 25 | s2:16444789 | title | other | 2015 | - | - | C→C | A Semantic Decision Support System to optimize the energy use of publi |
| 26 | openalex:W2593789556 | kept | article | 2014 | - | - | C→C | A semantic-enhanced quality-based approach to handling data sources in |
| 26 | s2:10697616 | title | article | 2014 | - | - | C→C | A Semantic-Enhanced Quality-based Approach to Handling Data Sources in |
| 27 | openalex:W79290903 | kept | article | 2013 | - | - | C→C | A Semantic Situation Awareness Framework for Indoor Cyber-Physical Sys |
| 27 | s2:59711763 | title | other | 2013 | - | - | C→C | A Semantic Situation Awareness Framework for Indoor Cyber-Physical Sys |
| 28 | openalex:W591856975 | kept | dissertation | 2014 | 10.13025/17792 | - | C→C | A semantic web approach to enable the holistic environmental and energ |
| 28 | s2:107212853 | title | other | 2014 | - | - | C→C | A semantic web approach to enable the holistic environmental and energ |
| 29 | openalex:W35900582 | kept | article | 2013 | - | - | C→C | A Semantics-based Approach to Machine Perception |
| 29 | s2:6529208 | title | other | 2013 | - | - | C→C | A Semantics-based Approach to Machine Perception |
| 30 | openalex:W65064106 | kept | dissertation | 2014 | - | - | C→C | A sensor ontology for the domain of firefighting robots |
| 30 | s2:34716844 | title | other | 2014 | - | - | C→C | A sensor ontology for the domain of firefighting robots |
| 31 | openalex:W4313041116 | kept | conference-paper | 2022 | 10.1007/978-3-031-21422-6_2 | openalex:W4313041116 | A→A | A Survey on Knowledge Graph-Based Methods for Automated Driving |
| 31 | s2:252917635 | title | article | 2022 | 10.48550/arxiv.2210.08119 | s2orc:252917635 | A→A | A Survey on Knowledge Graph-based Methods for Automated Driving |
| 32 | openalex:W2765512759 | kept | dissertation | 2017 | - | - | C→C | A Three-Pillar Methodology and Framework for Seamlessly Integrated Cyb |
| 32 | s2:116172415 | title | other | 2017 | - | - | C→C | A Three-Pillar Methodology and Framework for Seamlessly Integrated Cyb |
| 33 | openalex:W4367678665 | kept | conference-abstract | 2023 | 10.3390/computers12050093 | openalex:W4367678665 | A→A | Abstract Entity Patterns for Sensors and Actuators |
| 33 | openalex:W4327917721 | title | preprint | 2023 | 10.20944/preprints202303.0331.v1 | - | A→A | Abstract Entity Patterns for Sensors and Actuators |
| 34 | openalex:W2587873470 | kept | conference-abstract | 2014 | - | - | C→C | Abstractions from Sensor Data with Complex Event Processing and Machin |
| 34 | s2:55789450 | title | other | 2014 | - | - | C→C | Abstractions from Sensor Data with Complex Event Processing and Machin |
| 35 | openalex:W2791142334 | kept | conference-paper | 2017 | - | - | C→C | Adaptation of Ontology Sets for Water Related Scenarios Management wit |
| 35 | s2:40345759 | title | article | 2017 | - | - | C→C | Adaptation of Ontology Sets for Water Related Scenarios Management wit |
| 36 | openalex:W1841568483 | kept | dissertation | 2011 | - | - | C→C | Addressing the reactiveness problem in sensor networks using rich task |
| 36 | s2:355160 | title | review | 2011 | - | - | C→C | Addressing the reactiveness problem in sensor networks using rich task |
| 37 | openalex:W795233632 | kept | article | 2011 | - | - | C→C | Aggregating linked sensor data |
| 37 | s2:18858063 | title | article | 2011 | - | - | C→C | Aggregating Linked Sensor Data |
| 38 | s2:295093361 | kept | other |  | - | - | A→A | Alma Mater Studiorum Università di Bologna Archivio istituzionale dell |
| 38 | s2:295269237 | title | other |  | - | - | A→A | Alma Mater Studiorum Università di Bologna Archivio istituzionale dell |
| 39 | openalex:W3094716769 | kept | conference-paper | 2020 | - | - | A→A | An Adaptive Semantic Stream Reasoning Framework for Deep Neural Networ |
| 39 | s2:224819105 | title | article | 2020 | - | - | A→A | An Adaptive Semantic Stream Reasoning Framework for Deep Neural Networ |
| 40 | openalex:W2059428241 | kept | article | 2012 | 10.4018/jswis.2012010104 | - | C→C | An Architecture for Managing Knowledge and System Dynamism in the Worl |
| 40 | s2:263218021 | title | review | 2012 | - | - | C→C | An Architecture for Managing Knowledge and System Dynamism in the Worl |
| 41 | openalex:W3107863549 | kept | conference-paper | 2017 | - | - | C→C | An experiment on deploying a privacy-aware sensing as a service in the |
| 41 | s2:216124798 | title | other | 2017 | - | - | C→C | An experiment on deploying a privacy-aware sensing as a service in the |
| 42 | openalex:W2408105385 | kept | article | 2013 | - | - | C→C | An explicit OWL representation of ISO/OGC observations and measurement |
| 42 | s2:11275092 | title | article | 2013 | - | - | C→C | An explicit OWL representation of ISO/OGC Observations and Measurement |
| 43 | openalex:W3201702654 | kept | conference-paper | 2021 | 10.5281/zenodo.5560771 | openalex:W3201702654 | A→A | An Extensible Semantic Data Fusion Framework for Autonomous Vehicles |
| 43 | s2:245929941 | title | other | 2021 | - | - | A→A | An Extensible Semantic Data Fusion Framework for Autonomous Vehicles |
| 44 | openalex:W7239494416 | kept | conference-paper | 2018 | - | openalex:W7239494416 | B→B | An MTConnect Ontology for Semantic Industrial Machine Sensor Analytics |
| 44 | s2:53348078 | title | other | 2018 | - | - | B→B | An MTConnect Ontology for Semantic Industrial Machine Sensor Analytics |
| 45 | openalex:W2566143438 | kept | article | 2014 | - | - | C→C | An ontology-based approach for the instrumentation, control and automa |
| 45 | s2:19478254 | title | other | 2014 | - | - | C→C | An ontology-based approach for the instrumentation, control and automa |
| 46 | openalex:W7239467836 | kept | conference-paper | 2023 | - | openalex:W7239467836 | A→A | An Ontology Design Pattern for Spatial and Temporal Aggregate Data (ST |
| 46 | s2:257285279 | title | article | 2022 | - | - | A→A | An Ontology Design Pattern for Spatial and Temporal Aggregate Data (ST |
| 47 | openalex:W7239598745 | kept | conference-paper | 2022 | - | openalex:W7239598745 | A→A | An Ontology-Driven Approach to Support Data Analysts with Thermal Comf |
| 47 | s2:253030918 | title | article | 2022 | - | - | A→A | An Ontology-Driven Approach to Support Data Analysts with Thermal Comf |
| 48 | openalex:W2991989975 | kept | dissertation | 2019 | - | - | B→B | An Ontology for Depiction of Dynamic Scenes in Video |
| 48 | s2:213774184 | title | other | 2019 | - | - | B→B | An Ontology for Depiction of Dynamic Scenes in Video |
| 49 | openalex:W3110413373 | kept | article | 2020 | - | - | A→A | An Ontology for Maritime Situational Awareness Heterogeneous Sensor Ne |
| 49 | s2:226263921 | title | article | 2020 | - | - | A→A | An Ontology for Maritime Situational Awareness Heterogeneous Sensor Ne |
| 50 | openalex:W2397896729 | kept | article | 2013 | - | - | C→C | An ontology framework for water quality management |
| 50 | s2:6339096 | title | article | 2013 | - | - | C→C | An Ontology Framework for Water Quality Management |
| 51 | openalex:W2887941287 | kept | conference-paper | 2018 | - | - | B→B | Annotation sémantique pour une interrogation experte des Bulletins de  |
| 51 | s2:51867931 | title | article | 2018 | - | - | B→B | Annotation sémantique pour une interrogation experte des Bulletins de  |
| 52 | openalex:W2945277624 | kept | article | 2018 | - | - | B→B | Applying Evaluation Criteria to Ontology Modules. |
| 52 | s2:53642235 | title | article | 2018 | - | - | B→B | Applying Evaluation Criteria to Ontology Modules |
| 53 | openalex:W2583278446 | kept | conference-paper | 2016 | - | - | C→C | Applying ontologies in the dairy farming domain for big data analysis |
| 53 | s2:17415280 | title | article | 2016 | - | - | C→C | Applying Ontologies in the Dairy Farming Domain for Big Data Analysis |
| 54 | openalex:W2279678649 | kept | conference-paper | 2013 | - | - | C→C | Assessing the Quality of Semantic Sensor Data |
| 54 | s2:62329428 | title | other | 2013 | - | - | C→C | Assessing the Quality of Semantic Sensor Data |
| 55 | openalex:W2950174485 | kept | dissertation | 2019 | - | openalex:W2950174485 | B→B | Assessment, Semantification and Applications of Sensor Data |
| 55 | s2:199585310 | title | review | 2019 | - | - | B→B | Assessment, Semantification and Applications of Sensor Data |
| 56 | openalex:W2296246693 | kept | conference-paper | 2011 | - | - | C→C | Automated context learning in ubiquitous computing environments |
| 56 | s2:14953237 | title | article | 2011 | - | - | C→C | Automated Context Learning in Ubiquitous Computing Environments |
| 57 | openalex:W2154800056 | kept | article | 2014 | 10.1186/2041-1480-5-35 | - | C→C | Automated reasoning using abduction for interpretation of medical sign |
| 57 | s2:39573089 | doi | article | 2014 | 10.1186/2041-1480-5-35 | s2orc:39573089 | C→C | Automated reasoning using abduction for interpretation of medical sign |
| 58 | openalex:W3018942071 | kept | dissertation | 2012 | - | - | C→C | Automated Service Discovery and Composition in Dynamic Environments. |
| 58 | s2:236128961 | title | other | 2012 | - | - | C→C | Automated service discovery and composition in dynamic environments |
| 59 | openalex:W3208244301 | kept | article | 2021 | - | - | B→B | Automatically Generating Human Readable Documentation for Ontology Des |
| 59 | s2:239040611 | title | article | 2021 | - | - | B→B | Automatically Generating Human Readable Documentation for Ontology Des |
| 60 | openalex:W2585640870 | kept | conference-paper | 2016 | - | - | C→C | Autonomy through knowledge: how IoT-O supports the management of a con |
| 60 | s2:18823766 | title | article | 2016 | - | - | C→C | Autonomy Through Knowledge: How IoT-O Supports the Management of a Con |
| 61 | openalex:W2894507721 | kept | article | 2018 | - | - | B→B | BCI Ontology: A Context-based Sense and Actuation Model for Brain-Comp |
| 61 | s2:52303174 | title | article | 2018 | - | - | B→B | BCI Ontology: A Context-based Sense and Actuation Model for Brain-Comp |
| 62 | openalex:W2885673738 | kept | conference-paper | 2018 | - | - | B→B | Besoins ontologiques d'un système d'irrigation intelligent : comparais |
| 62 | s2:51880989 | title | article | 2018 | - | - | B→B | Besoins ontologiques d'un système d'irrigation intelligent : comparais |
| 63 | openalex:W6980225445 | kept | article | 2023 | - | - | A→A | Besoins Ontologiques Pour La Transformation Des Aliments |
| 63 | s2:259362093 | title | article | 2023 | - | - | A→A | Besoins ontologiques pour la transformation des aliments |
| 64 | openalex:W2902330375 | kept | article | 2018 | - | - | B→B | Building an Ontology-Based Infrastructure to Support Environmental Qua |
| 64 | s2:53729272 | title | article | 2018 | - | - | B→B | Building an Ontology-Based Infrastructure to Support Environmental Qua |
| 65 | openalex:W2755412090 | kept | article | 2014 | - | - | C→C | Building the Semantic Web for Earth Observations |
| 65 | s2:55558471 | title | other | 2014 | - | - | C→C | Building the Semantic Web for Earth Observations |
| 66 | openalex:W2338189410 | kept | article | 2016 | 10.1109/mis.2016.81 | - | C→C | Building the Web of Knowledge with Smart IoT Applications |
| 66 | openalex:W2460721111 | arxiv | preprint | 2016 | 10.48550/arxiv.1606.07988 | - | C→C | Building the Web of Knowledge with Smart IoT Applications (Extended Ve |
| 67 | s2:9966807 | kept | article | 2014 | - | - | C→C | Characterization of hard and soft sources of information: A practical  |
| 67 | openalex:W1828393050 | title | preprint | 2014 | - | - | C→C | Characterization of Hard and Soft Sources of Information: a Practical  |
| 68 | openalex:W2183532636 | kept | article | 2013 | - | - | C→C | Collaborative Open Market to Place Objects at your Service |
| 68 | s2:267876770 | title | other | 2013 | - | - | C→C | Collaborative Open Market to Place Objects at your Service |
| 69 | openalex:W7239611550 | kept | conference-paper | 2024 | - | openalex:W7239611550 | A→A | Conceptual modeling to advance agrifood cybersecurity ontologies |
| 69 | s2:275357404 | title | article | 2024 | - | - | A→A | Conceptual modeling to advance agrifood cybersecurity ontologies |
| 70 | openalex:W1599916625 | kept | book-chapter | 2014 | 10.1007/978-3-319-05029-4_9 | - | C→C | Context-Aware Dynamic Discovery and Configuration of ‘Things’ in Smart |
| 70 | openalex:W2952336671 | title | preprint | 2013 | 10.48550/arxiv.1311.2134 | - | C→C | Context-aware Dynamic Discovery and Configuration of 'Things' in Smart |
| 71 | openalex:W2898809395 | kept | conference-paper | 2018 | - | openalex:W2898809395 | B→B | Context-aware patient monitoring through sensor streams |
| 71 | s2:52962191 | title | article | 2018 | - | - | B→B | Context-Aware Patient Monitoring through Sensor Streams |
| 72 | openalex:W3101236504 | kept | conference-paper | 2020 | 10.18653/v1/2020.findings-emnlp.36 | - | D→D | Contextual Modulation for Relation-Level Metaphor Identification |
| 72 | openalex:W4287642282 | title | preprint | 2020 | 10.48550/arxiv.2010.05633 | - | D→D | Contextual Modulation for Relation-Level Metaphor Identification |
| 73 | openalex:W2244986344 | kept | dissertation | 2015 | 10.13025/17273 | - | C→C | Contextualising sensors with linked data to improve relevancy, data qu |
| 73 | s2:61629717 | title | other | 2015 | - | - | C→C | Contextualising sensors with linked data to improve relevancy, data qu |
| 74 | openalex:W7154818686 | kept | conference-paper | 2025 | - | openalex:W7154818686 | A→A | Continuous Calculation of Key Performance Indicators for Buildings thr |
| 74 | s2:283713955 | title | article | 2025 | - | - | A→A | Continuous Calculation of Key Performance Indicators for Buildings thr |
| 75 | openalex:W2808996602 | kept | book-chapter | 2018 | 10.1016/b978-0-12-815032-0.00005-6 | openalex:W2808996602 | B→B | Crowdsensing and Privacy in Smart City Applications |
| 75 | s2:49323492 | title | article | 2018 | 10.48550/arxiv.1806.07534 | s2orc:49323492 | B→B | Crowdsensing and privacy in smart city applications |
| 76 | openalex:W2466815983 | kept | dissertation | 2015 | - | - | C→C | Data Annotation and Ontology Provisioning for Semantic Applications in |
| 76 | s2:64091817 | title | other | 2015 | - | - | C→C | Data Annotation and Ontology Provisioning for Semantic Applications in |
| 77 | openalex:W2619112416 | kept | dissertation | 2017 | - | - | C→C | Data-Centric Network of Things : A Method for Exploiting the Massive A |
| 77 | s2:7828725 | title | other | 2017 | - | - | C→C | Data-Centric Network of Things: A Method for Exploiting the Massive Am |
| 78 | openalex:W2800705458 | kept | dissertation | 2018 | - | openalex:W2800705458 | B→B | Data-driven cyber-physical-social system for knowledge discovery in sm |
| 78 | s2:196000332 | title | other | 2018 | - | - | B→B | Data-driven cyber-physical-social system for knowledge discovery in sm |
| 79 | openalex:W2161570464 | kept | article | 2013 | - | - | C→C | Decision Support using Linked, Social, and Sensor Data |
| 79 | s2:13108885 | title | article | 2013 | - | - | C→C | Decision Support using Linked, Social, and Sensor Data |
| 80 | openalex:W7239538397 | kept | conference-paper | 2024 | - | openalex:W7239538397 | B→B | Defining Semantics for Digital Twins of Façade Component Testing Facil |
| 80 | s2:274179238 | title | article | 2024 | - | - | B→B | Defining Semantics for Digital Twins of Façade Component Testing Facil |
| 81 | openalex:W2394982210 | kept | conference-paper | 2011 | - | - | C→C | Demonstration: a restful SOS proxy for linked sensor data |
| 81 | s2:14353469 | title | article | 2011 | - | - | C→C | Demonstration: A RESTful SOS Proxy for Linked Sensor Data |
| 82 | openalex:W1517792445 | kept | article | 2012 | - | - | C→C | Demonstration: dynamic sensor registration and semantic processing for |
| 82 | s2:39985644 | title | article | 2012 | - | - | C→C | Demonstration: Dynamic Sensor Registration and Semantic Processing for |
| 83 | openalex:W1497284155 | kept | conference-paper | 2011 | - | - | C→C | Demonstration: SECURE -- semantics empowered resCUe environment |
| 83 | s2:2089053 | title | article | 2011 | - | - | C→C | Demonstration: SECURE - Semantics Empowered ResCUe Environment |
| 84 | openalex:W2406197548 | kept | article | 2013 | - | - | C→C | Demonstration: Semantic web enabled smart farm with GSN |
| 84 | s2:6231609 | title | article | 2013 | - | - | C→C | Demonstration: Semantic Web Enabled Smart Farm with GSN |
| 85 | openalex:W1493368887 | kept | conference-paper | 2012 | - | - | C→C | Deriving Semantic Sensor Metadata from Raw Measurements |
| 85 | s2:16081150 | title | article | 2012 | - | - | C→C | Deriving Semantic Sensor Metadata from Raw Measurements |
| 86 | openalex:W133746281 | kept | article | 2014 | - | - | C→C | Design of a community sensor network |
| 86 | s2:108222192 | title | other | 2014 | - | - | C→C | Design of a community sensor network |
| 87 | openalex:W2274925208 | kept | dissertation | 2014 | - | - | C→C | Design of a Semantic and Holistic Architecture for Sensor Data Integra |
| 87 | s2:61828168 | title | other | 2014 | - | - | C→C | Design of a Semantic and Holistic Architecture for Sensor Data Integra |
| 88 | openalex:W2951679736 | kept | article | 2017 | 10.52731/ijscai.v1.i2.99 | - | C→C | Designing and Publishing Illegally Parked Bicycle LOD |
| 88 | s2:196186227 | title | other | 2017 | - | - | C→C | Designing and Publishing Illegally Parked Bicycle LOD |
| 89 | openalex:W3110476580 | kept | conference-paper | 2020 | - | - | B→B | Detection of Health-Related Problems of People with Dementia from Life |
| 89 | s2:229575723 | title | other | 2020 | - | - | B→B | Detection of Health-Related Problems of People with Dementia from Life |
| 90 | openalex:W3183014550 | kept | article | 2021 | 10.1186/s12913-021-07134-4 | - | D→D | Development of a conceptual framework for linking mHealth applications |
| 90 | openalex:W4255726200 | title | preprint | 2021 | 10.21203/rs.3.rs-652797/v1 | - | D→D | Development of a Conceptual Framework for Linking mHealth Applications |
| 91 | openalex:W2489542617 | kept | book-chapter | 2012 | 10.4018/978-1-4666-0945-7.ch006 | - | C→C | Discovering Geosensor Data By Means of an Event Abstraction Layer |
| 91 | openalex:W4249529053 | title | book-chapter | 2012 | 10.4018/978-1-4666-2038-4.ch120 | - | C→C | Discovering Geosensor Data By Means of an Event Abstraction Layer |
| 92 | openalex:W3022922772 | kept | conference-paper | 2019 | - | - | B→B | DIVIDE: Adaptive Context-Aware Query Derivation for IoT Data Streams. |
| 92 | s2:216554935 | title | article | 2019 | - | - | B→B | DIVIDE: Adaptive Context-Aware Query Derivation for IoT Data Streams |
| 93 | openalex:W3209107935 | kept | conference-paper | 2021 | - | - | A→A | Domain-Independent Data Processing in an Ontology Based Data Access En |
| 93 | s2:240005350 | title | article | 2021 | - | - | A→A | Domain-Independent Data Processing in an Ontology Based Data Access En |
| 94 | openalex:W1939920742 | kept | conference-paper | 2014 | - | - | C→C | Domain knowledge Interoperability to build the Semantic Web of Things |
| 94 | s2:58806478 | title | other | 2014 | - | - | C→C | Domain knowledge Interoperability to build the Semantic Web of Things |
| 95 | openalex:W7239604649 | kept | conference-paper | 2024 | - | openalex:W7239604649 | B→B | Earthquake Ontology and LOD |
| 95 | s2:267501688 | title | article | 2023 | - | - | B→B | Earthquake Ontology and LOD |
| 96 | openalex:W2401701589 | kept | conference-paper | 2015 | 10.13140/rg.2.1.4066.9921 | - | C→C | Emrooz: A Scalable Database for SSN Observations |
| 96 | s2:18488537 | title | article | 2015 | - | - | C→C | Emrooz: A Scalable Database for SSN Observations |
| 97 | openalex:W2625534755 | kept | conference-paper | 2014 | - | - | C→C | Enabling interoperability as a property of ubiquitous systems: towards |
| 97 | s2:67335989 | title | other | 2014 | - | - | C→C | Enabling interoperability as a property of ubiquitous systems: towards |
| 98 | openalex:W4393237783 | kept | article | 2024 | 10.1016/j.future.2024.03.039 | openalex:W4393237783 | A→A | Enabling privacy-aware interoperable and quality IoT data sharing with |
| 98 | openalex:W4407057667 | title | book-chapter | 2025 | 10.1007/978-3-658-45877-5_8 | - | A→A | Enabling Privacy-Aware Interoperable and Quality IoT Data Sharing with |
| 99 | openalex:W2767357111 | kept | dissertation | 2016 | - | - | C→C | Enabling Scalable Smart-Building Analytics |
| 99 | s2:116757239 | title | other | 2016 | - | - | C→C | Enabling Scalable Smart-Building Analytics |
| 100 | openalex:W2977865058 | kept | dissertation | 2019 | 10.13025/17869 | openalex:W2977865058 | B→B | Enabling smart societies using social internet of things: A semantic f |
| 100 | s2:208090840 | title | other | 2019 | - | - | B→B | Enabling smart societies using social internet of things: A semantic f |
| 101 | openalex:W2979510474 | kept | article | 2017 | - | - | C→C | ENVIRONMENTAL MONITORING SYSTEMS USING INTERNET OF THINGS – STANDARDS  |
| 101 | s2:208195558 | title | other | 2018 | - | - | B→C | ENVIRONMENTAL MONITORING SYSTEMS USING INTERNET OF THINGS – STANDARDS  |
| 101 | s2:208112772 | title | other | 2017 | - | - | C→C | Environmental monitoring systems using internet of things – standards  |
| 102 | openalex:W2273244029 | kept | article | 2016 | 10.3791/53583 | - | D→D | Establishment of Genome-edited Human Pluripotent Stem Cell Lines: From |
| 102 | openalex:W4205099378 | title | article | 2016 | 10.3791/53583-v | - | D→D | Establishment of Genome-edited Human Pluripotent Stem Cell Lines: From |
| 103 | openalex:W2964275734 | kept | article | 2014 | 10.5121/ijwest.2014.5401 | - | C→C | Estimating Fire Weather Indices Via Semantic Reasoning Over Wireless S |
| 103 | s2:7826344 | title | article | 2014 | 10.48550/arxiv.1411.2186 | s2orc:7826344 | C→C | Estimating Fire Weather Indices via Semantic Reasoning over Wireless S |
| 104 | openalex:W7239595024 | kept | conference-paper | 2023 | - | openalex:W7239595024 | B→B | Evaluating the Effect of Semantic Enrichment on Entity Embeddings of I |
| 104 | s2:259141902 | title | article | 2023 | - | - | B→B | Evaluating the Effect of Semantic Enrichment on Entity Embeddings of I |
| 105 | openalex:W2269060549 | kept | conference-paper | 2013 | - | - | C→C | Event dashboard: capturing user-defined semantics events for event det |
| 105 | s2:14704303 | title | article | 2013 | - | - | C→C | Event dashboard: Capturing user-defined semantics events for event det |
| 106 | openalex:W413387906 | kept | article | 2013 | - | - | C→C | Event processing in RDF |
| 106 | s2:8089568 | title | article | 2013 | - | - | C→C | Event Processing in RDF |
| 107 | openalex:W2522341885 | kept | dissertation | 2015 | - | - | C→C | EXCLAIM framework: a monitoring and analysis framework to support self |
| 107 | s2:38869309 | title | other | 2015 | - | - | C→C | EXCLAIM framework: a monitoring and analysis framework to support self |
| 108 | openalex:W3105525146 | kept | article | 2020 | 10.3390/smartcities3040065 | openalex:W3105525146 | A→A | Explainable Artificial Intelligence for Developing Smart Cities Soluti |
| 108 | s2:228913364 | title | review | 2020 | - | - | A→A | Explainable Artiﬁcial Intelligence for Developing Smart Cities Solutio |
| 108 | s2:294467496 | title | review | 2020 | - | - | A→A | Explainable Artificial Intelligence for Developing Smart Cities Soluti |
| 109 | openalex:W7135899607 | kept | conference-paper | 2023 | - | openalex:W7135899607 | B→B | Exploring system behavior in a system ontology |
| 109 | s2:267019465 | title | article | 2023 | - | - | B→B | Exploring system behavior in a system ontology |
| 110 | openalex:W2759529701 | kept | article | 2017 | - | - | C→C | Exposing Internet of Things Devices via REST and Linked Data Interface |
| 110 | s2:3212123 | title | article | 2017 | - | - | C→C | Exposing Internet of Things Devices via REST and Linked Data Interface |
| 111 | openalex:W7132009019 | kept | conference-paper | 2024 | - | openalex:W7132009019 | A→A | Extending the Common Greenhouse Ontology with Incident Reporting from  |
| 111 | s2:275357607 | title | article | 2024 | - | - | A→A | Extending the common greenhouse ontology with incident reporting from  |
| 112 | openalex:W240438309 | kept | conference-paper | 2012 | - | - | C→C | Extension of the Semantic Sensor Network Ontology for Wireless Sensor  |
| 112 | s2:16608095 | title | article | 2012 | - | - | C→C | Extension of the Semantic Sensor Network Ontology for Wireless Sensor  |
| 113 | openalex:W4387819602 | kept | conference-paper | 2023 | 10.1007/978-3-031-43458-7_29 | openalex:W4387819602 | A→A | FOO: An Upper-Level Ontology for the Forest Observatory |
| 113 | s2:260834170 | title | article | 2023 | - | - | A→A | FOO: An Upper-Level Ontology for the Forest Observatory |
| 114 | openalex:W4206857894 | kept | conference-paper | 2020 | - | - | A→A | Food transformation process description using PO2 and FoodOn |
| 114 | s2:231740349 | title | other | 2021 | - | - | A→A | Food transformation process description using PO2 and FoodOn |
| 115 | openalex:W2741307009 | kept | conference-paper | 2012 | - | - | C→C | FRAMESELF: A generic autonomic framework for self-management of distri |
| 115 | s2:174781763 | title | other | 2012 | - | - | C→C | FRAMESELF: A generic autonomic framework for self-management of distri |
| 116 | openalex:W3002654461 | kept | conference-paper | 2019 | - | - | A→A | Framework for Safety in Autonomous Vehicles |
| 116 | s2:211026524 | title | article | 2019 | - | - | A→A | Framework for Safety in Autonomous Vehicles |
| 117 | openalex:W7166520415 | kept | article | 2026 | 10.1016/j.jprocont.2026.103855 | openalex:W7166520415 | A→A | From detection to action: Using LLM agents for Fault-Tolerant Control |
| 117 | s2:289669422 | title | article | 2026 | 10.48550/arxiv.2606.28011 | s2orc:289669422 | A→A | From Detection to Action: Using LLM Agents for Fault-Tolerant Control |
| 118 | openalex:W2592127347 | kept | article | 2017 | 10.5753/jidm.2016.1588 | - | C→C | From Sensor Data Streams to Linked Streaming Data: a survey of main ap |
| 118 | s2:33442554 | title | article | 2017 | - | - | C→C | From Sensor Data Streams to Linked Streaming Data: a survey of main ap |
| 119 | openalex:W2725870155 | kept | article | 2016 | - | - | C→C | From the Physical Web to the Physical Semantic Web: Knowledge Discover |
| 119 | s2:35103750 | title | other | 2016 | - | - | C→C | From the Physical Web to the Physical Semantic Web: Knowledge Discover |
| 120 | openalex:W2585324024 | kept | conference-paper | 2016 | - | - | C→C | Generic Semantic Platform for the User-Friendly Development of Intelli |
| 120 | s2:18577825 | title | article | 2016 | - | - | C→C | Generic Semantic Platform for the User-Friendly Development of Intelli |
| 121 | openalex:W2906466447 | kept | dissertation | 2018 | 10.4233/uuid:a0bd364d-f101-4337-91c5-92038b2a6d56 | - | A→A | Geospatial Data on the Web |
| 121 | s2:58126353 | title | other | 2018 | - | - | A→A | Geospatial Data on the Web |
| 122 | openalex:W2884489647 | kept | conference-paper | 2018 | - | - | B→B | Gestion d'échantillons pour la recherche scientifique avec Collec-Scie |
| 122 | s2:166114735 | title | article | 2018 | - | - | B→B | Gestion d'échantillons pour la recherche scientifique avec Collec-Scie |
| 123 | openalex:W2781852560 | kept | dissertation | 2016 | - | - | C→C | Goal oriented variability management in model driven service engineeri |
| 123 | s2:67198767 | title | other | 2016 | - | - | C→C | Goal oriented variability management in model driven service engineeri |
| 124 | openalex:W4392012443 | kept | conference-paper | 2023 | - | openalex:W4392012443 | A→A | Grid2Onto: An Application Ontology for Knowledge Capitalisation to Ass |
| 124 | s2:267682700 | title | article | 2023 | - | - | A→A | Grid2Onto: An Application Ontology for Knowledge Capitalisation to Ass |
| 125 | openalex:W2919271615 | kept | article | 2018 | 10.5281/zenodo.2678176 | openalex:W2919271615 | B→B | HARNESSING MOBILITY DATA IN CITIES: A CASE STUDY FROM THE BERGEN REGIO |
| 125 | s2:53451741 | title | review | 2018 | - | - | B→B | HARNESSING MOBILITY DATA IN CITIES: A CASE STUDY FROM THE BERGEN REGIO |
| 126 | openalex:W2767177617 | kept | dissertation | 2017 | 10.21954/ou.ro.0000c787 | - | C→C | Human Reasoning and Description Logics: Applying Psychological Theory  |
| 126 | s2:108291806 | title | review | 2017 | - | - | C→C | Human reasoning and description logics: applying psychological theory  |
| 127 | openalex:W2538189754 | kept | dissertation | 2016 | - | - | C→C | Hybrid intelligent decision support system for distributed detection b |
| 127 | s2:114075103 | title | other | 2016 | - | - | C→C | Hybrid intelligent decision support system for distributed detection b |
| 128 | openalex:W2903256720 | kept | conference-paper | 2018 | - | - | B→B | I2oTology - Tracking-Oriented Ontology. |
| 128 | s2:53346090 | title | article | 2018 | - | - | B→B | I2oTology - Tracking-Oriented Ontology |
| 129 | openalex:W2619523713 | kept | article | 2015 | 10.25643/bauhaus-universitaet.2823 | - | C→C | IFC-BASED MONITORING INFORMATION MODELING FOR DATA MANAGEMENT IN STRUC |
| 129 | s2:55425784 | title | review | 2015 | - | - | C→C | IFC-BASED MONITORING INFORMATION MODELING FOR DATA MANAGEMENT IN STRUC |
| 130 | openalex:W4396557080 | kept | article | 2024 | 10.62304/ijbm.v1i2.129 | openalex:W4396557080 | A→A | IMPACT ASSESSMENT OF MACHINE LEARNING ALGORITHMS ON RESOURCE EFFICIENC |
| 130 | openalex:W4407082150 | title | preprint | 2025 | 10.2139/ssrn.5050054 | openalex:W4407082150 | A→A | Impact Assessment Of Machine Learning Algorithms On Resource Efficienc |
| 131 | openalex:W3039955730 | kept | dissertation | 2020 | - | - | B→B | Implementation and evaluation of semantic clustering techniques for Fo |
| 131 | s2:226396421 | title | other | 2020 | - | - | B→B | Implementation and evaluation of semantic clustering techniques for Fo |
| 132 | openalex:W2189311632 | kept | dissertation | 2015 | - | - | C→C | Improving Semantic Interoperability In Remote Patient Monitoring Appli |
| 132 | s2:288322777 | title | other | 2015 | - | - | C→C | Improving Semantic Interoperability In Remote Patient Monitoring Appli |
| 133 | openalex:W3048020732 | kept | article | 2020 | - | - | B→B | Information-Centric Semantic Web of Things |
| 133 | s2:226702809 | title | article | 2020 | - | - | B→B | Information-Centric Semantic Web of Things |
| 134 | openalex:W4390308309 | kept | conference-paper | 2021 | 10.5281/zenodo.4770827 | openalex:W4390308309 | A→A | Information-Driven Monitoring of Production Process: A Semantic Data M |
| 134 | s2:270446212 | title | other |  | - | - | A→A | Information-Driven Monitoring of Production Process: A Semantic Data M |
| 135 | openalex:W4250281038 | kept | article | 2013 | 10.3166/ria.27.539-568 | - | C→C | Intégration de données hétérogènes et imprécises guidée par une ressou |
| 135 | s2:33909224 | title | article | 2013 | 10.3166/ria27.539-568 | - | C→C | Intégration de données hétérogènes et imprécises guidée par une ressou |
| 136 | openalex:W4404432556 | kept | conference-paper | 2024 | - | - | A→A | Intégration de SOSA/SSN, SAREF, et TD dans l'ontologie CoSWoT |
| 136 | s2:271114843 | title | article | 2024 | - | - | A→A | Intégration de SOSA/SSN, SAREF, et TD dans l'ontologie CoSWoT |
| 137 | openalex:W2348750549 | kept | article | 2016 | - | - | C→C | Intelligent Networks Data Fusion Web-based Services for Ad-hoc Integra |
| 137 | s2:36267502 | title | other | 2016 | - | - | C→C | Intelligent Networks Data Fusion Web-based Services for Ad-hoc Integra |
| 138 | openalex:W2598646247 | kept | article | 2013 | - | - | C→C | Internet of Things: Converging Technologies for Smart Environments and |
| 138 | s2:63725269 | title | review | 2013 | - | - | C→C | Internet of Things: Converging Technologies for Smart Environments and |
| 139 | openalex:W2809606708 | kept | book-chapter | 2020 | 10.1007/978-3-030-43795-4_12 | openalex:W2809606708 | B→B | Internet of Things (IoT) and Cloud Computing Enabled Disaster Manageme |
| 139 | s2:37238658 | preprint | article | 2018 | 10.48550/arxiv.1806.07530 | s2orc:37238658 | B→B | Internet of Things (IoT) and Cloud Computing Enabled Disaster Manageme |
| 140 | openalex:W3117088889 | kept | review | 2021 | 10.1186/s12913-021-06473-6 | - | D→D | Interoperability frameworks linking mHealth applications to electronic |
| 140 | openalex:W4244799314 | title | preprint | 2020 | 10.21203/rs.3.rs-117624/v1 | - | D→D | Interoperability frameworks linking mHealth applications to electronic |
| 141 | openalex:W2949501946 | kept | dissertation | 2019 | - | - | B→B | Interoperating networked embedded systems to compose the web of things |
| 141 | s2:196200474 | title | other | 2019 | - | - | B→B | Interoperating networked embedded systems to compose the web of things |
| 142 | openalex:W2585423841 | kept | article | 2016 | - | - | C→C | Introducing Thing Descriptions and Interactions: An Ontology for the W |
| 142 | s2:12607805 | title | article | 2016 | - | - | C→C | Introducing Thing Descriptions and Interactions: An Ontology for the W |
| 143 | openalex:W2622867608 | kept | article | 2016 | - | - | C→C | iSEE:A Semantic Sensors Selection System for Healthcare |
| 143 | s2:43930655 | title | other | 2016 | - | - | C→C | iSEE:A Semantic Sensors Selection System for Healthcare |
| 144 | openalex:W3159316741 | kept | article | 2022 | 10.1016/j.cageo.2022.105082 | openalex:W3159316741 | B→B | Knowledge graph construction and application in geosciences: A review |
| 144 | s2:235272556 | title | article | 2021 | 10.31223/x5z898 | s2orc:235272556 | B→B | Knowledge graph construction and application in geosciences: A review |
| 145 | openalex:W7239697517 | kept | conference-paper | 2025 | - | openalex:W7239697517 | A→A | Leveraging Ontologies for Entity Subgraph Extraction |
| 145 | s2:284278418 | title | article | 2025 | - | - | A→A | Leveraging Ontologies for Entity Subgraph Extraction |
| 146 | openalex:W2472531189 | kept | conference-paper | 2014 | - | - | C→C | Linked Data Approach For Automated Failure Detection In Pressure Sewer |
| 146 | s2:55729688 | title | other | 2014 | - | - | C→C | Linked Data Approach For Automated Failure Detection In Pressure Sewer |
| 147 | openalex:W7239695855 | kept | conference-paper | 2025 | - | openalex:W7239695855 | A→A | Linked Data for Structural Diagnostics: A Semantic Framework for Susta |
| 147 | s2:284278328 | title | article | 2025 | - | - | A→A | Linked Data for Structural Diagnostics: A Semantic Framework for Susta |
| 148 | openalex:W7223222062 | kept | conference-paper | 2026 | 10.1007/978-3-032-42029-9_23 | - | A→A | Linking the Grid: A Knowledge Graph Approach to France’s Electricity C |
| 148 | s2:291735618 | title | other |  | - | - | A→A | Linking the Grid: A Knowledge Graph Approach to France’s Electricity C |
| 149 | openalex:W2885039032 | kept | article | 2018 | - | - | B→B | Lowering Knowledge Barriers for HPC: From Representations to Infrastru |
| 149 | s2:200453279 | title | other | 2018 | - | - | B→B | Lowering Knowledge Barriers for HPC: From Representations to Infrastru |
| 150 | openalex:W4393150649 | kept | article | 2024 | 10.5194/gi-13-63-2024 | openalex:W4393150649 | A→A | Making geoscientific lab data FAIR: a conceptual model for a geophysic |
| 150 | s2:268726882 | title | other |  | - | - | A→A | Making geoscientiﬁc lab data FAIR: a conceptual model for a geophysica |
| 151 | openalex:W2802305073 | kept | dissertation | 2018 | - | - | B→B | Metodologías para el diseño de sistemas de control distribuido bajo el |
| 151 | s2:158471665 | title | other | 2018 | - | - | B→B | Metodologías para el diseño de sistemas de control distribuido bajo el |
| 152 | openalex:W2766672596 | kept | dissertation | 2017 | - | - | C→C | Middleware Architecture for Sensing as a Service |
| 152 | s2:64661422 | title | other | 2017 | - | - | C→C | Middleware Architecture for Sensing as a Service |
| 153 | openalex:W2404401932 | kept | article | 2014 | - | - | C→C | Mini-ME 2.0: powering the Semantic Web of Things |
| 153 | s2:16664792 | title | article | 2014 | - | - | C→C | Mini-ME 2.0: Powering the Semantic Web of Things |
| 154 | openalex:W2767608747 | kept | conference-paper | 2017 | - | - | C→C | MobileWave: Publishing RDF Streams From SmartPhones. |
| 154 | s2:4543415 | title | article | 2017 | - | - | C→C | MobileWave: Publishing RDF Streams From SmartPhones |
| 155 | openalex:W2400888209 | kept | conference-paper | 2015 | - | - | C→C | MOCAP: Towards the Semantic Web of Things. |
| 155 | s2:12201276 | title | article | 2015 | - | - | C→C | MOCAP: Towards the Semantic Web of Things |
| 156 | openalex:W3005460304 | kept | article | 2020 | 10.1016/j.comcom.2020.02.006 | openalex:W3005460304 | B→B | Modeling and reasoning of IoT architecture in semantic ontology dimens |
| 156 | s2:226212691 | doi | other | 2020 | 10.1016/j.comcom.2020.02.006 | - | B→B | Modeling and reasoning of IoT architecture in semantic ontology dimens |
| 157 | openalex:W2742366029 | kept | book-chapter | 2017 | 10.1201/9781315145686-8 | - | C→C | Monitoring Medication Adherence in Smart Environments in the Context o |
| 157 | openalex:W4251693626 | title | book-chapter | 2017 | 10.1201/9781315145686-9 | - | C→C | Monitoring Medication Adherence in Smart Environments in the Context o |
| 158 | openalex:W7160323117 | kept | report | 2026 | 10.3386/w35152 | - | D→D | Mothers, Schools, and the Making of American Human Capital Mobility |
| 158 | openalex:W7140263866 | title | report | 2026 | - | - | D→D | Mothers, schools, and the making of American human capital mobility |
| 159 | openalex:W4311148875 | kept | conference-paper | 2022 | - | - | A→A | Multi-Level Visual Tours of Weather Linked Data |
| 159 | s2:253270222 | title | article | 2022 | - | - | A→A | Multi-level Visual Tours of Weather Linked Data |
| 159 | s2:280980025 | title | other |  | - | - | A→A | Multi-Level Visual Tours of Weather Linked Data |
| 159 | s2:271219545 | title | other |  | - | - | A→A | Multi-Level Visual Tours of Weather Linked Data |
| 159 | s2:275569513 | title | other |  | - | - | A→A | Multi-Level Visual Tours of Weather Linked Data |
| 159 | s2:277940923 | title | other |  | - | - | A→A | Multi-Level Visual Tours of Weather Linked Data |
| 159 | s2:281419378 | title | other |  | - | - | A→A | Multi-Level Visual Tours of Weather Linked Data |
| 159 | s2:282917706 | title | other |  | - | - | A→A | Multi-Level Visual Tours of Weather Linked Data |
| 159 | s2:284937445 | title | other |  | - | - | A→A | Multi-Level Visual Tours of Weather Linked Data |
| 159 | s2:286115444 | title | other |  | - | - | A→A | Multi-Level Visual Tours of Weather Linked Data |
| 160 | openalex:W7164620721 | kept | conference-paper | 2026 | - | openalex:W7164620721 | B→B | Museum Monitoring: an environmental monitoring dataspace using The Thi |
| 160 | s2:289481281 | title | article | 2026 | - | - | B→B | Museum Monitoring: an environmental monitoring dataspace using The Thi |
| 161 | openalex:W3110324995 | kept | conference-paper | 2020 | - | - | B→B | NWPOntology: A Well-Founded Ontology for the Numerical Weather Predict |
| 161 | s2:226301362 | title | article | 2020 | - | - | B→B | NWPOntology: A Well-Founded Ontology for the Numerical Weather Predict |
| 162 | openalex:W2460576624 | kept | dissertation | 2014 | - | - | C→C | Offshore Wind Data Integration |
| 162 | s2:114830001 | title | other | 2014 | - | - | C→C | Offshore Wind Data Integration |
| 163 | openalex:W2406738550 | kept | article | 2014 | - | - | C→C | On the Use of Abstract Models for RDF/S Provenance. |
| 163 | openalex:W4211120673 | title | book-chapter | 2015 | 10.1201/b16859-26 | - | C→C | On the Use of Abstract Models for RDF/S Provenance |
| 164 | openalex:W2892553995 | kept | conference-paper | 2018 | - | - | B→A | Ontological requirement specification for smart irrigation systems: a  |
| 164 | s2:52303966 | title | article | 2018 | - | - | A→A | Ontological Requirement Specification for Smart Irrigation Systems: A  |
| 165 | openalex:W4383267650 | kept | article | 2023 | 10.59657/2837-2565.brs.23.028 | openalex:W4383267650 | A→A | Ontologies for Supporting Traffic Behaviour, Critical Gap, and Conflic |
| 165 | openalex:W4391055003 | title | article | 2023 | 10.33140/jhss.06.07.01 | openalex:W4391055003 | A→A | Ontologies for Supporting Traffic Behaviour, Critical Gap, and Conflic |
| 166 | openalex:W3008923085 | kept | dissertation | 2020 | - | - | B→B | Ontology-based context-aware model for event processing in an IoT envi |
| 166 | s2:248003244 | title | other | 2020 | - | - | B→B | Ontology-based context-aware model for event processing in an IoT envi |
| 167 | openalex:W2123115539 | kept | conference-paper | 2015 | - | - | C→C | Ontology-based data integration from heterogeneous urban systems: A kn |
| 167 | s2:5612302 | title | other | 2015 | - | - | C→C | Ontology-based data integration from heterogeneous urban systems: A kn |
| 168 | openalex:W3091436935 | kept | conference-paper | 2020 | - | - | A→A | Ontology-based Reasoning for Critical Incidents in Public Events. |
| 168 | s2:222069554 | title | article | 2020 | - | - | A→A | Ontology-based Reasoning for Critical Incidents in Public Events |
| 169 | openalex:W7239712292 | kept | conference-paper | 2021 | - | openalex:W7239712292 | B→B | Ontology-based Semantic Model for Health Data Interpretation |
| 169 | s2:245802282 | title | article | 2021 | - | - | B→B | Ontology-based Semantic Model for Health Data Interpretation |
| 170 | openalex:W4387830244 | kept | conference-paper | 2023 | 10.1007/978-3-031-43458-7_48 | - | A→A | Ontology-Compliant Knowledge Graphs |
| 170 | openalex:W7140236864 | arxiv | preprint | 2026 | 10.48550/arxiv.2603.21188 | openalex:W7140236864 | A→A | Ontology-Compliant Knowledge Graphs |
| 171 | openalex:W7239518481 | kept | conference-paper | 2022 | - | openalex:W7239518481 | A→A | Ontology for Industrial Engineering: A DOLCE Compliant Approach |
| 171 | s2:252876905 | title | article | 2022 | - | - | A→A | Ontology for Industrial Engineering: A DOLCE Compliant Approach |
| 172 | openalex:W2189315725 | kept | article | 2013 | - | - | C→C | Ontology for Robot Programming domain |
| 172 | s2:14892984 | title | other | 2013 | - | - | C→C | Ontology for Robot Programming domain |
| 173 | openalex:W2611703298 | kept | article | 2015 | - | - | C→C | Ontology Pattern-Based Data Integration |
| 173 | s2:57742917 | title | other | 2015 | - | - | C→C | Ontology Pattern-Based Data Integration |
| 174 | openalex:W3010573403 | kept | article | 2020 | 10.30534/ijatcse/2020/0491.12020 | openalex:W3010573403 | B→B | Open IOT Service Platform Technology with Semantic Web |
| 174 | s2:251399065 | title | other | 2020 | - | - | B→B | Open IOT Service Platform Technology with Semantic Web |
| 175 | openalex:W4404166691 | kept | conference-paper | 2024 | - | openalex:W4404166691 | A→A | Operationalizing Scholarly Observations in OWL |
| 175 | s2:273878669 | title | article | 2024 | - | - | A→A | Operationalizing Scholarly Observations in OWL |
| 176 | openalex:W4388301991 | kept | conference-paper | 2022 | 10.2172/2002205 | - | D→D | Overview of the MIDEAST Digital Engineering Testbed. |
| 176 | openalex:W4389408786 | title | conference-paper | 2022 | 10.2172/2003022 | - | D→D | Overview of the MIDEAST Digital Engineering Testbed. |
| 177 | openalex:W7239462256 | kept | conference-paper | 2024 | - | openalex:W7239462256 | A→A | Patent analysis using an ontology of qualities of inorganic materials  |
| 177 | s2:275357702 | title | article | 2024 | - | - | A→A | Patent analysis using an ontology of qualities of inorganic materials  |
| 178 | openalex:W4312374205 | kept | conference-paper | 2022 | 10.1007/978-3-031-19433-7_14 | - | A→A | POSO: A Generic Positioning System Ontology |
| 178 | s2:253021854 | title | article | 2022 | - | - | A→A | POSO: A Generic Positioning System Ontology |
| 179 | openalex:W7170069889 | kept | conference-paper | 2026 | 10.1007/978-3-032-42029-9_19 | openalex:W7170069889 | A→A | ProbSPARQL: Querying Knowledge Graphs with Multi-Dimensional, Uncertai |
| 179 | s2:290395765 | title | article | 2026 | 10.48550/arxiv.2607.18262 | s2orc:290395765 | A→A | ProbSPARQL: Querying Knowledge Graphs with Multi-dimensional, Uncertai |
| 180 | s2:199602068 | kept | other | 2017 | - | - | C→C | Proceedings of the 2nd International Workshop on Semantics for Biodive |
| 180 | openalex:W2804331196 | title | paratext | 2017 | - | - | C→C | Proceedings of the 2nd International Workshop on Semantics for Biodive |
| 181 | openalex:W2096272792 | kept | article | 2013 | - | - | C→C | Processing online crop disease warning information via sensor networks |
| 181 | s2:35584472 | title | other | 2013 | - | - | C→C | Processing online crop disease warning information via sensor networks |
| 182 | openalex:W2264240156 | kept | article | 2015 | 10.14201/eks201516498117 | - | C→C | Providing pervasive Learning eXperiences by Combining Internet of Thin |
| 182 | s2:54717915 | title | other | 2015 | - | - | C→C | Providing pervasive Learning eXperiences by Combining Internet of Thin |
| 183 | openalex:W2737561684 | kept | article | 2013 | - | - | C→C | Publishing high-quality climate data on the semantic web |
| 183 | s2:65020891 | title | other | 2013 | - | - | C→C | Publishing high-quality climate data on the semantic web |
| 184 | openalex:W2111214339 | kept | article | 2015 | 10.1016/j.websem.2015.09.005 | - | C→C | Querying and integrating spatial–temporal information on the Web of Da |
| 184 | s2:20807723 | title | article | 2015 | 10.2139/ssrn.3199199 | s2orc:20807723 | D→C | Querying and Integrating Spatial–Temporal Information on the Web of Da |
| 185 | openalex:W2772564426 | kept | dissertation | 2015 | - | - | C→C | Rapid application development in the internet of things : a model-base |
| 185 | s2:31593215 | title | other | 2015 | - | - | C→C | Rapid application development in the internet of things: a model-based |
| 186 | openalex:W7239693165 | kept | conference-paper | 2022 | - | openalex:W7239693165 | A→A | Real-time building performance monitoring using semantic digital twins |
| 186 | s2:247546047 | title | article | 2021 | - | - | A→A | Real-time building performance monitoring using semantic digital twins |
| 187 | openalex:W2802243722 | kept | article | 2018 | 10.1007/s10694-018-0723-1 | - | B→B | Real-Time Fire Monitoring and Visualization for the Post-Ignition Fire |
| 187 | s2:254510980 | doi | other | 2018 | 10.1007/s10694-018-0723-1 | - | B→B | Real-Time Fire Monitoring and Visualization for the Post-Ignition Fire |
| 188 | openalex:W2999335778 | kept | conference-paper | 2019 | - | - | B→B | Recent progresses in data and knowledge integration for decision suppo |
| 188 | s2:202735354 | title | article | 2019 | - | - | B→B | Recent progresses in data and knowledge integration for decision suppo |
| 189 | openalex:W2787873144 | kept | conference-paper | 2017 | - | - | C→C | Reusing Domain Ontologies in Linked Building Data: The Case of Buildin |
| 189 | s2:33738231 | title | article | 2017 | - | - | C→C | Reusing Domain Ontologies in Linked Building Data: The Case of Buildin |
| 190 | openalex:W4388507191 | kept | article | 2016 | 10.59490/abe.2016.18.1399 | - | C→C | Revisiting Urban Dynamics through Social Urban Data |
| 190 | s2:113602535 | title | article | 2016 | 10.7480/abe.2016.18 | - | C→C | Revisiting Urban Dynamics through Social Urban Data |
| 191 | openalex:W1546684530 | kept | dissertation | 2013 | - | - | C→C | Rule-based semantic sensing platform for activity monitoring |
| 191 | s2:2514695 | title | other | 2013 | - | - | C→C | Rule-based semantic sensing platform for activity monitoring |
| 192 | openalex:W2345190181 | kept | dissertation | 2016 | 10.26083/tuprints-00005366 | - | C→C | Runtime Support for Quality of Information Requirements in Event-based |
| 192 | s2:44363332 | title | other | 2016 | - | - | C→C | Runtime support for quality of information requirements in event-based |
| 193 | openalex:W4312390026 | kept | conference-paper | 2022 | 10.1007/978-3-031-19433-7_48 | openalex:W4312390026 | A→A | SeLoC-ML: Semantic Low-Code Engineering for Machine Learning Applicati |
| 193 | s2:250643964 | title | article | 2022 | 10.48550/arxiv.2207.08818 | s2orc:250643964 | A→A | SeLoC-ML: Semantic Low-Code Engineering for Machine Learning Applicati |
| 194 | openalex:W2761950434 | kept | dissertation | 2017 | - | - | C→C | Semantic Description of IoT Security for Smart Grid |
| 194 | s2:54923094 | title | other | 2017 | - | - | C→C | Semantic Description of IoT Security for Smart Grid |
| 195 | openalex:W2024425202 | kept | conference-paper | 2013 | 10.1109/skg.2013.9 | - | C→C | Semantic-Driven Configuration of Internet of Things Middleware |
| 195 | openalex:W2950273622 | arxiv | preprint | 2013 | 10.48550/arxiv.1309.1515 | - | C→C | Semantic-driven Configuration of Internet of Things Middleware |
| 196 | openalex:W3095575591 | kept | conference-paper | 2020 | - | - | A→A | Semantic-driven modelling of context and entity profile for maritime s |
| 196 | s2:235415447 | title | article | 2020 | - | - | A→A | Semantic-driven modelling of context and entity profile for maritime s |
| 197 | openalex:W4406810616 | kept | conference-paper | 2025 | 10.1007/978-3-031-78572-6_1 | openalex:W4406810616 | A→A | Semantic-Enhanced Digital Twin for Industrial Working Environments |
| 197 | s2:274790553 | title | other |  | - | - | A→A | Semantic-enhanced Digital Twin for Industrial Working Environments |
| 198 | openalex:W1514690261 | kept | conference-paper | 2015 | 10.1109/mobserv.2015.51 | - | C→C | Semantic Gateway as a Service Architecture for IoT Interoperability |
| 198 | openalex:W2951228432 | arxiv | preprint | 2014 | 10.48550/arxiv.1410.4977 | - | C→C | Semantic Gateway as a Service architecture for IoT Interoperability |
| 199 | openalex:W2213479278 | kept | conference-paper | 2014 | - | - | C→C | Semantic Integration of Sensor Measurements and Human Self-observation |
| 199 | s2:55952537 | title | other | 2014 | - | - | C→C | Semantic Integration of Sensor Measurements and Human Self-observation |
| 200 | openalex:W3023529567 | kept | article | 2019 | - | - | A→A | Semantic interoperability and interrater agreement in annotation of Io |
| 200 | s2:216554934 | title | article | 2019 | - | - | A→A | Semantic Interoperability and Interrater Agreement in Annotation of Io |
| 201 | openalex:W3164349981 | kept | book-chapter | 2021 | 10.1007/978-3-030-48200-8_4-1 | - | B→B | Semantic Interoperability as Key for a NDE 4.0 Data Management |
| 201 | openalex:W4225963797 | title | book-chapter | 2022 | 10.1007/978-3-030-73206-6_4 | - | B→B | Semantic Interoperability as Key for a NDE 4.0 Data Management |
| 202 | openalex:W4406713429 | kept | book-chapter | 2025 | 10.1007/978-3-030-48200-8_4-2 | - | B→B | Semantic Interoperability as Key for an NDE 4.0 Data Management |
| 202 | openalex:W4410808373 | title | book-chapter | 2025 | 10.1007/978-3-031-84477-5_4 | - | B→B | Semantic Interoperability as Key for an NDE 4.0 Data Management |
| 203 | openalex:W2973068029 | kept | conference-paper | 2019 | 10.1007/978-3-030-30859-9_5 | - | A→A | Semantic Interoperability in IoT: A Systematic Mapping |
| 203 | s2:239363669 | doi | other | 2019 | 10.1007/978-3-030-30859-9_5 | - | A→A | Semantic Interoperability in IoT: A Systematic Mapping |
| 204 | openalex:W2171306738 | kept | article | 2014 | - | - | C→C | Semantic Modelling of Smart City Data |
| 204 | s2:264403456 | title | other | 2014 | - | - | C→C | Semantic Modelling of Smart City Data |
| 205 | openalex:W2141273062 | kept | article | 2012 | 10.1109/mic.2012.20 | - | C→C | Semantic Perception: Converting Sensory Observations to Abstractions |
| 205 | s2:269615081 | title | other | 2012 | - | - | C→C | Semantic Perception: Converting Sensory Observations to Abstractions |
| 206 | openalex:W2899003718 | kept | conference-paper | 2018 | - | - | B→B | Semantic Preventive Conservation of Cultural Heritage Collections. |
| 206 | s2:51943869 | title | article | 2018 | - | - | B→B | Semantic Preventive Conservation of Cultural Heritage Collections |
| 207 | openalex:W1575579109 | kept | conference-paper | 2011 | - | - | C→C | Semantic sensor data search in a large-scale federated sensor network |
| 207 | s2:15463443 | title | article | 2011 | - | - | C→C | Semantic Sensor Data Search in a Large-Scale Federated Sensor Network |
| 208 | openalex:W4297042567 | kept | article | 2022 | 10.1016/j.ecoinf.2022.101821 | openalex:W4297042567 | B→B | Semantic sensor network ontology based decision support system for for |
| 208 | s2:248006013 | title | article | 2022 | 10.48550/arxiv.2204.03059 | s2orc:248006013 | B→B | Semantic Sensor Network Ontology based Decision Support System for For |
| 209 | openalex:W2919426675 | kept | conference-paper | 2018 | - | - | B→B | Semantic Technologies for the Modeling of Condition Monitoring Knowled |
| 209 | s2:59605691 | title | article | 2018 | - | - | B→B | Semantic Technologies for the Modeling of Condition Monitoring Knowled |
| 210 | openalex:W2545072743 | kept | conference-paper | 2016 | 10.13140/rg.2.1.3690.4564 | - | C→C | Semantic Web meets Internet of Things (IoT) and Web of Things (WoT) |
| 210 | s2:63714944 | title | review | 2016 | - | - | C→C | Semantic web meets internet of things (IoT) and web of things (WoT) |
| 211 | openalex:W2934155336 | kept | conference-paper | 2019 | 10.1109/hase.2019.00014 | openalex:W2934155336 | B→B | Semantically Enhanced Time Series Databases in IoT-Edge-Cloud Infrastr |
| 211 | s2:60440685 | title | article | 2019 | 10.48550/arxiv.1902.03533 | s2orc:60440685 | B→B | Semantically Enhanced Time Series Databases in IoT-Edge-Cloud Infrastr |
| 212 | openalex:W3118885154 | kept | article | 2020 | 10.1561/2300000059 | openalex:W3118885154 | A→A | Semantics for Robotic Mapping, Perception and Interaction: A Survey |
| 212 | s2:230433882 | title | article | 2021 | 10.1561/9781680837698 | - | A→A | Semantics for Robotic Mapping, Perception and Interaction: A Survey |
| 213 | openalex:W2592548749 | kept | conference-paper | 2015 | - | - | C→C | Sémantique et Internet des objets : d'un état de l'art à une ontologie |
| 213 | s2:34085359 | title | article | 2015 | - | - | C→C | Sémantique et Internet des objets : d'un état de l'art à une ontologie |
| 214 | openalex:W4392629033 | kept | conference-paper | 2023 | 10.26868/25222708.2023.1611 | openalex:W4392629033 | A→A | Semi-automated thermal envelope model setup for adaptive model predict |
| 214 | s2:259316580 | title | article | 2023 | 10.48550/arxiv.2307.00638 | s2orc:259316580 | A→A | Semi-automated Thermal Envelope Model Setup for Adaptive Model Predict |
| 215 | openalex:W3202612503 | kept | article | 2021 | 10.1016/j.websem.2021.100664 | openalex:W3202612503 | A→A | SemML: Facilitating development of ML models for condition monitoring  |
| 215 | openalex:W3208720461 | title | preprint | 2021 | 10.2139/ssrn.3945440 | openalex:W3208720461 | A→A | SemML: Facilitating Development of ML Models for Condition Monitoring  |
| 216 | openalex:W2529925779 | kept | article | 2013 | - | - | C→C | SemSOS : an Architecture for Query, Insertion, and Discovery for Seman |
| 216 | s2:64451348 | title | other | 2013 | - | - | C→C | SemSOS : an Architecture for Query, Insertion, and Discovery for Seman |
| 217 | openalex:W2396807700 | kept | conference-paper | 2014 | - | - | C→C | Sensor Data Provenance: SSNO and PROV-O Together At Last. |
| 217 | s2:15840482 | title | article | 2014 | - | - | C→C | Sensor Data Provenance: SSNO and PROV-O Together At Last |
| 218 | openalex:W7213988600 | kept | conference-paper | 2026 | 10.1109/escience70237.2026.00189 | openalex:W7213988600 | A→A | SensorWF: A FAIR Generalizable Workflow Framework for Scientific Time- |
| 218 | s2:292193946 | title | preprint | 2026 | - | s2orc:292193946 | A→A | SensorWF: A FAIR Generalizable Workflow Framework for Scientific Time- |
| 219 | openalex:W3126045020 | kept | preprint | 2020 | 10.20944/preprints202002.0326.v1 | - | A→A | Serverless GEO Labels for the Semantic Sensor Web |
| 219 | openalex:W3007519747 | title | preprint | 2020 | 10.20944/preprints202002.0326.v2 | - | A→A | Serverless GEO Labels for the Semantic Sensor Web |
| 220 | openalex:W2295835615 | kept | article | 2013 | - | - | C→C | Short paper: assessing the quality of semantic sensor data |
| 220 | s2:2148014 | title | article | 2013 | - | - | C→C | Short Paper: Assessing the Quality of Semantic Sensor Data |
| 221 | openalex:W2396004559 | kept | article | 2013 | - | - | C→C | Short paper: citizen sensing within a real-time passenger information  |
| 221 | s2:2831617 | title | article | 2013 | - | - | C→C | Short Paper: Citizen Sensing within a Real Time Passenger Information  |
| 222 | openalex:W2395575959 | kept | article | 2012 | - | - | C→C | Short paper: semantic annotations for sensor open data |
| 222 | s2:17670778 | title | article | 2012 | - | - | C→C | Short Paper: Semantic Annotations for Sensor Open Data |
| 223 | openalex:W3113093152 | kept | book-chapter | 2021 | 10.1007/978-3-030-15145-4_66-1 | - | A→A | Smart Mobility Ontology: Current Trends and Future Directions |
| 223 | openalex:W4285541111 | title | book-chapter | 2021 | 10.1007/978-3-030-69698-6_66 | - | A→A | Smart Mobility Ontology: Current Trends and Future Directions |
| 223 | s2:229213317 | title | article | 2020 | 10.48550/arxiv.2012.08622 | s2orc:229213317 | A→A | Smart Mobility Ontology: Current Trends and Future Directions |
| 224 | openalex:W2893797315 | kept | conference-paper | 2018 | - | - | A→A | SmartEnv Ontology in E-care@home |
| 224 | s2:52300644 | title | article | 2018 | - | - | A→A | SmartEnv Ontology in E-care@home |
| 225 | openalex:W3109360565 | kept | article | 2020 | - | - | B→B | Smartphone Devices in Smart Environments: Ambient Assisted Living Appr |
| 225 | s2:229596615 | title | other | 2020 | - | - | B→B | Smartphone Devices in Smart Environments: Ambient Assisted Living Appr |
| 226 | openalex:W2183783516 | kept | article | 2014 | - | - | C→C | Social Web Meets Sensor Web: From User-Generated Content to Linked Cro |
| 226 | s2:7845859 | title | article | 2014 | - | - | C→C | Social Web Meets Sensor Web: From User-Generated Content to Linked Cro |
| 227 | openalex:W2803689195 | kept | article | 2018 | 10.1016/j.websem.2018.06.003 | - | A→A | SOSA: A lightweight ontology for sensors, observations, samples, and a |
| 227 | openalex:W3169145163 | title | preprint | 2018 | 10.2139/ssrn.3248499 | openalex:W3169145163 | B→A | SOSA: A Lightweight Ontology for Sensors, Observations, Samples, and A |
| 228 | openalex:W2396543429 | kept | article | 2012 | - | - | C→C | SPARQL-based applications for RDF-encoded sensor data |
| 228 | s2:17682124 | title | article | 2012 | - | - | C→C | SPARQL-Based Applications for RDF-Encoded Sensor Data |
| 229 | openalex:W3108470713 | kept | conference-paper | 2020 | - | - | A→A | Spatial Awareness for the Deafblind in Natural Language Presentation u |
| 229 | s2:229576616 | title | other | 2020 | - | - | A→A | Spatial Awareness for the Deafblind in Natural Language Presentation u |
| 230 | openalex:W2774255071 | kept | conference-paper | 2011 | - | - | C→C | StarFL : a new metadata language for sensor descriptions : or : why do |
| 230 | s2:33609370 | title | other | 2011 | - | - | C→C | StarFL : a new metadata language for sensor descriptions : or : why do |
| 231 | openalex:W7204531055 | kept | conference-paper | 2026 | 10.1007/978-3-032-41867-8_11 | openalex:W7204531055 | A→A | STREAM: An Objective-Driven and Uncertainty-Aware Framework for Indust |
| 231 | s2:291383035 | title | article | 2026 | 10.48550/arxiv.2608.26754 | s2orc:291383035 | A→A | STREAM: An Objective-Driven and Uncertainty-Aware Framework for Indust |
| 232 | openalex:W2604957113 | kept | article | 2016 | 10.1504/ijmso.2016.083507 | - | C→C | StreamJess: a stream reasoning framework for water quality monitoring |
| 232 | s2:30615521 | title | article | 2016 | 10.1504/ijmso.2016.10004248 | - | C→C | StreamJess: a stream reasoning framework for water quality monitoring |
| 233 | openalex:W3203252760 | kept | conference-paper | 2021 | - | - | A→A | Structuring and Accessing Knowledge for Historical and Streaming Digit |
| 233 | s2:238207636 | title | article | 2021 | - | - | A→A | Structuring and Accessing Knowledge for Historical and Streaming Digit |
| 234 | openalex:W2566203773 | kept | conference-paper | 2016 | - | - | C→C | Survey of Internet-of-Things platforms |
| 234 | s2:46963651 | title | review | 2016 | - | - | C→C | Survey of Internet-of-Things platforms |
| 235 | openalex:W2614500094 | kept | conference-paper | 2013 | - | - | C→C | Sustainability, scalability, and sensor discovery with cloud robotics |
| 235 | s2:114577420 | title | other | 2013 | - | - | C→C | Sustainability, scalability, and sensor discovery with cloud robotics |
| 236 | openalex:W581141400 | kept | dissertation | 2015 | - | - | C→C | Task allocation in the Internet of Things |
| 236 | s2:46172838 | title | other | 2015 | - | - | C→C | Task allocation in the Internet of Things |
| 237 | openalex:W2974918845 | kept | article | 2016 | - | - | C→C | The concept of a mobile air quality monitoring system for Warsaw |
| 237 | s2:203940319 | title | other | 2016 | - | - | C→C | The concept of a mobile air quality monitoring system for Warsaw |
| 238 | openalex:W2394660805 | kept | article | 2014 | - | - | C→C | The DemaWare service-oriented AAL platform for people with Dementia |
| 238 | s2:632823 | title | article | 2014 | - | - | C→C | The DemaWare service-oriented AAL platform for people with dementia |
| 239 | openalex:W7135626701 | kept | conference-paper | 2023 | - | openalex:W7135626701 | A→A | The Expertise Ontology: Modeling Expertise in the Context of Emergency |
| 239 | s2:267682729 | title | article | 2023 | - | - | A→A | The Expertise Ontology: Modeling Expertise in the Context of Emergency |
| 240 | openalex:W7239644249 | kept | conference-paper | 2024 | - | openalex:W7239644249 | A→A | The HIP ontology: A formal framework to support disaster risk reductio |
| 240 | s2:275357709 | title | article | 2024 | - | - | A→A | The HIP ontology: A formal framework to support disaster risk reductio |
| 241 | openalex:W4405283898 | kept | article | 2024 | 10.1016/j.websem.2024.100842 | openalex:W4405283898 | A→A | The KnowWhereGraph ontology |
| 241 | s2:273482761 | preprint | article | 2024 | 10.48550/arxiv.2410.13948 | s2orc:273482761 | A→A | The KnowWhereGraph Ontology |
| 242 | openalex:W7135994103 | kept | conference-paper | 2023 | - | openalex:W7135994103 | A→A | The KnowWhereGraph Ontology: A Showcase |
| 242 | s2:267682668 | title | article | 2023 | - | - | A→A | The KnowWhereGraph Ontology: A Showcase |
| 243 | openalex:W3092391526 | kept | article | 2020 | - | openalex:W3092391526 | B→B | The Role of Information and Communication Technology in Poultry Broile |
| 243 | s2:225112090 | title | review | 2020 | - | - | B→B | The Role of Information and Communication Technology in Poultry Broile |
| 244 | openalex:W2278296642 | kept | conference-paper | 2013 | - | - | C→C | The role of linked data and the semantic web in building operation |
| 244 | s2:54811072 | title | other | 2013 | - | - | C→C | The role of linked data and the semantic web in building operation |
| 245 | openalex:W3013413982 | kept | conference-paper | 2019 | - | - | A→A | The Semantic Sensor Network Ontology, Revamped |
| 245 | s2:214613427 | title | article | 2019 | - | - | A→A | The Semantic Sensor Network Ontology, Revamped |
| 246 | openalex:W2102802363 | kept | article | 2012 | 10.1016/j.websem.2012.05.003 | - | C→C | The SSN ontology of the W3C semantic sensor network incubator group |
| 246 | openalex:W3160362714 | title | preprint | 2012 | 10.2139/ssrn.3198991 | - | C→C | The SSN Ontology of the W3C Semantic Sensor Network Incubator Group |
| 247 | openalex:W845866633 | kept | article | 2014 | 10.4018/ijswis.2014100101 | - | C→C | The Ubiquitous Semantic Web |
| 247 | openalex:W4234801622 | title | book-chapter | 2015 | 10.4018/978-1-4666-9466-8.ch013 | - | C→C | The Ubiquitous Semantic Web |
| 247 | openalex:W4240245436 | title | book-chapter | 2015 | 10.4018/978-1-4666-8751-6.ch091 | - | C→C | The Ubiquitous Semantic Web |
| 248 | openalex:W2469981665 | kept | article | 2016 | - | - | C→C | Toward Semantic Sensor Data Archives on the Web |
| 248 | s2:998236 | title | article | 2016 | - | - | C→C | Toward Semantic Sensor Data Archives on the Web |
| 249 | openalex:W3186649559 | kept | preprint | 2021 | 10.36227/techrxiv.14906277.v1 | - | A→A | Towards a Life Cycle for IoT Applications Development |
| 249 | openalex:W4250570722 | title | preprint | 2021 | 10.36227/techrxiv.14906277 | - | A→A | Towards a Life Cycle for IoT Applications Development |
| 250 | openalex:W2118167481 | kept | article | 2015 | 10.1002/ett.2931 | - | C→C | Towards a smart city based on cloud of things, a survey on the smart c |
| 250 | s2:8657075 | title | article | 2014 | 10.1145/2633661.2633667 | - | C→C | Towards a smart city based on cloud of things, a survey on the smart c |
| 251 | openalex:W2894466438 | kept | conference-paper | 2018 | - | - | A→A | Towards adaptive anomaly detection and root cause analysis by automate |
| 251 | s2:52305382 | title | article | 2018 | - | - | A→A | Towards Adaptive Anomaly Detection and Root Cause Analysis by Automate |
| 252 | openalex:W2185346321 | kept | article | 2014 | - | - | C→C | Towards an Environmental Information System for Semantic Stream Data |
| 252 | s2:16567945 | title | article | 2014 | - | - | C→C | Towards an Environmental Information System for Semantic Stream Data |
| 253 | openalex:W7239683263 | kept | conference-paper | 2026 | - | openalex:W7239683263 | A→A | Towards an Ontology-based System to Foster Older Adults’ Mental Health |
| 253 | s2:286230124 | title | article | 2025 | - | - | A→A | Towards an Ontology-based System to Foster Older Adults' Mental Health |
| 254 | openalex:W7239604225 | kept | conference-paper | 2022 | - | openalex:W7239604225 | B→B | Towards an Ontology of Offshore Petroleum Production Equipment |
| 254 | s2:252877406 | title | article | 2022 | - | - | B→B | Towards an Ontology of Offshore Petroleum Production Equipment |
| 255 | openalex:W2605398534 | kept | book-chapter | 2017 | 10.4018/978-1-5225-2498-4.ch002 | - | C→C | Towards Automation of IoT Analytics |
| 255 | openalex:W4229778854 | title | book-chapter | 2017 | 10.4018/978-1-5225-3422-8.ch041 | - | C→C | Towards Automation of IoT Analytics |
| 256 | openalex:W2217492059 | kept | article | 2013 | - | - | C→C | Towards diagrammatic ontology patterns |
| 256 | s2:43193334 | title | article | 2013 | - | - | C→C | Towards Diagrammatic Ontology Patterns |
| 257 | openalex:W2397305389 | kept | article | 2014 | - | - | C→C | Towards efficient processing of RDF data streams: short paper |
| 257 | s2:6476090 | title | article | 2014 | - | - | C→C | Towards Efficient Processing of RDF Data Streams - Short Paper |
| 258 | openalex:W4404724603 | kept | conference-paper | 2024 | 10.1007/978-981-96-0573-6_18 | openalex:W4404724603 | A→A | Towards Enhancing Linked Data Retrieval in Conversational UIs Using La |
| 258 | s2:272832621 | title | article | 2024 | 10.48550/arxiv.2409.16220 | s2orc:272832621 | A→A | Towards Enhancing Linked Data Retrieval in Conversational UIs using La |
| 259 | openalex:W2934086428 | kept | conference-paper | 2018 | - | - | B→B | Towards Flexible Assistive Robots Using Artificial Intelligence. |
| 259 | s2:84837233 | title | article | 2018 | - | - | B→B | Towards Flexible Assistive Robots Using Artificial Intelligence |
| 260 | openalex:W2995047150 | kept | book | 2019 | 10.13140/rg.2.2.26825.29282 | openalex:W2995047150 | A→A | Towards Semantic Interoperability Standards based on Ontologies |
| 260 | s2:267913004 | title | other | 2019 | - | - | A→A | Towards semantic interoperability standards based on ontologies |
| 261 | openalex:W7239684622 | kept | conference-paper | 2025 | - | openalex:W7239684622 | A→A | Towards Semantics and Protocols for Contract Conclusion via the Web Ar |
| 261 | s2:281199425 | title | article | 2025 | - | - | A→A | Towards Semantics and Protocols for Contract Conclusion via the Web Ar |
| 262 | openalex:W4401630082 | kept | article | 2024 | 10.1016/j.ecoinf.2024.102773 | openalex:W4401630082 | A→A | Traits.build: A data model, workflow and R package for building harmon |
| 262 | s2:267637423 | title | article | 2024 | 10.1101/2024.02.11.579848 | - | A→A | traits.build: a data model, workflow and R package for building harmon |
| 263 | openalex:W2892431729 | kept | article | 2018 | - | - | B→B | Two Ontology Design Patterns toward Energy Efficiency in Buildings. |
| 263 | s2:52194927 | title | article | 2018 | - | - | B→B | Two Ontology Design Patterns toward Energy Efficiency in Buildings |
| 264 | openalex:W2945367763 | kept | dissertation | 2019 | - | - | B→B | Um modelo ontológico e um serviço de gerenciamento de dados de apoio à |
| 264 | s2:181327200 | title | other | 2019 | - | - | B→B | Um modelo ontológico e um serviço de gerenciamento de dados de apoio à |
| 265 | openalex:W7239489726 | kept | conference-paper | 2025 | - | openalex:W7239489726 | A→A | Uma abordagem ontológica para dados de sensores e informacionais em pl |
| 265 | s2:276508085 | title | article | 2024 | - | - | A→A | Uma abordagem ontológica para dados de sensores e informacionais em pl |
| 266 | openalex:W3081541794 | kept | conference-paper | 2016 | - | - | C→C | Un modèle pour l'intégration sémantique de données géolocalisées liées |
| 266 | s2:264419428 | title | other | 2016 | - | - | C→C | Un modèle pour l'intégration sémantique de données géolocalisées liées |
| 267 | openalex:W2552625745 | kept | dissertation | 2012 | - | - | C→C | Ús de Sensor Web Enablement per a gestió de dades marines i accés al s |
| 267 | s2:113851518 | title | other | 2012 | - | - | C→C | Ús de Sensor Web Enablement per a gestió de dades marines i accés al s |
| 268 | openalex:W2943846384 | kept | conference-paper | 2016 | - | - | C→C | User-friendly and scalable platform for the design of intelligent IoT  |
| 268 | s2:39872806 | title | article | 2016 | - | - | C→C | User-Friendly and Scalable Platform for the Design of Intelligent IoT  |
| 269 | openalex:W2402732804 | kept | article | 2012 | - | - | C→C | Using CDISC ODM and the RDF Data Cube for the Semantic Enrichment of L |
| 269 | s2:17555285 | title | article | 2012 | - | - | C→C | Using CDISC ODM and the RDF Data Cube for the Semantic Enrichment of L |
| 270 | openalex:W3118021627 | kept | article | 2020 | - | - | A→A | Using Semantic Technologies to Manage a Data Lake: Data Catalog, Prove |
| 270 | s2:229357020 | title | article | 2020 | - | - | A→A | Using Semantic Technologies to Manage a Data Lake: Data Catalog, Prove |
| 271 | s2:294607147 | kept | review | 2020 | - | - | B→B | UvA-DARE (Digital Academic |
| 271 | s2:294607163 | title | review | 2020 | - | - | B→B | UvA-DARE (Digital Academic |
| 271 | s2:294818253 | title | review |  | - | - | C→B | UvA-DARE (Digital Academic |
| 271 | s2:294832469 | title | review |  | - | - | C→B | UvA-DARE (Digital Academic |
| 271 | s2:294842502 | title | review |  | - | - | C→B | UvA-DARE (Digital Academic |
| 271 | s2:294846097 | title | review |  | - | - | C→B | UvA-DARE (Digital Academic |
| 271 | s2:294863969 | title | review |  | - | - | C→B | UvA-DARE (Digital Academic |
| 271 | s2:294867091 | title | review |  | - | - | C→B | UvA-DARE (Digital Academic |
| 271 | s2:294869865 | title | review |  | - | - | C→B | UvA-DARE (Digital Academic |
| 271 | s2:294872196 | title | review |  | - | - | C→B | UvA-DARE (Digital Academic |
| 271 | s2:295013123 | title | review |  | - | - | C→B | UvA-DARE (Digital Academic |
| 271 | s2:295051974 | title | review |  | - | - | C→B | UvA-DARE (Digital Academic |
| 271 | s2:295059887 | title | review |  | - | - | C→B | UvA-DARE (Digital Academic |
| 271 | s2:295089288 | title | review |  | - | - | C→B | UvA-DARE (Digital Academic |
| 271 | s2:295092092 | title | review |  | - | - | C→B | UvA-DARE (Digital Academic |
| 271 | s2:295104900 | title | review |  | - | - | C→B | UvA-DARE (Digital Academic |
| 271 | s2:295107808 | title | review |  | - | - | C→B | UvA-DARE (Digital Academic |
| 271 | s2:295118161 | title | review |  | - | - | C→B | UvA-DARE (Digital Academic |
| 271 | s2:295121996 | title | review |  | - | - | C→B | UvA-DARE (Digital Academic |
| 271 | s2:295155609 | title | review |  | - | - | C→B | UvA-DARE (Digital Academic |
| 271 | s2:295263659 | title | review |  | - | - | C→B | UvA-DARE (Digital Academic |
| 271 | s2:295277675 | title | review |  | - | - | C→B | UvA-DARE (Digital Academic |
| 272 | s2:294607142 | kept | review | 2020 | - | - | B→B | UvA-DARE (Digital Academic Repository) |
| 272 | s2:294607150 | title | review | 2020 | - | - | B→B | UvA-DARE (Digital Academic Repository) |
| 272 | s2:294607159 | title | review | 2020 | - | - | B→B | UvA-DARE (Digital Academic Repository) |
| 273 | openalex:W2504906115 | kept | book-chapter | 2016 | 10.4018/978-1-4666-9845-1.ch049 | - | C→C | Web-Based Information Exploration of Sensor Web Using the HTML5/X3D In |
| 273 | openalex:W4247093761 | title | book-chapter | 2015 | 10.4018/978-1-4666-8147-7.ch009 | - | C→C | Web-Based Information Exploration of Sensor Web Using the HTML5/X3D In |
| 274 | openalex:W4399448648 | kept | conference-paper | 2024 | - | openalex:W4399448648 | A→A | Web of Simulation Ontology (WoSO): Integration of Building Performance |
| 274 | s2:274179345 | title | article | 2024 | - | - | A→A | Web of Simulation Ontology (WoSO): Integration of Building Performance |
| 275 | openalex:W2189563745 | kept | article | 2012 | - | - | C→C | Web Semantics: Science, Services and Agents on the World Wide Web |
| 275 | s2:260488749 | title | review | 2012 | - | - | C→C | Web Semantics: Science, Services and Agents on the World Wide Web |
| 276 | openalex:W2756690326 | kept | conference-paper | 2017 | - | - | C→C | What do Biodiversity Scholars Search for? Identifying High-Level Entit |
| 276 | s2:42103706 | title | article | 2017 | - | - | C→C | What do Biodiversity Scholars Search for? Identifying High-Level Entit |
| 277 | openalex:W2404116442 | kept | article | 2011 | - | - | C→C | What now and where next for the w3c semantic sensor networks incubator |
| 277 | s2:7867428 | title | article | 2011 | - | - | C→C | What Now and Where Next for the W3C Semantic Sensor Networks Incubator |
| 278 | openalex:W2085508357 | kept | article | 2015 | 10.1109/mic.2015.50 | - | C→C | Where Is Everywhere: Bringing Location to the Web |
| 278 | s2:264674194 | title | other | 2015 | - | - | C→C | Where Is Everywhere: Bringing Location to the Web |
| 279 | openalex:W2783552289 | kept | conference-paper | 2016 | - | - | C→C | WiseNET: smart camera network combined with ontological reasoning for  |
| 279 | s2:55311947 | title | other | 2016 | - | - | C→C | WiseNET: smart camera network combined with ontological reasoning for  |
| 280 | openalex:W146709169 | kept | article | 2014 | - | - | C→C | XGSN: An Open-source Semantic Sensing Middleware for the Web of Things |
| 280 | s2:11508877 | title | article | 2014 | - | - | C→C | XGSN: An Open-source Semantic Sensing Middleware for the Web of Things |

