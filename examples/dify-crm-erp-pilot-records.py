"""Keep the synthetic CRM and ERP records outside the Dify workflow."""

from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import re
import sqlite3
import sys
from urllib.parse import parse_qs, urlsplit


DEAL_KEY = re.compile(r"CRM-SIM-(?:0[1-5]|MISSING)\Z")
SKU = "DEMO-PART-A"
QUANTITY = 2
DATABASE = None


def connect():
    db = sqlite3.connect(DATABASE, timeout=5)
    db.row_factory = sqlite3.Row
    return db


def initialize():
    with closing(connect()) as db, db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS crm(
                id INTEGER PRIMARY KEY, deal TEXT UNIQUE NOT NULL,
                sku TEXT NOT NULL, qty INTEGER NOT NULL, order_no TEXT
            );
            CREATE TABLE IF NOT EXISTS erp(
                id INTEGER PRIMARY KEY, deal TEXT UNIQUE NOT NULL,
                sku TEXT NOT NULL, qty INTEGER NOT NULL, order_no TEXT UNIQUE NOT NULL
            );
        """)


def read_deal(db, key):
    crm = db.execute("SELECT * FROM crm WHERE deal=?", (key,)).fetchone()
    erp = db.execute("SELECT * FROM erp WHERE deal=?", (key,)).fetchone()
    return {"crm": dict(crm) if crm else None, "erp": dict(erp) if erp else None}


def create_order(db, key, data):
    if data.get("sku") != SKU or data.get("qty") != QUANTITY:
        return 422, {"error": "Invalid synthetic order parameters"}
    db.execute(
        "INSERT INTO erp(deal,sku,qty,order_no) VALUES(?,?,?,?) ON CONFLICT(deal) DO NOTHING",
        (key, SKU, QUANTITY, "SIM-SO-" + key),
    )
    return 200, read_deal(db, key)["erp"]


def write_order_number(db, key, data):
    current = read_deal(db, key)
    order = data.get("order_no")
    if not current["crm"] or not current["erp"] or current["erp"]["order_no"] != order:
        return 422, {"error": "Order receipt does not match this deal"}
    row = db.execute(
        "UPDATE crm SET order_no=? WHERE deal=? AND (order_no IS NULL OR order_no=?)",
        (order, key, order),
    )
    if row.rowcount != 1:
        return 409, {"error": "CRM already has a different order"}
    return 200, read_deal(db, key)["crm"]


def initialize_case(db, key, data):
    db.execute(
        "INSERT INTO crm(deal,sku,qty,order_no) VALUES(?,?,?,?)",
        (key, SKU, QUANTITY, data.get("order_no")),
    )
    if data.get("existing_order"):
        create_order(db, key, {"sku": SKU, "qty": QUANTITY})
    return 201, read_deal(db, key)


def dispatch(db, method, path, key, data):
    if (method, path) == ("GET", "/health"):
        return 200, {"ok": True}
    if not DEAL_KEY.fullmatch(key):
        return 400, {"error": "Invalid synthetic deal identifier"}
    if (method, path) == ("GET", "/deal"):
        return 200, read_deal(db, key)
    if (method, path) == ("GET", "/state"):
        orders = db.execute("SELECT * FROM erp ORDER BY id")
        return 200, {"deal": read_deal(db, key), "orders": [dict(row) for row in orders]}
    if (method, path) == ("POST", "/erp/order"):
        return create_order(db, key, data)
    if (method, path) == ("POST", "/crm/order-number"):
        return write_order_number(db, key, data)
    if (method, path) == ("POST", "/fixture"):
        return initialize_case(db, key, data)
    return 404, {"error": "Unknown fixture route"}


class Handler(BaseHTTPRequestHandler):
    def respond(self):
        url = urlsplit(self.path)
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 <= size <= 4096:
                raise ValueError("Fixture request is too large")
            body = json.loads(self.rfile.read(size)) if size else {}
            if not isinstance(body, dict):
                raise ValueError("Fixture request must be a JSON object")
            key = parse_qs(url.query).get("deal", [""])[0]
            with closing(connect()) as db, db:
                status, result = dispatch(db, self.command, url.path, key, body)
        except (ValueError, sqlite3.IntegrityError):
            status, result = 400, {"error": "Invalid fixture input"}
        response = json.dumps(result).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(response)))
        self.end_headers()
        self.wfile.write(response)

    do_GET = respond
    do_POST = respond


if __name__ == "__main__":
    DATABASE = sys.argv[1]
    initialize()
    ThreadingHTTPServer((sys.argv[2], int(sys.argv[3])), Handler).serve_forever()
