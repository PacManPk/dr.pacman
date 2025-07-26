import hashlib

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def login_user(conn, user_id, password):
    with conn.cursor() as cur:
        cur.execute("SELECT password FROM mb_users WHERE user_id = %s", (user_id,))
        row = cur.fetchone()
        return row and row[0] == hash_password(password)

def register_user(conn, user_id, password, name, age, sex):
    with conn.cursor() as cur:
        cur.execute("SELECT user_id FROM mb_users WHERE user_id = %s", (user_id,))
        if cur.fetchone():
            return False, "User ID already exists."
        cur.execute("""
            INSERT INTO mb_users (user_id, password, name, age, sex)
            VALUES (%s, %s, %s, %s, %s)
        """, (user_id, hash_password(password), name, age, sex))
        conn.commit()
        return True, "Registered successfully."

def get_user_info(conn, user_id):
    with conn.cursor() as cur:
        cur.execute("SELECT name, age, sex FROM mb_users WHERE user_id = %s", (user_id,))
        row = cur.fetchone()
        return {"name": row[0], "age": row[1], "sex": row[2]} if row else {}
