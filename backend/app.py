import os, time
from decimal import Decimal, InvalidOperation
import psycopg2
from psycopg2.extras import RealDictCursor
from flask import Flask, jsonify, request

app = Flask(__name__)

def db():
    return psycopg2.connect(host=os.getenv("DB_HOST","database"), port=5432,
        dbname=os.environ["POSTGRES_DB"], user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"], connect_timeout=3)

def initialize():
    for attempt in range(30):
        try:
            with db() as conn:
                with conn.cursor() as cur:
                    cur.execute("""CREATE TABLE IF NOT EXISTS products(
                    id SERIAL PRIMARY KEY, name VARCHAR(100) NOT NULL, description TEXT,
                    price NUMERIC(10,2) NOT NULL CHECK(price>=0),
                    quantity INTEGER NOT NULL DEFAULT 0 CHECK(quantity>=0),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
                    cur.execute("SELECT COUNT(*) FROM products")
                    if cur.fetchone()[0] == 0:
                        cur.executemany("INSERT INTO products(name,description,price,quantity) VALUES(%s,%s,%s,%s)",[
                        ("Wireless Mouse","Ergonomic wireless mouse",799,25),
                        ("Mechanical Keyboard","RGB mechanical keyboard",2499,12),
                        ("USB-C Hub","Seven-port USB-C hub",1899,18),
                        ("Laptop Stand","Adjustable aluminium stand",1299,9),
                        ("Webcam","1080p USB webcam",2199,15)])
            print("Database initialized"); return
        except psycopg2.OperationalError:
            print(f"Waiting for database: attempt {attempt+1}/30"); time.sleep(2)
    raise RuntimeError("Database unavailable")

def validate(d):
    if not isinstance(d,dict): raise ValueError("JSON object required")
    name=str(d.get("name","")).strip()
    if not name or len(name)>100: raise ValueError("Name is required (max 100 characters)")
    try: price=Decimal(str(d.get("price",""))); qty=int(d.get("quantity",0))
    except (InvalidOperation,ValueError,TypeError): raise ValueError("Invalid price or quantity")
    if not price.is_finite() or price<0 or qty<0: raise ValueError("Price and quantity must be non-negative")
    return name,str(d.get("description","")),price,qty

def output(row):
    d=dict(row); d["price"]=float(d["price"]); d["created_at"]=d["created_at"].isoformat(); return d

@app.get("/health")
def health():
    try:
        with db() as conn:
            with conn.cursor() as cur: cur.execute("SELECT 1")
        return jsonify(status="healthy",database="connected")
    except psycopg2.Error: return jsonify(status="unhealthy"),503

@app.get("/api/products")
def all_products():
    with db() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT * FROM products ORDER BY id")
            return jsonify([output(r) for r in cur.fetchall()])

@app.get("/api/products/<int:pid>")
def one_product(pid):
    with db() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT * FROM products WHERE id=%s",(pid,)); r=cur.fetchone()
            if not r: return jsonify(error="Product not found"),404
            return jsonify(output(r))

@app.post("/api/products")
def add_product():
    try: values=validate(request.get_json(silent=True))
    except ValueError as e: return jsonify(error=str(e)),400
    with db() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("INSERT INTO products(name,description,price,quantity) VALUES(%s,%s,%s,%s) RETURNING *",values)
            result=output(cur.fetchone())
    return jsonify(result),201

@app.put("/api/products/<int:pid>")
def edit_product(pid):
    try: values=validate(request.get_json(silent=True))
    except ValueError as e: return jsonify(error=str(e)),400
    with db() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("UPDATE products SET name=%s,description=%s,price=%s,quantity=%s WHERE id=%s RETURNING *",(*values,pid))
            r=cur.fetchone()
            if not r: return jsonify(error="Product not found"),404
            result=output(r)
    return jsonify(result)

@app.delete("/api/products/<int:pid>")
def remove_product(pid):
    with db() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM products WHERE id=%s",(pid,))
            if cur.rowcount==0: return jsonify(error="Product not found"),404
    return "",204

if __name__=="__main__":
    initialize()
    app.run(host="0.0.0.0",port=5000)
