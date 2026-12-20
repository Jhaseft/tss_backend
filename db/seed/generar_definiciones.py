"""
Genera los JSON de definición de cada encuesta (payload de POST /api/surveys/from-definition)
a partir del seed `tss_seed.sql`. Produce un archivo por encuesta en `definitions/`.

Reproducible: si el seed cambia, volver a correr:  python generar_definiciones.py
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SEED = os.path.join(HERE, "tss_seed.sql")
OUT = os.path.join(HERE, "definitions")


def copy_block(text, table):
    """Devuelve (headers, filas) del bloque COPY de una tabla."""
    m = re.search(r"COPY public\.%s \(([^)]*)\) FROM stdin;\n(.*?)\n\\\.\n"
                  % re.escape(table), text, re.S)
    if not m:
        return [], []
    headers = [h.strip().strip('"') for h in m.group(1).split(",")]
    rows = []
    for line in m.group(2).split("\n"):
        if line == "":
            continue
        rows.append(line.split("\t"))
    return headers, rows


def unesc(v):
    """Des-escapa un campo de COPY y convierte \\N en None."""
    if v == r"\N":
        return None
    return (v.replace(r"\r", "\r").replace(r"\n", "\n")
             .replace(r"\t", "\t").replace(r"\\", "\\"))


def rows_as_dicts(headers, rows):
    return [{h: unesc(v) for h, v in zip(headers, r)} for r in rows]


def main():
    text = open(SEED, encoding="utf-8", errors="replace").read()

    surveys = rows_as_dicts(*copy_block(text, "surveys"))
    questions = rows_as_dicts(*copy_block(text, "questions"))
    options = rows_as_dicts(*copy_block(text, "question_options"))
    scales = rows_as_dicts(*copy_block(text, "likert_scales"))

    scale_name = {s["id"]: s["name"] for s in scales}
    opts_by_q = {}
    for o in options:
        opts_by_q.setdefault(o["question_id"], []).append(o)

    def opt_list(qid):
        out = []
        for o in sorted(opts_by_q.get(qid, []), key=lambda x: int(x["position"])):
            out.append({
                "displayText": o["display_text"],
                "numericValue": float(o["numeric_value"]) if o["numeric_value"] else None,
                "position": int(o["position"]),
            })
        return out

    os.makedirs(OUT, exist_ok=True)
    for s in surveys:
        sid = s["id"]
        qs = sorted([q for q in questions if q["survey_id"] == sid],
                    key=lambda q: int(q["position"]))

        # Escalas Likert usadas por esta encuesta (opciones tomadas de la 1ª pregunta que la usa).
        used_scales = {}
        for q in qs:
            lid = q.get("likert_scale_id")
            if lid and lid not in used_scales:
                used_scales[lid] = opt_list(q["id"])

        definition = {
            "name": s["name"],
            "origin": s["origin"],
            "likertScales": [
                {"name": scale_name[lid], "options": opts}
                for lid, opts in used_scales.items()
            ],
            "questions": [
                {
                    "position": int(q["position"]),
                    "columnName": q["column_name"],
                    "text": q["text"],
                    "type": q["type"],
                    "section": q["section"],
                    "matrixGroup": q["matrix_group"],
                    "likertScaleName": scale_name.get(q["likert_scale_id"]) if q.get("likert_scale_id") else None,
                    "personalData": q["is_personal_data"] in ("t", "true", "1"),
                    "options": opt_list(q["id"]),
                }
                for q in qs
            ],
        }

        fname = os.path.join(OUT, f"survey_{sid}_definition.json")
        with open(fname, "w", encoding="utf-8") as f:
            json.dump(definition, f, ensure_ascii=False, indent=2)
        print(f"{fname}: {len(definition['questions'])} preguntas, "
              f"{len(definition['likertScales'])} escalas Likert")


if __name__ == "__main__":
    main()
