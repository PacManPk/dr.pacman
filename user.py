import bcrypt

def register_user(conn, user_id, name, dob, gender, password):
    cur = conn.cursor()
    try:
        cur.execute("SELECT user_id FROM mb_users WHERE user_id = %s", (user_id,))
        if cur.fetchone():
            return False, "User ID already exists."

        hashed_pw = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        cur.execute("""
            INSERT INTO mb_users (user_id, name, dob, gender, password)
            VALUES (%s, %s, %s, %s, %s)
        """, (user_id, name, dob, gender, hashed_pw))
        conn.commit()
        return True, "Account created successfully."
    except Exception as e:
        return False, str(e)

def login_user(conn, user_id, password):
    cur = conn.cursor()
    cur.execute("SELECT password FROM mb_users WHERE user_id = %s", (user_id,))
    result = cur.fetchone()
    if result and bcrypt.checkpw(password.encode(), result[0].encode()):
        return True
    return False

def get_user_info(conn, user_id):
    cur = conn.cursor()
    cur.execute("SELECT name, dob, gender FROM mb_users WHERE user_id = %s", (user_id,))
    result = cur.fetchone()
    return {"name": result[0], "dob": result[1], "gender": result[2]} if result else {}
