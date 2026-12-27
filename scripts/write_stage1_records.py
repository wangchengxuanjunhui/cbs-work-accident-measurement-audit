# -*- coding: utf-8 -*-
import json, hashlib
from pathlib import Path
STAGE = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段1-B-工作事故调查测量审计")
CACHE = STAGE / "_cache"

lit = json.loads((STAGE / "stage1_cbs_lit_search.json").read_text(encoding="utf-8"))
lit["tool_searches"] = {
    "paper_search_calls": [
        {"query": "Netherlands work accidents CBS NEA self-reported occupational accidents trend 2014 2025", "sources": ["openalex", "crossref", "semanticscholar", "pubmed", "europepmc"], "status": "Crossref + Europe PMC answered; Semantic Scholar and OpenAlex rate-limited (OpenAlex retry after 24331 s)", "n_returned": 10},
        {"query": "occupational accident self-report survey measurement comparability surveillance Netherlands", "sources": ["openalex", "crossref", "semanticscholar", "pubmed", "europepmc"], "status": "PubMed + Europe PMC answered; OpenAlex/Semantic Scholar/Crossref rate-limited", "n_returned": 9},
        {"query": "work-related injury surveillance data quality underreporting self-reported survey audit", "sources": ["openalex", "crossref", "semanticscholar", "pubmed", "europepmc"], "status": "Crossref + Europe PMC answered; OpenAlex/Semantic Scholar rate-limited", "n_returned": 10},
        {"query": "self-employed occupational accidents survey Netherlands ZEA", "sources": ["openalex", "crossref", "semanticscholar", "pubmed", "europepmc"], "status": "Crossref + Europe PMC answered; OpenAlex/Semantic Scholar rate-limited", "n_returned": 10},
        {"query": "\"Counting injuries and illnesses in the workplace\" international review", "sources": ["openalex", "crossref", "semanticscholar", "pubmed", "europepmc"], "status": "Crossref + PubMed answered; Semantic Scholar/OpenAlex limited; found Tedone 2017 DOI 10.21916/mlr.2017.23", "n_returned": 8},
        {"query": "Nationale Enquete Arbeidsomstandigheden NEA occupational accidents self-reported", "sources": ["crossref", "pubmed", "europepmc"], "status": "Crossref answered; found Houtman 2025 DOI 10.5117/go2025.2.002.hout, Ozdemir 2020, Shannon 1979", "n_returned": 8},
        {"query": "occupational injury underreporting self-report versus register Netherlands", "sources": ["crossref", "pubmed", "europepmc"], "status": "Crossref + Europe PMC answered; found Benavides 2004, Wergeland 2012", "n_returned": 10},
        {"query": "work accident statistics survey redesign comparability trend break", "sources": ["crossref", "pubmed", "europepmc"], "status": "Europe PMC answered with mostly irrelevant hits; Crossref rate-limited; later Crossref direct search found Hungnes 2024 JOS", "n_returned": 8},
        {"query": "self-employed workers occupational accidents injury risk survey", "sources": ["crossref", "pubmed", "europepmc"], "status": "tool error (undefined toLowerCase) - no results; re-run via Europe PMC direct query EPMC5", "n_returned": 0},
    ],
    "google_scholar_calls": [
        {"query": "Netherlands occupational accidents self-reported survey NEA trend measurement", "n_returned": 10, "notable": ["Tedone 2017 Counting injuries and illnesses in the workplace: An international review", "Van Hooff & van den Bossche 2008 The Netherlands working conditions survey", "Janson et al. 2026 Self-reported physical work demands 2014-2023 DOI 10.1080/24725838.2025.2602712"]},
        {"query": "\"arbeidsongevallen\" NEA zelfstandig ondernemers ZEA CBS", "n_returned": 9, "notable": ["ZEA 2021 report PDF cbs.nl", "Jonkhout 2023 Precair werk en arbeidsongevallen (Stichting Arbeidsongevallen)", "Arbobalans 2022 (van den Heuvel, de Vroome, Gerritsma)", "Jonkhout 2022 Slachtoffers van arbeidsongevallen in beeld", "NEA 2022 methodologie PDF"]},
        {"query": "CBS arbeidsongevallen 2025 werknemers 2,5 procent nieuws", "n_returned": 10, "notable": ["Jonkhout 2023 Precair werk en arbeidsongevallen", "Houtman et al. 2025 Trends in burn-outklachten NEA DOI 10.5117/go2025.2.002.hout"]},
        {"query": "\"occupational accidents\" Netherlands trend NEA survey 2024 2025", "n_returned": 9, "notable": ["Popma & Brinkhuis 2026 Heat stress and social dialogue in the Netherlands (NEA context, Industrial Health)"]},
    ],
    "cnki_calls": [
        {"query": "工作事故 自报调查 监测 测量", "search_type": "主题", "total": 0, "note": "0 records"},
        {"query": "荷兰 职业伤害 监测 调查", "search_type": "主题", "total": 1, "note": "1 record: 徐昕晨 2025 新就业形态从业者职业伤害保障法律制度研究 (江西财经大学) - law/insurance, not relevant"},
    ],
    "grey_literature_and_official_sources": [
        {"source": "CBS StatLine 8 tables", "url": "https://opendata.cbs.nl/ODataApi/odata/", "status": "fetched and frozen 42 files"},
        {"source": "CBS NEA 2021 methodology report (TNO/CBS)", "url": "https://monitorarbeid.tno.nl/wp-content/uploads/sites/16/2023/10/NEA-2021-Methodologie-Digitoegankelijk.pdf", "status": "fetched 66 pages"},
        {"source": "CBS NEA 2022 research description", "url": "https://www.cbs.nl/nl-nl/longread/rapportages/2023/nationale-enquete-arbeidsomstandigheden--nea---2022-onderzoeksbeschrijving?onepage=true", "status": "fetched"},
        {"source": "CBS NEA 2024 research description", "url": "https://www.cbs.nl/nl-nl/longread/rapportages/2025/nationale-enquete-arbeidsomstandigheden--nea---2024-onderzoeksbeschrijving?onepage=true", "status": "fetched"},
        {"source": "CBS NEA 2025 research description", "url": "https://www.cbs.nl/nl-nl/longread/rapportages/2026/nationale-enquete-arbeidsomstandigheden--nea---2025-onderzoeksbeschrijving?onepage=true", "status": "fetched"},
        {"source": "CBS ZEA 2025 methodology report", "url": "https://www.cbs.nl/-/media/_pdf/2025/27/methodologischrapport_zea2025.pdf", "status": "fetched 52 pages"},
        {"source": "CBS ZEA 2021 report", "url": "https://www.cbs.nl/-/media/_pdf/2021/27/zea2021.pdf", "status": "fetched 116 pages"},
        {"source": "CBS ESAW research description page", "url": "https://www.cbs.nl/nl-nl/onze-diensten/methoden/onderzoeksomschrijvingen/korte-onderzoeksomschrijvingen/european-statistics-on-accidents-at-work--esaw--", "status": "fetched"},
        {"source": "Eurostat ESAW metadata annex (NL notes)", "url": "https://ec.europa.eu/eurostat/cache/metadata/Annexes/hsw_acc7_work_esms_an_1.pdf", "status": "fetched 3 pages"},
        {"source": "CBS news 14-1-2026 Minder werknemers met een arbeidsongeval", "url": "https://www.cbs.nl/nl-nl/nieuws/2026/03/minder-werknemers-met-een-arbeidsongeval", "status": "fetched"},
        {"source": "CBS news 14-5-2024 Vaakst arbeidsongeval met verzuim bij politie en brandweer", "url": "https://www.cbs.nl/nl-nl/nieuws/2024/20/vaakst-arbeidsongeval-met-verzuim-bij-politie-en-brandweer", "status": "fetched"},
        {"source": "Jonkhout 2022 Slachtoffers van arbeidsongevallen in beeld (Stichting Arbeidsongevallen)", "url": "https://www.stichtingarbeidsongevallen.nl/wp-content/uploads/2023/01/Definitief-rapport-Slachtoffers-van-arbeidsongevallen-in-beeld.pdf", "status": "identified via Google Scholar; not fetched"},
        {"source": "Jonkhout 2023 Precair werk en arbeidsongevallen (Stichting Arbeidsongevallen)", "url": "https://www.stichtingarbeidsongevallen.nl/wp-content/uploads/2023/08/Onderzoeksrapport-AO-Precair-en-kwetsbare-werkenden.pdf", "status": "identified via Google Scholar; not fetched"},
        {"source": "Arbobalans 2022 (van den Heuvel, de Vroome, Gerritsma)", "url": "https://monitorarbeid.tno.nl/wp-content/uploads/sites/16/2023/10/Arbobalans-2022.pdf", "status": "identified via Google Scholar; not fetched"},
    ],
    "search_gaps": [
        "OpenAlex API rate-limited throughout session (retry after ~24,000 s) - not searched",
        "Semantic Scholar API rate-limited on paper_search calls - only Crossref/PubMed/Europe PMC returned",
        "Crossref intermittently rate-limited (two queries returned rate limit)",
        "Scopus, Web of Science, Embase, CINAHL not searched (no access)",
        "CNKI searched 2 queries: 0 and 1 irrelevant law record",
        "Google Scholar searched 4 queries, top 10 each; only grey literature and one NEA trend paper found",
        "No full text read for peer-reviewed papers; abstracts/snippets only; official CBS/Eurostat/NEA/ ZEA documents read in full for relevant sections",
    ],
}
(STAGE / "stage1_cbs_lit_search.json").write_text(json.dumps(lit, ensure_ascii=False, indent=2), encoding="utf-8")
print("lit search json updated", len(json.dumps(lit, ensure_ascii=False)))

refs = [
    ("1", "Koppes LJ, van der Klauw M, Venema T", "Determinanten van arbeidsongevallen in Nederland: verschillen tussen een retrospectieve en prospectieve onderzoeksopzet", "Tijdschrift voor Arbeidsvraagstukken", 2014, "10.5117/2014.030.001.053", "CHECK (record first author formatted 'L.J. Koppes'; DOI and title match)"),
    ("2", "de Vroome EMM, Koppes LLJ, Smulders PGW, van den Bossche SNJ", "Verzuimmeting via zelfrapportage en registratie: verschillen tussen de Nationale Enquête Arbeidsomstandigheden en de Nationale Verzuim Statistiek", "TSG", 2010, "10.1007/bf03089552", "VERIFIED"),
    ("3", "Philipsen NJ", "Industrial Accidents and Occupational Diseases: Some Empirical Findings for The Netherlands, Belgium, Germany and Great Britain", "Tort and Insurance Law", 2007, "10.1007/978-3-211-71556-7_4", "VERIFIED"),
    ("4", "Tedone T", "Counting injuries and illnesses in the workplace: an international review", "Monthly Labor Review", 2017, "10.21916/mlr.2017.23", "VERIFIED"),
    ("5", "Bellamy LJ, Manuel HJ, Oh JIH", "Investigated Serious Occupational Accidents in The Netherlands, 1998-2009", "International Journal of Occupational Safety and Ergonomics", 2014, "10.1080/10803548.2014.11077033", "VERIFIED"),
    ("6", "van der Klauw M, Oude Hengel KM, Roozeboom MB, Koppes LLJ, Venema A", "Occupational accidents in the Netherlands: incidence, mental harm, and their relationship with psychosocial factors at work", "International Journal of Injury Control and Safety Promotion", 2014, "10.1080/17457300.2014.966119", "VERIFIED"),
    ("7", "Papazoglou IA, Aneziris ON, Bellamy LJ, et al.", "Uncertainty Assessment in the Quantification of Risk Rates of Occupational Accidents", "Risk Analysis", 2015, "10.1111/risa.12354", "VERIFIED"),
    ("8", "Molinero-Ruiz E, Pitarque S, Fondevila-McDonald A, et al.", "How reliable and valid is the coding of the variables of the European Statistics on Accidents at Work (ESAW)? A need to improve preventive public policies", "Safety Science", 2015, "10.1016/j.ssci.2015.05.005", "VERIFIED"),
    ("9", "Hungnes H, Skjerpen T, Hamre J, et al.", "Structural Break in the Norwegian Labor Force Survey Due to a Redesign During a Pandemic", "Journal of Official Statistics", 2024, "10.1177/0282423x241235267", "VERIFIED"),
    ("10", "Anderson NJ, Smith CK, Foley MP", "Work-related injury burden, workers' compensation claim filing, and barriers: Results from a statewide survey of janitors", "American Journal of Industrial Medicine", 2021, "10.1002/ajim.23319", "VERIFIED"),
    ("11", "Marcum J, Chin B, Anderson NJ, et al.", "Self-Reported Work-Related Injury or Illness - Washington, 2011-2014", "MMWR Morbidity and Mortality Weekly Report", 2017, "10.15585/mmwr.mm6611a6", "VERIFIED"),
    ("12", "Mohammadrezaei M, Meredith D, McNamara J", "Counting Farm Injuries and Fatalities: An Assessment of Irish Occupational Health and Safety Surveillance Data Systems", "Journal of Agromedicine", 2024, "10.1080/1059924x.2024.2317862", "VERIFIED"),
    ("13", "Janson B, Oude Hengel KM, Renaud L, et al.", "Self-Reported Physical Work Demands in the Dutch Working Population from 2014 to 2023: A Repeated Cross-Sectional Study", "IISE Transactions on Occupational Ergonomics and Human Factors", 2026, "10.1080/24725838.2025.2602712", "VERIFIED"),
    ("14", "Schenk L, Oberg M", "Comparing Data from the Poisons Information Centre with Employers' Accident Reports Reveal Under-Recognized Hazards at the Workplace", "Annals of Work Exposures and Health", 2018, "10.1093/annweh/wxy009", "VERIFIED"),
    ("15", "Pulido JA, Barrero LH, Mathiassen SE, et al.", "Correctness of Self-Reported Task Durations: A Systematic Review", "Annals of Work Exposures and Health", 2017, "10.1093/annweh/wxx094", "VERIFIED"),
    ("16", "Mueller W, Jones K, Mohamed H, et al.", "Recall of exposure in UK farmers and pesticide applicators: trends with follow-up time", "Annals of Work Exposures and Health", 2022, "10.1093/annweh/wxac002", "VERIFIED"),
    ("17", "Fouquet N, Bodin J, Chazelle E, et al.", "Use of Multiple Data Sources for Surveillance of Work-Related Chronic Low-Back Pain and Disc-Related Sciatica in a French Region", "Annals of Work Exposures and Health", 2018, "10.1093/annweh/wxy023", "VERIFIED"),
    ("18", "Hurtado DA, Greenspan SA, Vogt HP, et al.", "Does Experiencing an Injury Claim Impact Small Construction Company Leaders' Participation in a Fall Protection Survey?", "Annals of Work Exposures and Health", 2020, "10.1093/annweh/wxaa060", "VERIFIED"),
    ("19", "Ngabirano L, Fadel M, Leclerc A, et al.", "Comparison Between a Job-Exposure Matrix (JEM) Score and Self-Reported Exposures for Carrying Heavy Loads Over the Working Lifetime in the CONSTANCES Cohort", "Annals of Work Exposures and Health", 2020, "10.1093/annweh/wxaa015", "VERIFIED"),
]
rv = {
    "tool": "reference_verify (Crossref/DOI registries) 2026-12-27", "n_references": len(refs),
    "summary": "18 VERIFIED, 1 CHECK (Koppes 2014, initials formatting only; record exists with same DOI/title/year), 0 NOT FOUND",
    "retraction_check": "retraction_watch 19 DOIs: 0 changed, 4 unknown (unknown != clean); individual retraction_check on 8 DOIs (including the 4 oldest/non-journal items): all clear (Crossref no registered update notice); occasional lag caveat applies",
    "references": [{"id": r[0], "authors": r[1], "title": r[2], "venue": r[3], "year": r[4], "doi": r[5], "verify_status": r[6],
                    "retraction": "unknown in batch; 8 individually clear; batch reported 0 changed and 4 unknown"} for r in refs],
}
(STAGE / "stage1_cbs_ref_verify.json").write_text(json.dumps(rv, ensure_ascii=False, indent=2), encoding="utf-8")
print("ref verify json written")

# journal evidence snapshot summary
def sha_file(p):
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None
js = {
    "checked_at": "2026-12-27",
    "lock_snapshot": json.loads((STAGE / "journal_locks_check.json").read_text(encoding="utf-8")),
    "journal_pages": {
        "AWEH_about": {"url": "https://academic.oup.com/annweh/pages/About", "fetch_method": "read_page (Firecrawl cloud)", "status": "ok",
                        "scope_quote": "dedicated to presenting advances in exposure science supporting the recognition, quantification, and control of exposures at work, and epidemiological studies on their effects on human health and well-being; key question: Is this paper going to help readers better understand, quantify, and control conditions at work that adversely or positively affect health and well-being?; interests include methodologies and mechanisms that underlie the quantification and/or control of exposure and risk; policies and management approaches to reduce risk and improve health and well-being among workers",
                        "metrics": {"2025_IF": 2.1, "5yr_IF": 2.3, "rank": "231/443 Public, Environmental & Occupational Health", "median_first_decision": "9 days"}},
        "AWEH_instructions": {"url": "https://academic.oup.com/annweh/pages/General_Instructions", "fetch_method": "read_page (Firecrawl cloud)", "status": "ok",
                              "note": "original research must help reduce risk of ill-health from work; strong focus on assessment or control of exposures or exposure-health associations; single-anonymized peer review; suggest 2 reviewers; AI use disclosure"},
        "JOMT_about": {"url": "https://occupational-medicine-and-toxicology.biomedcentral.com/about", "fetch_method": "read_page local + requests", "status": "503 Backend unhealthy on 2026-12-27",
                       "fallback": "Aims & Scope snapshot from stage 1 B-28 (same date) in 阶段1-B-血铅监测测量审计/目标刊与自引核对_JOMT.md; must re-read official guideline at stage 3"},
        "IJOMEH_about": {"url": "https://ijomeh.eu/About-the-Journal,119.html", "fetch_method": "requests", "status": "ok", "sha256": sha_file(CACHE / "ijomeh_about.html"),
                          "scope_quote": "The Journal is dedicated to present the contemporary research in occupational and environmental health from all over the world. It publishes works concerning: occupational and environmental: medicine, epidemiology, hygiene and toxicology; ... agricultural hazards; work safety and injury and occupational health service; ...",
                          "apc": "PLN 5670 / EUR 1894 / USD 1973"},
        "IJOMEH_instructions": {"url": "https://ijomeh.eu/Instructions-for-Authors,120.html", "fetch_method": "requests", "status": "ok", "sha256": sha_file(CACHE / "ijomeh_instructions.html"),
                                 "note": "original papers max 30,000 characters incl spaces (body text without abstract/tables/figures/references); 6 keywords MeSH; APC 1,894 EUR"},
    },
    "aweh_selfcite_candidates": json.loads((STAGE / "aweh_focus_search.json").read_text(encoding="utf-8")) if (STAGE / "aweh_focus_search.json").exists() else None,
}
(STAGE / "journal_evidence_snapshot.json").write_text(json.dumps(js, ensure_ascii=False, indent=2), encoding="utf-8")
print("journal evidence written")
