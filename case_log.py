"""Registro local de casos. Las revisiones solo se admiten por terminal."""
import json
import sqlite3
from contextlib import closing, contextmanager

ESTADOS = ("pendiente", "acierto", "falso_positivo", "inconcluso")


@contextmanager
def abrir(estado):
    carpeta = estado / "hemanlab-mcp"
    carpeta.mkdir(mode=0o700, parents=True, exist_ok=True)
    with closing(sqlite3.connect(carpeta / "registro.sqlite", timeout=5)) as db, db:
        db.row_factory = sqlite3.Row
        db.execute("""CREATE TABLE IF NOT EXISTS casos(
            id INTEGER PRIMARY KEY, dia TEXT, clase TEXT, primero INTEGER, ultimo INTEGER,
            evidencia TEXT, estado TEXT DEFAULT 'pendiente', revisado INTEGER,
            conocido_desde INTEGER, UNIQUE(dia,clase))""")
        db.execute("""CREATE TABLE IF NOT EXISTS rondas(
            ts INTEGER PRIMARY KEY, resultado TEXT NOT NULL)""")
        yield db


def guardar(estado, ts, casos, resumen):
    with abrir(estado) as db:
        db.execute("INSERT OR REPLACE INTO rondas VALUES (?,?)", (ts, json.dumps(resumen, allow_nan=False)))
        db.execute("DELETE FROM rondas WHERE ts<?", (ts-380*86400,))
        for dia, clase, evidencia in casos:
            db.execute("""INSERT INTO casos(dia,clase,primero,ultimo,evidencia) VALUES (?,?,?,?,?)
                ON CONFLICT(dia,clase) DO UPDATE SET ultimo=max(ultimo,excluded.ultimo)""",
                       (dia, clase, ts, ts, json.dumps(evidencia, allow_nan=False)))


def revisar(estado, caso, veredicto, conocido, ts):
    if veredicto not in ESTADOS or (conocido is not None and conocido > ts):
        raise ValueError("Revisión inválida")
    with abrir(estado) as db:
        if not db.execute("UPDATE casos SET estado=?, revisado=?, conocido_desde=? WHERE id=?",
                          (veredicto, ts, conocido, caso)).rowcount:
            raise ValueError("Caso inexistente")


def informe(estado):
    with abrir(estado) as db:
        totales = dict.fromkeys(ESTADOS, 0)
        totales.update(dict(db.execute("SELECT estado,count(*) FROM casos GROUP BY estado")))
        antes, evaluables = db.execute("""SELECT count(*) FILTER(WHERE primero<conocido_desde),count(*)
            FROM casos WHERE estado='acierto' AND conocido_desde IS NOT NULL""").fetchone()
        casos = [dict(r) for r in db.execute("SELECT * FROM casos ORDER BY primero DESC,id DESC LIMIT 20")]
        for caso in casos:
            caso["evidencia"] = json.loads(caso["evidencia"])
        ronda = db.execute("SELECT ts,resultado FROM rondas ORDER BY ts DESC LIMIT 1").fetchone()
        return dict(totales=totales, antes_que_usuario=antes, con_fecha_de_conocimiento=evaluables,
                    ultimos=casos, ultima_ronda=dict(ts=ronda[0], **json.loads(ronda[1])) if ronda else None)
