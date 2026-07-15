"""
Dashboard de Correção de Redações — ENEM
------------------------------------------
Recebe os resultados de correção (via webhook do n8n) e exibe tudo em
tempo real no navegador usando Server-Sent Events (SSE).

Fluxo esperado:
  n8n (AI Agent + Guardrails) -> POST /api/webhook -> SQLite -> SSE -> navegador
"""

import json
import queue
import random
import sqlite3
import threading
from datetime import datetime
from pathlib import Path

from flask import Flask, Response, jsonify, render_template, request

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "redacoes.db"

# Nome oficial (INEP) e rótulo curto (para eixos de gráfico) de cada competência
COMPETENCIAS = [
    {"id": 1, "nome": "Domínio da Norma Culta", "curto": "Norma Culta"},
    {"id": 2, "nome": "Compreensão do Tema", "curto": "Tema"},
    {"id": 3, "nome": "Argumentação", "curto": "Argumentação"},
    {"id": 4, "nome": "Coesão Textual", "curto": "Coesão"},
    {"id": 5, "nome": "Proposta de Intervenção", "curto": "Intervenção"},
]

# --- SSE: um "canal" (Queue) por cliente conectado no navegador ---
_clientes = []
_clientes_lock = threading.Lock()


def _broadcast(evento: dict) -> None:
    with _clientes_lock:
        for fila in _clientes:
            fila.put(evento)


# --- Helpers de normalização de dados vindos do n8n ---
def _texto_seguro(valor) -> str:
    """Garante que o valor vire texto, não importa o formato que o n8n mande.

    - string -> retorna como está
    - número/bool -> converte para string
    - dict -> tenta extrair um campo de texto comum (ex: 'analise'); senão serializa em JSON
    - list -> junta strings com '; '; senão serializa em JSON
    """
    if valor is None:
        return ""
    if isinstance(valor, str):
        return valor
    if isinstance(valor, (int, float, bool)):
        return str(valor)
    if isinstance(valor, dict):
        for chave in ("analise", "comentario", "texto", "feedback", "descricao", "value"):
            if chave in valor and isinstance(valor[chave], str):
                return valor[chave]
        return json.dumps(valor, ensure_ascii=False)
    if isinstance(valor, list):
        if all(isinstance(v, str) for v in valor):
            return "; ".join(valor)
        return json.dumps(valor, ensure_ascii=False)
    return str(valor)


def _numero_seguro(valor) -> int:
    """Garante que o valor vire número inteiro, extraindo de dict se necessário
    (ex: {"nota": 160, "analise": "..."} -> 160)."""
    if isinstance(valor, dict):
        valor = valor.get("nota", 0)
    try:
        return int(float(valor))
    except (TypeError, ValueError):
        return 0


# --- Banco de dados ---
def get_db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_db()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS redacoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            nome_aluno TEXT,
            titulo TEXT,
            competencia_1 INTEGER NOT NULL,
            competencia_2 INTEGER NOT NULL,
            competencia_3 INTEGER NOT NULL,
            competencia_4 INTEGER NOT NULL,
            competencia_5 INTEGER NOT NULL,
            nota_geral INTEGER NOT NULL,
            feedback_c1 TEXT,
            feedback_c2 TEXT,
            feedback_c3 TEXT,
            feedback_c4 TEXT,
            feedback_c5 TEXT,
            melhorias TEXT
        )
        """
    )
    conn.commit()
    conn.close()


def _linha_para_dict(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "timestamp": row["timestamp"],
        "nome_aluno": row["nome_aluno"] or "Anônimo",
        "titulo": row["titulo"] or "Sem título",
        "competencias": [
            row["competencia_1"],
            row["competencia_2"],
            row["competencia_3"],
            row["competencia_4"],
            row["competencia_5"],
        ],
        "nota_geral": row["nota_geral"],
        "feedbacks": [
            row["feedback_c1"],
            row["feedback_c2"],
            row["feedback_c3"],
            row["feedback_c4"],
            row["feedback_c5"],
        ],
        "melhorias": row["melhorias"] or "",
    }


def _salvar_e_notificar(dados: dict) -> dict:
    """Valida, grava no SQLite e avisa todos os clientes conectados via SSE."""
    competencias = []
    for i in range(1, 6):
        valor = _numero_seguro(dados.get(f"competencia_{i}", 0))
        competencias.append(max(0, min(200, valor)))  # cada competência: 0-200

    nota_geral = sum(competencias)  # total: 0-1000
    timestamp = datetime.now().isoformat(timespec="seconds")

    conn = get_db()
    cursor = conn.execute(
        """
        INSERT INTO redacoes (
            timestamp, nome_aluno, titulo,
            competencia_1, competencia_2, competencia_3, competencia_4, competencia_5,
            nota_geral,
            feedback_c1, feedback_c2, feedback_c3, feedback_c4, feedback_c5,
            melhorias
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            timestamp,
            _texto_seguro(dados.get("nome_aluno")) or "Anônimo",
            _texto_seguro(dados.get("titulo")) or "Sem título",
            *competencias,
            nota_geral,
            _texto_seguro(dados.get("feedback_c1")),
            _texto_seguro(dados.get("feedback_c2")),
            _texto_seguro(dados.get("feedback_c3")),
            _texto_seguro(dados.get("feedback_c4")),
            _texto_seguro(dados.get("feedback_c5")),
            _texto_seguro(dados.get("melhorias")),
        ),
    )
    conn.commit()
    novo_id = cursor.lastrowid
    row = conn.execute("SELECT * FROM redacoes WHERE id = ?", (novo_id,)).fetchone()
    conn.close()

    resultado = _linha_para_dict(row)
    _broadcast(resultado)
    return resultado


# --- Rotas ---
@app.route("/")
def index():
    return render_template("index.html", competencias=COMPETENCIAS)


@app.route("/api/webhook", methods=["POST"])
def webhook():
    """Chamado pelo node HTTP Request do n8n ao final da correção."""
    dados = request.get_json(force=True, silent=True) or {}
    resultado = _salvar_e_notificar(dados)
    return jsonify({"status": "ok", "id": resultado["id"]}), 201


@app.route("/api/demo", methods=["POST"])
def demo():
    """Gera uma correção fictícia para testar o painel sem depender do n8n."""

    def nota():
        return random.choice([80, 120, 160, 200, 160, 120, 200])

    nomes = ["Ana Souza", "Carlos Lima", "Beatriz Alves", "João Pereira", "Marcos Dias"]
    titulos = [
        "Os desafios da educação digital no Brasil",
        "Caminhos para reduzir a desigualdade social",
        "O papel da tecnologia na saúde pública",
    ]

    dados = {
        "nome_aluno": random.choice(nomes),
        "titulo": random.choice(titulos),
        "competencia_1": nota(),
        "competencia_2": nota(),
        "competencia_3": nota(),
        "competencia_4": nota(),
        "competencia_5": nota(),
        "feedback_c1": "Bom domínio da norma padrão, com poucos desvios pontuais de concordância e pontuação.",
        "feedback_c2": "Tema compreendido e desenvolvido dentro da estrutura dissertativo-argumentativa.",
        "feedback_c3": "Argumentos consistentes, mas o repertório sociocultural ainda é limitado.",
        "feedback_c4": "Boa articulação entre parágrafos; alguns conectivos poderiam variar mais.",
        "feedback_c5": "Proposta de intervenção completa, mas faltou detalhar o agente executor.",
        "melhorias": "Ampliar o repertório sociocultural e detalhar melhor os agentes da proposta de intervenção.",
    }
    resultado = _salvar_e_notificar(dados)
    return jsonify({"status": "ok", "id": resultado["id"]}), 201


@app.route("/api/results")
def results():
    limite = request.args.get("limit", default=200, type=int)
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM redacoes ORDER BY id ASC LIMIT ?", (limite,)
    ).fetchall()
    conn.close()
    return jsonify([_linha_para_dict(r) for r in rows])


@app.route("/api/stream")
def stream():
    def gerar():
        fila = queue.Queue()
        with _clientes_lock:
            _clientes.append(fila)
        try:
            while True:
                try:
                    evento = fila.get(timeout=15)
                    yield f"data: {json.dumps(evento)}\n\n"
                except queue.Empty:
                    yield ": keep-alive\n\n"  # evita timeout de conexão ociosa
        finally:
            with _clientes_lock:
                _clientes.remove(fila)

    return Response(gerar(), mimetype="text/event-stream")


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True, threaded=True)
else:
    init_db()