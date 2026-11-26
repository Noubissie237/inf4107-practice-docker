import os
from contextlib import asynccontextmanager

import psycopg2
from fastapi import FastAPI


def get_connection():
    url = os.environ.get("DATABASE_URL")
    if not url:
        raise RuntimeError("La variable d'environnement DATABASE_URL est absente.")
    return psycopg2.connect(url)


def query(sql, fetch=False):
    conn = get_connection()
    try:
        with conn, conn.cursor() as cur:
            cur.execute(sql)
            return cur.fetchone()[0] if fetch else None
    finally:
        conn.close()


@asynccontextmanager
async def lifespan(app):
    query(
        "CREATE TABLE IF NOT EXISTS visits ("
        "id SERIAL PRIMARY KEY, at TIMESTAMP DEFAULT now())"
    )
    yield


app = FastAPI(title="TP Docker", lifespan=lifespan)


@app.get("/")
def home():
    query("INSERT INTO visits DEFAULT VALUES")
    total = query("SELECT count(*) FROM visits", fetch=True)
    return {"message": "Bonjour depuis un conteneur", "visites": total}
