import json
import os
import sqlite3
import uuid
from pathlib import Path
from datetime import datetime, timezone
from io import BytesIO
from fastapi import FastAPI, HTTPException, Body
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict
from engine import run, transition

ROOT = Path(__file__).resolve().parent
CONFIG = json.loads((ROOT / "demo.json").read_text())
app = FastAPI(title=CONFIG["title"], description="Synthetic-data workflow demonstration. No external actions.")
app.mount("/assets", StaticFiles(directory=ROOT / "static"), name="assets")

def connect():
    conn = sqlite3.connect(os.environ.get("DEMO_DB", str(ROOT / "demo.sqlite3")), timeout=8)
    conn.execute("CREATE TABLE IF NOT EXISTS runs (id TEXT PRIMARY KEY, created TEXT NOT NULL, result TEXT NOT NULL)")
    return conn

def unpack(row):
    return dict(json.loads(row[2]), id=row[0], created=row[1])

@app.get("/", include_in_schema=False)
def home():
    return FileResponse(ROOT / "static" / "index.html")

@app.get("/api/config")
def config():
    return CONFIG

@app.get("/health")
def health():
    return {"status":"ok","mode":"simulation"}

@app.get("/api/runs")
def history():
    with connect() as conn:
        rows = conn.execute("SELECT id,created,result FROM runs ORDER BY rowid DESC LIMIT 20").fetchall()
    return [unpack(row) for row in rows]

@app.post("/api/runs", status_code=201)
def create_run(data: dict = Body(...)):
    try:
        r = run(data)
    except (ValueError, TypeError) as exc:
        raise HTTPException(422, str(exc)) from exc
    ident = uuid.uuid4().hex[:12]
    created = datetime.now(timezone.utc).isoformat()
    with connect() as conn:
        conn.execute("INSERT INTO runs VALUES (?,?,?)", (ident, created, json.dumps(r)))
    return dict(r,id=ident,created=created)

class Action(BaseModel):
    model_config = ConfigDict(extra="forbid")
    action: str

@app.post("/api/runs/{ident}/action")
def act(ident: str, body: Action):
    with connect() as conn:
        conn.execute("BEGIN IMMEDIATE")
        row = conn.execute("SELECT id,created,result FROM runs WHERE id=?", (ident,)).fetchone()
        if not row:
            raise HTTPException(404, "Run not found")
        r = json.loads(row[2])
        if body.action not in r["actions"]:
            raise HTTPException(409, "Action is no longer available")
        r = transition(r, body.action)
        r["metrics"] = [[label, r["status"] if label == "Status" else value] for label,value in r["metrics"]]
        conn.execute("UPDATE runs SET result=? WHERE id=?", (json.dumps(r), ident))
    return dict(r,id=ident,created=row[1])

@app.get("/api/runs/{ident}/download")
def download(ident: str):
    with connect() as conn:
        row = conn.execute("SELECT id,created,result FROM runs WHERE id=?", (ident,)).fetchone()
    if not row:
        raise HTTPException(404, "Run not found")
    r = unpack(row)
    if CONFIG.get("pdf"):
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
        from xml.sax.saxutils import escape
        buf = BytesIO()
        styles = getSampleStyleSheet()
        story = [Paragraph("Service estimate • DEMO", styles["Title"]), Paragraph(escape("Reference: "+ident+" • "+r["status"]), styles["Normal"]), Spacer(1,20)]
        for label,value in r["rows"]:
            story.extend([Paragraph(escape(str(label)),styles["Heading3"]),Paragraph(escape(str(value)),styles["Normal"])])
        story += [Spacer(1,20),Paragraph("Synthetic pricing. Excludes tax. Not a binding offer.",styles["Normal"])]
        SimpleDocTemplate(buf).build(story)
        return Response(buf.getvalue(), media_type="application/pdf", headers={"Content-Disposition":f'attachment; filename="estimate-{ident}.pdf"'})
    return Response(json.dumps(r, indent=2), media_type="application/json", headers={"Content-Disposition":f'attachment; filename="run-{ident}.json"'})
