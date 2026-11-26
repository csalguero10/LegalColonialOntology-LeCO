from __future__ import annotations

from pathlib import Path
from urllib.parse import unquote

import pandas as pd
import streamlit as st
from rdflib import Dataset, Graph, URIRef
from rdflib.namespace import RDF

ROOT = Path(__file__).resolve().parents[1]
ASSERTED = ROOT / "build" / "corpus" / "corpus_graph.ttl"
REASONED = ROOT / "build" / "corpus" / "corpus_reasoned.ttl"
DATASET = ROOT / "build" / "corpus" / "corpus_dataset.trig"
QUERY_DIR = ROOT / "queries" / "corpus"
QUALITY_DETAIL = ROOT / "build" / "shacl_quality_legal_analysis.csv"
QUALITY_SUMMARY = ROOT / "build" / "shacl_quality_legal_analysis_summary.csv"

LECO = "https://w3id.org/leco/ontology#"
LECO_GRAPH = "https://w3id.org/leco/graph/"

PREFIXES = """PREFIX leco: <https://w3id.org/leco/ontology#>
PREFIX rico: <https://www.ica.org/standards/RiC/ontology#>
PREFIX crm: <http://www.cidoc-crm.org/cidoc-crm/>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX prov: <http://www.w3.org/ns/prov#>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX owl: <http://www.w3.org/2002/07/owl#>
PREFIX dcterms: <http://purl.org/dc/terms/>
PREFIX foaf: <http://xmlns.com/foaf/0.1/>
PREFIX time: <http://www.w3.org/2006/time#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
"""

# ---------------------------------------------------------------------------
# Interface languages. Widgets store language-independent values (query kinds,
# LeCO class names, None for "all") and only *display* translated labels via
# format_func, so switching language keeps the current selections.
# ---------------------------------------------------------------------------
LANGUAGES = {"en": "English", "es": "Español"}

# query kind -> (English label, Spanish label)
QUERY_TYPES = {
    "documents": ("Corpus documents", "Documentos del corpus"),
    "participants": ("People and institutions taking part in acts", "Personas e instituciones que participan en actos"),
    "appeals": ("Appeals", "Apelaciones"),
    "decisions": ("Decisions and authorities", "Decisiones y autoridades"),
    "sanctions": ("Sanctions", "Sanciones"),
    "representation": ("Powers of attorney and representation", "Poder y representación"),
    "legal_arrangements": ("Legal arrangements (repartimiento/encomienda)", "Arreglos jurídicos (repartimiento/encomienda)"),
    "legal_arguments": ("Arguments and normative rules", "Argumentos y reglas normativas"),
    "offices": ("Offices", "Oficios"),
    "jurisdictions": ("Acts and jurisdictions", "Actos y jurisdicciones"),
    "concepts": ("Historical concepts", "Conceptos históricos"),
    "act_types": ("Act types", "Tipos de actos"),
}

# LeCO class (None = all) -> (English label, Spanish label)
ACT_TYPES = {
    None: ("All", "Todos"),
    "Appeal": ("Appeal", "Apelación"),
    "Sanction": ("Sanction", "Sanción"),
    "Appointment": ("Appointment", "Nombramiento"),
    "Investigation": ("Investigation", "Investigación"),
    "Appearance": ("Appearance", "Comparecencia"),
    "Petition": ("Petition", "Petición"),
    "Testimony": ("Testimony", "Testimonio"),
    "Notification": ("Notification", "Notificación"),
    "Presentation": ("Presentation", "Presentación"),
    "GrantOfPower": ("Power of attorney", "Poder"),
    "Proclamation": ("Proclamation", "Pregón"),
    "ReadingAct": ("Reading", "Lectura"),
    "Obedience": ("Obedience", "Obediencia"),
    "Oath": ("Oath", "Juramento"),
}

# Historical office names are kept in Spanish in both languages (with a gloss in English).
OFFICE_TYPES = {
    None: ("All", "Todos"),
    "MayorOfficeType": ("Alcalde (mayor)", "Alcalde"),
    "JudgeOfficeType": ("Juez (judge)", "Juez"),
    "RegidorOfficeType": ("Regidor (councillor)", "Regidor"),
    "BailiffOfficeType": ("Alguacil (bailiff)", "Alguacil"),
    "ProcuradorOfficeType": ("Procurador", "Procurador"),
    "NotaryOfficeType": ("Escribano (notary)", "Escribano"),
    "GovernorOfficeType": ("Gobernador (governor)", "Gobernador"),
    "CaptainOfficeType": ("Capitán (captain)", "Capitán"),
    "OidorOfficeType": ("Oidor (Audiencia judge)", "Oidor"),
    "CorregidorOfficeType": ("Corregidor", "Corregidor"),
    "AccountantOfficeType": ("Contador (accountant)", "Contador"),
    "CardinalOfficeType": ("Cardenal (cardinal)", "Cardenal"),
}

UI = {
    "en": {
        "caption": "Guided historical querying and SPARQL editor for the colonial knowledge graph.",
        "missing_artifact": "Missing artefact {path}. Build build/corpus/ first.",
        "sidebar_header": "Semantic source",
        "graph": "Graph",
        "asserted": "Asserted",
        "reasoned": "Reasoned",
        "triples": "Triples",
        "n_documents": "{n} documents in the dataset.",
        "reload": "Reload graphs",
        "tabs": ["Guided query", "SPARQL", "Explore entity", "Quality", "Help"],
        "guided_header": "Build a query without writing SPARQL",
        "what_query": "What do you want to query?",
        "document": "Document",
        "all_documents": "All documents",
        "max_results": "Maximum results",
        "act_type": "Act type",
        "office_type": "Office type",
        "only_known": "Only show cases where the relation is identified",
        "info_participants": "`hasParticipant` can point to people or institutions; the finer-grained role is modelled separately.",
        "info_concepts": "LeCO distinguishes the historical concept from the concrete use of that concept in a text.",
        "warn_jurisdictions": "With \"All\" act types, this query filters by leco:JurisdictionalAct, which is only assigned directly through OWL/RDFS reasoning. On the Asserted graph it will return no results unless you pick a specific act type or switch to Reasoned.",
        "warn_act_types": "For act hierarchies, the Reasoned graph is usually more complete.",
        "reasoned_doc_filter": "On the reasoned graph the document filter is applied by URI prefix, because reasoning does not preserve named graphs.",
        "run_query": "Run query",
        "show_sparql": "Show generated SPARQL",
        "n_results": "{n} result(s).",
        "download_results_csv": "Download results as CSV",
        "sparql_header": "SPARQL editor",
        "saved_query": "Saved query",
        "new_query": "New",
        "run_sparql": "Run SPARQL",
        "download_turtle": "Download Turtle",
        "n_rows": "{n} row(s).",
        "download_csv": "Download CSV",
        "search_header": "Search by name",
        "search_label": "Name or label (person, institution, office, concept...)",
        "search_placeholder": "Juan de Pineda, Cabildo, escribano...",
        "no_matches": "No matches.",
        "pick_result": "— pick one of the results —",
        "results": "Results",
        "explore_header": "Explore a URI",
        "uri_label": "URI of a person, institution, act, office, concept or segment",
        "uri_no_relations": "This URI has no relations in the selected graph.",
        "col_direction": "direction",
        "col_predicate": "predicate",
        "col_value": "value",
        "quality_header": "QUALITY completeness debt",
        "quality_caption": (
            "sh:Warning results of the QUALITY profile on build/tei_legal_curated (the current final layer). "
            "They do not block CORE: they express documented evidential incompleteness, not errors. See QUALITY.md §3."
        ),
        "quality_missing": "build/shacl_quality_legal_analysis_summary.csv was not found. Generate it with:",
        "quality_metric": "Documented QUALITY warnings",
        "all_m": "All",
        "all_f": "All",
        "property": "Property (result_path)",
        "top_patterns": "Most frequent patterns across the whole corpus (ignoring the filters above):",
        "no_result_path": "(no resultPath)",
        "download_summary_csv": "Download summary as CSV",
        "detail_expander": "Show individual cases (detail)",
        "detail_missing": "build/shacl_quality_legal_analysis.csv not found.",
        "help": """
### Guided query
Generates SPARQL automatically. **Show generated SPARQL** lets you document or learn the query without having to write it.

### Asserted vs. reasoned
**Asserted** contains the materialised corpus graph. **Reasoned** adds OWL/RDFS consequences; for example, an `Appeal` can be retrieved as a `JurisdictionalAct` because LeCO defines that hierarchy.

### Document filter
On the asserted graph, the document's named graph is used. On the reasoned graph, the document URI prefix is used, because the OWL-RL closure was materialised in a single union graph.

### Search by name
In "Explore entity" you can search by label (name of a person, institution, office, concept...) before you need the exact URI. Picking a result loads its URI below automatically.

### Quality tab
Shows the `sh:Warning` results of the QUALITY profile already documented in `QUALITY.md` §3 — accepted evidential incompleteness, not conversion errors. It is regenerated with `scripts/analyze_shacl_reports.py`.

### Historiographical caveat
An empty cell may be an incompleteness deliberately kept by QUALITY, not necessarily an error.
""",
    },
    "es": {
        "caption": "Consulta histórica guiada y editor SPARQL para el knowledge graph colonial.",
        "missing_artifact": "Falta el artefacto {path}. Construye primero build/corpus/.",
        "sidebar_header": "Fuente semántica",
        "graph": "Grafo",
        "asserted": "Afirmado",
        "reasoned": "Razonado",
        "triples": "Triples",
        "n_documents": "{n} documentos en el dataset.",
        "reload": "Recargar grafos",
        "tabs": ["Consulta guiada", "SPARQL", "Explorar entidad", "Calidad", "Ayuda"],
        "guided_header": "Construir una consulta sin escribir SPARQL",
        "what_query": "¿Qué quieres consultar?",
        "document": "Documento",
        "all_documents": "Todos los documentos",
        "max_results": "Máximo de resultados",
        "act_type": "Tipo de acto",
        "office_type": "Tipo de oficio",
        "only_known": "Mostrar solo casos con la relación identificada",
        "info_participants": "`hasParticipant` puede referirse a personas o instituciones; el rol fino se modela aparte.",
        "info_concepts": "LeCO distingue el concepto histórico del uso concreto del concepto en un texto.",
        "warn_jurisdictions": "Con \"Todos\" los tipos de acto, esta consulta filtra por leco:JurisdictionalAct, que solo se asigna directamente vía razonamiento OWL/RDFS. En el grafo Afirmado no devolverá resultados salvo que elijas un tipo de acto específico o cambies a Razonado.",
        "warn_act_types": "Para jerarquías de actos, el grafo Razonado suele ser más completo.",
        "reasoned_doc_filter": "En el grafo razonado el filtro documental se aplica por prefijo URI, porque el razonamiento no conserva named graphs.",
        "run_query": "Consultar",
        "show_sparql": "Ver SPARQL generado",
        "n_results": "{n} resultado(s).",
        "download_results_csv": "Descargar resultados CSV",
        "sparql_header": "Editor SPARQL",
        "saved_query": "Consulta guardada",
        "new_query": "Nueva",
        "run_sparql": "Ejecutar SPARQL",
        "download_turtle": "Descargar Turtle",
        "n_rows": "{n} fila(s).",
        "download_csv": "Descargar CSV",
        "search_header": "Buscar por nombre",
        "search_label": "Nombre o etiqueta (persona, institución, oficio, concepto...)",
        "search_placeholder": "Juan de Pineda, Cabildo, escribano...",
        "no_matches": "Sin coincidencias.",
        "pick_result": "— elegir de los resultados —",
        "results": "Resultados",
        "explore_header": "Explorar una URI",
        "uri_label": "URI de una persona, institución, acto, oficio, concepto o segmento",
        "uri_no_relations": "La URI no tiene relaciones en el grafo seleccionado.",
        "col_direction": "dirección",
        "col_predicate": "predicado",
        "col_value": "valor",
        "quality_header": "Deuda de completitud QUALITY",
        "quality_caption": (
            "Advertencias sh:Warning del perfil QUALITY sobre build/tei_legal_curated (capa final vigente). "
            "No bloquean CORE: expresan incompletitud evidencial documentada, no errores. Ver QUALITY.md §3."
        ),
        "quality_missing": "No se encontró build/shacl_quality_legal_analysis_summary.csv. Genéralo con:",
        "quality_metric": "Advertencias QUALITY documentadas",
        "all_m": "Todos",
        "all_f": "Todas",
        "property": "Propiedad (result_path)",
        "top_patterns": "Patrones más frecuentes en todo el corpus (sin aplicar los filtros de arriba):",
        "no_result_path": "(sin resultPath)",
        "download_summary_csv": "Descargar resumen CSV",
        "detail_expander": "Ver casos individuales (detalle)",
        "detail_missing": "build/shacl_quality_legal_analysis.csv no encontrado.",
        "help": """
### Consulta guiada
Genera SPARQL automáticamente. **Ver SPARQL generado** permite documentar o aprender la consulta sin obligar a escribirla.

### Afirmado vs. razonado
**Afirmado** contiene el grafo materializado del corpus. **Razonado** añade consecuencias OWL/RDFS; por ejemplo, una `Appeal` puede recuperarse como `JurisdictionalAct` porque LeCO define esa jerarquía.

### Filtro por documento
En el grafo afirmado se usa el named graph del documento. En el razonado se usa el prefijo URI documental porque el cierre OWL-RL se materializó en un grafo unión.

### Buscar por nombre
En "Explorar entidad" puedes buscar por etiqueta (nombre de persona, institución, oficio, concepto...) antes de necesitar la URI exacta. Elegir un resultado carga su URI abajo automáticamente.

### Pestaña Calidad
Muestra las advertencias `sh:Warning` del perfil QUALITY ya documentadas en `QUALITY.md` §3 — incompletitud evidencial aceptada, no errores de conversión. Se regenera con `scripts/analyze_shacl_reports.py`.

### Advertencia historiográfica
Una celda vacía puede ser una incompletitud deliberadamente conservada por QUALITY, no necesariamente un error.
""",
    },
}

LANG = "en"  # set from the sidebar selector before any UI is drawn


def t(key: str, **kwargs):
    value = UI[LANG][key]
    return value.format(**kwargs) if kwargs else value


def label_of(mapping: dict, key):
    """Display label of a language-independent option for the current language."""
    en, es = mapping[key]
    return en if LANG == "en" else es


def lkey(name: str, options: list):
    """Per-language widget key for a selectbox/radio with translated labels.

    Streamlit's browser side identifies the chosen option by its *displayed* label, so a
    widget whose labels change with the language can hand back a stale label (e.g. "New")
    instead of an option value. Each language therefore gets its own widget key; the
    selection made in the other language is copied over so switching keeps it.
    """
    key = f"{name}_{LANG}"
    if key not in st.session_state:
        for other in LANGUAGES:
            prev = st.session_state.get(f"{name}_{other}")
            if other != LANG and prev in options:
                st.session_state[key] = prev
                break
    return key


def local_name(uri: str) -> str:
    if "#" in uri:
        return unquote(uri.rsplit("#", 1)[-1])
    return unquote(uri.rstrip("/").rsplit("/", 1)[-1])


def sig(path: Path):
    stat = path.stat()
    return str(path), stat.st_mtime_ns, stat.st_size


@st.cache_resource(show_spinner=False)
def _load_graph(path_str: str, _mtime: int, _size: int):
    return Graph().parse(path_str, format="turtle")


@st.cache_resource(show_spinner=False)
def _load_dataset(path_str: str, _mtime: int, _size: int):
    return Dataset().parse(path_str, format="trig")


def load_graph(path: Path):
    return _load_graph(*sig(path))


def load_dataset(path: Path):
    return _load_dataset(*sig(path))


@st.cache_data(show_spinner=False)
def _load_csv(path_str: str, _mtime: int, _size: int) -> pd.DataFrame:
    return pd.read_csv(path_str)


def load_csv(path: Path) -> pd.DataFrame:
    return _load_csv(*sig(path))


def result_to_df(result):
    if getattr(result, "type", None) == "ASK":
        return pd.DataFrame([{"ASK": bool(result.askAnswer)}])
    variables = [str(v) for v in result.vars]
    return pd.DataFrame(
        [{var: "" if value is None else str(value) for var, value in zip(variables, row)} for row in result],
        columns=variables,
    )


def abbreviate(value: str):
    repl = {
        LECO: "leco:",
        "https://w3id.org/leco/data/": "data:",
        LECO_GRAPH: "graph:",
        "http://www.w3.org/2004/02/skos/core#": "skos:",
        "http://www.w3.org/ns/prov#": "prov:",
        "http://www.w3.org/2000/01/rdf-schema#": "rdfs:",
        "http://www.w3.org/1999/02/22-rdf-syntax-ns#": "rdf:",
        "https://www.ica.org/standards/RiC/ontology#": "rico:",
        "http://www.cidoc-crm.org/cidoc-crm/": "crm:",
        "http://www.w3.org/2006/time#": "time:",
        "http://xmlns.com/foaf/0.1/": "foaf:",
        "http://www.w3.org/2001/XMLSchema#": "xsd:",
    }
    for prefix, short in repl.items():
        if value.startswith(prefix):
            return short + value[len(prefix):]
    return value


def abbreviate_df(df: pd.DataFrame):
    if df.empty:
        return df.copy()
    return df.map(lambda x: abbreviate(str(x)) if x not in (None, "") else "")


def saved_queries():
    if not QUERY_DIR.exists():
        return {}
    return {p.stem: p.read_text(encoding="utf-8") for p in sorted(QUERY_DIR.glob("*.rq"))}


def dataset_documents(ds: Dataset):
    docs = []
    for ctx in ds.contexts():
        uri = str(ctx.identifier)
        if uri.startswith(LECO_GRAPH):
            docs.append((local_name(uri), uri))
    return sorted(set(docs))


def document_prefixes(ds: Dataset):
    mapping = {}
    legal_doc = URIRef(LECO + "LegalDocument")
    for ctx in ds.contexts():
        graph_uri = str(ctx.identifier)
        if not graph_uri.startswith(LECO_GRAPH):
            continue
        doc_id = local_name(graph_uri)
        for subject in ctx.subjects(RDF.type, legal_doc):
            uri = str(subject)
            if uri.endswith("/record"):
                mapping[doc_id] = uri[:-len("record")]
                break
    return mapping


def doc_filter(var: str, doc_id: str | None, prefixes: dict[str, str]):
    if not doc_id or doc_id not in prefixes:
        return ""
    return f'FILTER(STRSTARTS(STR({var}), "{prefixes[doc_id]}"))'


def wrap_graph(body: str, graph_uri: str | None):
    if graph_uri:
        return f"GRAPH <{graph_uri}> {{\n{body}\n}}"
    return body


def make_guided_query(kind: str, *, limit: int, doc_id: str | None, graph_uri: str | None,
                      prefixes: dict[str, str], use_named_graph: bool,
                      act_type: str | None = None, office_type: str | None = None,
                      require_known: bool = False):
    filt = lambda var: doc_filter(var, doc_id, prefixes)
    graph = graph_uri if use_named_graph else None

    if kind == "documents":
        body = "  ?document a leco:LegalDocument ."
        if doc_id and not use_named_graph:
            body += "\n  " + filt("?document")
        return PREFIXES + f"""\nSELECT DISTINCT ?document\nWHERE {{\n{wrap_graph(body, graph)}\n}}\nORDER BY ?document\nLIMIT {limit}\n"""

    if kind == "participants":
        type_line = f"?act a leco:{act_type} ." if act_type else "?act a ?actType ."
        body = f"""  {type_line}
  {{ ?act leco:hasParticipant ?actor . }}
  UNION
  {{
    ?participation a leco:Participation ;
                   leco:participationActor ?actor ;
                   leco:participationInAct ?act .
    OPTIONAL {{ ?participation leco:participationRole ?role . }}
  }}
  OPTIONAL {{ ?actor rdfs:label ?actorLabel . }}
  OPTIONAL {{ ?actor skos:prefLabel ?actorSkosLabel . }}"""
        if doc_id and not use_named_graph:
            body += "\n  " + filt("?act")
        return PREFIXES + f"""\nSELECT DISTINCT ?actor ?actorLabel ?actorSkosLabel ?act ?role\nWHERE {{\n{wrap_graph(body, graph)}\n}}\nORDER BY ?actor ?act\nLIMIT {limit}\n"""

    if kind == "appeals":
        body = """  ?appeal a leco:Appeal .
  OPTIONAL { ?appeal leco:appealsAgainst ?appealedDecision . }
  OPTIONAL { ?appeal leco:beforeAuthority ?authority . }"""
        if require_known:
            body += "\n  FILTER(BOUND(?appealedDecision) || BOUND(?authority))"
        if doc_id and not use_named_graph:
            body += "\n  " + filt("?appeal")
        return PREFIXES + f"""\nSELECT DISTINCT ?appeal ?appealedDecision ?authority\nWHERE {{\n{wrap_graph(body, graph)}\n}}\nORDER BY ?appeal\nLIMIT {limit}\n"""

    if kind == "decisions":
        body = """  ?decision a leco:LegalDecision .
  OPTIONAL { ?decision leco:decidedBy ?authority . }"""
        if require_known:
            body += "\n  FILTER(BOUND(?authority))"
        if doc_id and not use_named_graph:
            body += "\n  " + filt("?decision")
        return PREFIXES + f"""\nSELECT DISTINCT ?decision ?authority\nWHERE {{\n{wrap_graph(body, graph)}\n}}\nORDER BY ?decision\nLIMIT {limit}\n"""

    if kind == "sanctions":
        body = """  ?sanction a leco:Sanction .
  OPTIONAL { ?sanction leco:sanctions ?sanctioned . }
  OPTIONAL { ?sanctioned rdfs:label ?sanctionedLabel . }"""
        if require_known:
            body += "\n  FILTER(BOUND(?sanctioned))"
        if doc_id and not use_named_graph:
            body += "\n  " + filt("?sanction")
        return PREFIXES + f"""\nSELECT DISTINCT ?sanction ?sanctioned ?sanctionedLabel\nWHERE {{\n{wrap_graph(body, graph)}\n}}\nORDER BY ?sanction\nLIMIT {limit}\n"""

    if kind == "representation":
        body = """  ?grant a leco:GrantOfPower .
  OPTIONAL {
    ?grant leco:createsRepresentation ?relation .
    OPTIONAL { ?relation leco:principal ?principal . }
    OPTIONAL { ?relation leco:representative ?representative . }
  }"""
        if require_known:
            body += "\n  FILTER(BOUND(?relation))"
        if doc_id and not use_named_graph:
            body += "\n  " + filt("?grant")
        return PREFIXES + f"""\nSELECT DISTINCT ?grant ?relation ?principal ?representative\nWHERE {{\n{wrap_graph(body, graph)}\n}}\nORDER BY ?grant\nLIMIT {limit}\n"""

    if kind == "legal_arrangements":
        body = """  { ?act a leco:RepartimientoAct . }
  UNION
  { ?act a leco:EncomiendaGrant . }
  OPTIONAL { ?act leco:resultsInLegalArrangement ?arrangement . }"""
        if require_known:
            body += "\n  FILTER(BOUND(?arrangement))"
        if doc_id and not use_named_graph:
            body += "\n  " + filt("?act")
        return PREFIXES + f"""\nSELECT DISTINCT ?act ?arrangement\nWHERE {{\n{wrap_graph(body, graph)}\n}}\nORDER BY ?act\nLIMIT {limit}\n"""

    if kind == "legal_arguments":
        body = """  {
    ?act leco:hasLegalArgument ?argument .
    OPTIONAL { ?argument leco:argumentInvokesRule ?rule . }
  }
  UNION { ?act leco:citesRule ?rule . }
  UNION { ?act leco:appliesRule ?rule . }
  UNION { ?act leco:interpretsRule ?rule . }
  OPTIONAL { ?rule rdfs:label ?ruleLabel . }"""
        if require_known:
            body += "\n  FILTER(BOUND(?rule))"
        if doc_id and not use_named_graph:
            body += "\n  " + filt("?act")
        return PREFIXES + f"""\nSELECT DISTINCT ?act ?argument ?rule ?ruleLabel\nWHERE {{\n{wrap_graph(body, graph)}\n}}\nORDER BY ?act\nLIMIT {limit}\n"""

    if kind == "offices":
        if office_type:
            office_line = f"?office leco:hasOfficeType leco:{office_type} .\n  BIND(leco:{office_type} AS ?officeType)"
        else:
            office_line = "?office leco:hasOfficeType ?officeType ."
        body = f"""  ?office a leco:Office .
  {office_line}
  OPTIONAL {{
    ?holding a rico:PositionHoldingRelation ;
             rico:relationHasTarget ?office ;
             rico:relationHasSource ?person .
  }}"""
        if doc_id and not use_named_graph:
            body += "\n  " + filt("?office")
        return PREFIXES + f"""\nSELECT DISTINCT ?office ?officeType ?person\nWHERE {{\n{wrap_graph(body, graph)}\n}}\nORDER BY ?officeType ?office\nLIMIT {limit}\n"""

    if kind == "jurisdictions":
        type_line = f"?act a leco:{act_type} ." if act_type else "?act a leco:JurisdictionalAct ."
        body = f"""  {type_line}
  OPTIONAL {{ ?act leco:withinJurisdiction ?jurisdiction . }}"""
        if require_known:
            body += "\n  FILTER(BOUND(?jurisdiction))"
        if doc_id and not use_named_graph:
            body += "\n  " + filt("?act")
        return PREFIXES + f"""\nSELECT DISTINCT ?act ?jurisdiction\nWHERE {{\n{wrap_graph(body, graph)}\n}}\nORDER BY ?act\nLIMIT {limit}\n"""

    if kind == "concepts":
        body = """  ?use a leco:HistoricalConceptUse ;
       leco:conceptUsed ?concept .
  OPTIONAL { ?use leco:lexicalForm ?lexicalForm . }
  OPTIONAL { ?use leco:attestedIn ?evidence . }
  OPTIONAL { ?use leco:conceptUseJurisdiction ?jurisdiction . }
  OPTIONAL { ?use leco:conceptUseTime ?time . }"""
        if doc_id and not use_named_graph:
            body += "\n  " + filt("?use")
        return PREFIXES + f"""\nSELECT DISTINCT ?use ?concept ?lexicalForm ?evidence ?jurisdiction ?time\nWHERE {{\n{wrap_graph(body, graph)}\n}}\nORDER BY ?concept ?use\nLIMIT {limit}\n"""

    if kind == "act_types":
        body = """  ?act a ?actType .
  FILTER(STRSTARTS(STR(?actType), STR(leco:)))
  FILTER(?actType != leco:JurisdictionalAct)"""
        if doc_id and not use_named_graph:
            body += "\n  " + filt("?act")
        return PREFIXES + f"""\nSELECT ?actType (COUNT(DISTINCT ?act) AS ?count)\nWHERE {{\n{wrap_graph(body, graph)}\n}}\nGROUP BY ?actType\nORDER BY DESC(?count)\nLIMIT {limit}\n"""

    raise ValueError(kind)



def entity_relations(graph: Graph, uri: str):
    """Outgoing (→) and incoming (←) relations of a node; columns: direction, predicate, value."""
    node = URIRef(uri)
    rows = []
    for p, o in graph.predicate_objects(node):
        rows.append({"direction": "→", "predicate": str(p), "value": str(o)})
    for s, p in graph.subject_predicates(node):
        rows.append({"direction": "←", "predicate": str(p), "value": str(s)})
    return pd.DataFrame(rows, columns=["direction", "predicate", "value"])


def sparql_escape(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"')


def search_entities(graph: Graph, term: str, limit: int) -> pd.DataFrame:
    escaped = sparql_escape(term.strip())
    if not escaped:
        return pd.DataFrame(columns=["entity", "label", "type"])
    query = PREFIXES + f"""
SELECT DISTINCT ?entity ?label ?type WHERE {{
  {{ ?entity rdfs:label ?label . }}
  UNION
  {{ ?entity skos:prefLabel ?label . }}
  UNION
  {{ ?entity foaf:name ?label . }}
  FILTER(CONTAINS(LCASE(STR(?label)), LCASE("{escaped}")))
  OPTIONAL {{ ?entity a ?type . }}
}}
ORDER BY ?label
LIMIT {limit}
"""
    rows = [
        {"entity": str(entity), "label": str(label), "type": str(etype) if etype else ""}
        for entity, label, etype in graph.query(query)
    ]
    return pd.DataFrame(rows, columns=["entity", "label", "type"])


st.set_page_config(page_title="LeCO Explorer", page_icon="⚖️", layout="wide")

with st.sidebar:
    LANG = st.radio(
        "Language / Idioma",
        list(LANGUAGES),
        format_func=LANGUAGES.get,
        horizontal=True,
        key="lang",
    )

st.title("LeCO Explorer")
st.caption(t("caption"))

for path in (ASSERTED, REASONED, DATASET):
    if not path.exists():
        st.error(t("missing_artifact", path=path))
        st.stop()

asserted = load_graph(ASSERTED)
reasoned = load_graph(REASONED)
dataset = load_dataset(DATASET)
documents = dataset_documents(dataset)
doc_graphs = dict(documents)
prefixes = document_prefixes(dataset)

with st.sidebar:
    st.header(t("sidebar_header"))
    source = st.radio(t("graph"), ["asserted", "reasoned"], format_func=t,
                      key=lkey("source", ["asserted", "reasoned"]))
    if source not in ("asserted", "reasoned"):
        source = "asserted"
    active = asserted if source == "asserted" else reasoned
    st.metric(t("triples"), f"{len(active):,}")
    st.caption(t("n_documents", n=len(documents)))
    if st.button(t("reload")):
        st.cache_resource.clear()
        st.rerun()

tab_guided, tab_sparql, tab_entity, tab_quality, tab_help = st.tabs(t("tabs"))

with tab_guided:
    st.subheader(t("guided_header"))
    c1, c2 = st.columns(2)
    with c1:
        kind = st.selectbox(t("what_query"), list(QUERY_TYPES),
                            format_func=lambda k: label_of(QUERY_TYPES, k), key=lkey("guided_kind", list(QUERY_TYPES)))
        if kind not in QUERY_TYPES:
            kind = next(iter(QUERY_TYPES))
        doc_options = [None] + [d for d, _ in documents]
        doc_id = st.selectbox(t("document"), doc_options,
                              format_func=lambda d: t("all_documents") if d is None else d,
                              key=lkey("guided_doc", doc_options))
        if doc_id not in doc_options:
            doc_id = None
        limit = st.number_input(t("max_results"), min_value=10, max_value=5000, value=250, step=10)
    act_type = office_type = None
    require_known = False
    with c2:
        if kind in {"participants", "jurisdictions"}:
            act_type = st.selectbox(t("act_type"), list(ACT_TYPES),
                                    format_func=lambda k: label_of(ACT_TYPES, k), key=lkey("guided_act_type", list(ACT_TYPES)))
            if act_type not in ACT_TYPES:
                act_type = None
        if kind == "offices":
            office_type = st.selectbox(t("office_type"), list(OFFICE_TYPES),
                                       format_func=lambda k: label_of(OFFICE_TYPES, k), key=lkey("guided_office_type", list(OFFICE_TYPES)))
            if office_type not in OFFICE_TYPES:
                office_type = None
        if kind in {"appeals", "decisions", "jurisdictions", "sanctions", "representation",
                    "legal_arrangements", "legal_arguments"}:
            require_known = st.checkbox(t("only_known"))
        if kind == "participants":
            st.info(t("info_participants"))
        if kind == "concepts":
            st.info(t("info_concepts"))
        if kind == "jurisdictions" and not act_type and source == "asserted":
            st.warning(t("warn_jurisdictions"))
        if kind == "act_types" and source == "asserted":
            st.warning(t("warn_act_types"))

    use_named_graph = bool(doc_id and source == "asserted")
    graph_uri = doc_graphs.get(doc_id) if use_named_graph else None
    query = make_guided_query(
        kind,
        limit=int(limit),
        doc_id=doc_id,
        graph_uri=graph_uri,
        prefixes=prefixes,
        use_named_graph=use_named_graph,
        act_type=act_type,
        office_type=office_type,
        require_known=require_known,
    )

    if source == "reasoned" and doc_id:
        st.caption(t("reasoned_doc_filter"))

    b1, b2 = st.columns([1, 4])
    with b1:
        execute = st.button(t("run_query"), type="primary")
    with b2:
        show_query = st.checkbox(t("show_sparql"))
    if show_query:
        st.code(query, language="sparql")

    if execute:
        try:
            target = dataset if use_named_graph else active
            df = result_to_df(target.query(query))
            st.success(t("n_results", n=f"{len(df):,}"))
            if not df.empty:
                st.dataframe(abbreviate_df(df), width="stretch", hide_index=True)
                st.download_button(
                    t("download_results_csv"),
                    df.to_csv(index=False).encode("utf-8-sig"),
                    f"leco_{kind}.csv",
                    "text/csv",
                )
        except Exception as exc:
            st.exception(exc)

with tab_sparql:
    st.subheader(t("sparql_header"))
    queries = saved_queries()
    saved_options = [None] + list(queries)
    selected = st.selectbox(t("saved_query"), saved_options,
                            format_func=lambda q: t("new_query") if q is None else q,
                            key=lkey("sparql_saved", saved_options))
    if selected not in queries:  # None, or a stale label handed back by the browser
        selected = None
    default = PREFIXES + "\nSELECT * WHERE { ?s ?p ?o . } LIMIT 100"
    if "sparql_selected" not in st.session_state:
        st.session_state.sparql_selected = None
    if "sparql_editor" not in st.session_state:
        st.session_state.sparql_editor = default
    if selected != st.session_state.sparql_selected:
        st.session_state.sparql_editor = default if selected is None else queries[selected]
        st.session_state.sparql_selected = selected
    text = st.text_area("SPARQL", key="sparql_editor", height=340)
    if st.button(t("run_sparql")):
        try:
            result = active.query(text)
            if getattr(result, "type", None) in {"CONSTRUCT", "DESCRIBE"}:
                ttl = result.graph.serialize(format="turtle")
                st.code(ttl[:20000], language="turtle")
                st.download_button(t("download_turtle"), ttl, "leco_result.ttl", "text/turtle")
            else:
                df = result_to_df(result)
                st.success(t("n_rows", n=f"{len(df):,}"))
                st.dataframe(abbreviate_df(df), width="stretch", hide_index=True)
                st.download_button(t("download_csv"), df.to_csv(index=False).encode("utf-8-sig"), "leco_result.csv", "text/csv")
        except Exception as exc:
            st.exception(exc)

with tab_entity:
    st.subheader(t("search_header"))
    term = st.text_input(
        t("search_label"),
        key="entity_search_term",
        placeholder=t("search_placeholder"),
    )
    if "entity_search_selected" not in st.session_state:
        st.session_state.entity_search_selected = None
    if term:
        matches = search_entities(active, term, 100)
        if matches.empty:
            st.info(t("no_matches"))
        else:
            labels = {None: None}
            for row in matches.itertuples(index=False):
                type_short = abbreviate(row.type) if row.type else "?"
                labels.setdefault(row.entity, f"{row.label} ({type_short}) — {local_name(row.entity)}")
            picked = st.selectbox(
                t("results"), list(labels),
                format_func=lambda uri: t("pick_result") if uri is None else labels[uri],
                key=lkey("entity_search_picked", list(labels)),
            )
            if picked not in labels:
                picked = None
            if picked != st.session_state.entity_search_selected and picked:
                st.session_state["entity_uri_input"] = picked
            st.session_state.entity_search_selected = picked
            st.dataframe(
                abbreviate_df(matches.rename(columns={"entity": "uri"})),
                width="stretch", hide_index=True,
            )

    st.subheader(t("explore_header"))
    uri = st.text_input(
        t("uri_label"),
        key="entity_uri_input",
        placeholder="https://w3id.org/leco/data/...",
    )
    if uri:
        df = entity_relations(active, uri.strip())
        if df.empty:
            st.warning(t("uri_no_relations"))
        else:
            df["predicate"] = df["predicate"].map(abbreviate)
            df["value"] = df["value"].map(abbreviate)
            df = df.rename(columns={
                "direction": t("col_direction"),
                "predicate": t("col_predicate"),
                "value": t("col_value"),
            })
            st.dataframe(df, width="stretch", hide_index=True)

with tab_quality:
    st.subheader(t("quality_header"))
    st.caption(t("quality_caption"))
    if not QUALITY_SUMMARY.exists():
        st.info(
            t("quality_missing") + "\n\n"
            "```\npython scripts/tei_to_rdf.py build/tei_legal_curated --all "
            "--output-dir build/rdf_legal_curated --validate --shacl-profile quality "
            "--report-dir build/shacl_reports_quality_legal\n"
            "python scripts/analyze_shacl_reports.py --report-dir build/shacl_reports_quality_legal "
            "--output build/shacl_quality_legal_analysis.csv "
            "--summary-output build/shacl_quality_legal_analysis_summary.csv "
            "--json-output build/shacl_quality_legal_analysis.json\n```"
        )
    else:
        summary = load_csv(QUALITY_SUMMARY)
        st.metric(t("quality_metric"), int(summary["count"].sum()))

        quality_docs = [None] + sorted(summary["document"].unique())
        quality_paths = [None] + sorted(summary["result_path"].dropna().unique())
        qc1, qc2 = st.columns(2)
        with qc1:
            doc_choice = st.selectbox(
                t("document"), quality_docs,
                format_func=lambda d: t("all_m") if d is None else d,
                key=lkey("quality_doc_filter", quality_docs),
            )
            if doc_choice not in quality_docs:
                doc_choice = None
        with qc2:
            path_choice = st.selectbox(
                t("property"), quality_paths,
                format_func=lambda p: t("all_f") if p is None else p,
                key=lkey("quality_path_filter", quality_paths),
            )
            if path_choice not in quality_paths:
                path_choice = None

        view = summary
        if doc_choice is not None:
            view = view[view["document"] == doc_choice]
        if path_choice is not None:
            view = view[view["result_path"] == path_choice]

        st.dataframe(
            view.sort_values("count", ascending=False), width="stretch", hide_index=True
        )

        st.caption(t("top_patterns"))
        by_path = summary.groupby("result_path", dropna=False)["count"].sum().sort_values(ascending=False)
        by_path.index = [str(i) if pd.notna(i) else t("no_result_path") for i in by_path.index]
        st.bar_chart(by_path)

        st.download_button(
            t("download_summary_csv"),
            summary.to_csv(index=False).encode("utf-8-sig"),
            "leco_quality_debt_summary.csv",
            "text/csv",
        )

        with st.expander(t("detail_expander")):
            if QUALITY_DETAIL.exists():
                detail = load_csv(QUALITY_DETAIL)
                if doc_choice is not None:
                    detail = detail[detail["document"] == doc_choice]
                if path_choice is not None:
                    detail = detail[detail["result_path"] == path_choice]
                st.dataframe(
                    detail[["document", "focus_node", "result_path", "message"]],
                    width="stretch", hide_index=True,
                )
            else:
                st.caption(t("detail_missing"))

with tab_help:
    st.markdown(t("help"))
