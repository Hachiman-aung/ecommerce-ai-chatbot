import math
import psycopg2
from psycopg2.extras import RealDictCursor
from app.config import settings


def get_db_connection():
    return psycopg2.connect(settings.DATABASE_URL)


# ==========================================
# 1. Vector / Semantic Cache Functions
# ==========================================

def cosine_similarity(v1: list[float], v2: list[float]) -> float:
    """Calculates cosine similarity between two float vectors."""
    if not v1 or not v2 or len(v1) != len(v2):
        return 0.0
    dot_product = sum(a * b for a, b in zip(v1, v2))
    norm_v1 = math.sqrt(sum(a * a for a in v1))
    norm_v2 = math.sqrt(sum(b * b for b in v2))
    if norm_v1 == 0 or norm_v2 == 0:
        return 0.0
    return dot_product / (norm_v1 * norm_v2)


def search_semantic_cache(query_vector: list[float], threshold: float = 0.85) -> str | None:
    """Searches PostgreSQL cache using native float array cosine similarity."""
    if not query_vector:
        return None

    try:
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute(
            "SELECT response_text, query_vector FROM semantic_cache ORDER BY id DESC LIMIT 100;"
        )
        rows = cur.fetchall()
        cur.close()
        conn.close()

        for row in rows:
            cached_vector = row["query_vector"]
            if cached_vector and cosine_similarity(query_vector, cached_vector) >= threshold:
                return row["response_text"]
    except Exception as e:
        print(f"Cache search error: {e}")

    return None


def save_to_semantic_cache(
    query_text: str,
    query_vector: list[float],
    response_text: str,
    intent: str,
    language: str
):
    """Saves a query and its response vector to PostgreSQL."""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO semantic_cache (query_text, query_vector, response_text, intent, language)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (query_text, query_vector, response_text, intent, language)
        )
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print(f"Cache save error: {e}")


# ==========================================
# 2. Northwind Ecommerce Query Functions
# ==========================================

def query_customer_orders(customer_id: str) -> list[dict]:
    """Queries recent orders for a given Northwind customer ID."""
    try:
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute(
            """
            SELECT o.order_id, o.order_date, o.shipped_date, o.ship_country,
                   d.unit_price, d.quantity, p.product_name
            FROM orders o
            JOIN order_details d ON o.order_id = d.order_id
            JOIN products p ON d.product_id = p.product_id
            WHERE o.customer_id = %s
            ORDER BY o.order_date DESC
            LIMIT 5;
            """,
            (customer_id,)
        )
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return [dict(row) for row in rows]
    except Exception as e:
        print(f"Error querying customer orders: {e}")
        return []


def query_products(search_term: str) -> list[dict]:
    """Queries products by name or category."""
    try:
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute(
            """
            SELECT product_id, product_name, unit_price, units_in_stock
            FROM products
            WHERE LOWER(product_name) LIKE %s
            LIMIT 10;
            """,
            (f"%{search_term.lower()}%",)
        )
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return [dict(row) for row in rows]
    except Exception as e:
        print(f"Error querying products: {e}")
        return []
