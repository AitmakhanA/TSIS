import psycopg2

# ── ПОДКЛЮЧЕНИЕ ──
conn = psycopg2.connect(
    dbname="snake_game",
    user="postgres",
    password="12345",   # ← поменяй под себя
    host="localhost",
    port="5432"
)

cur = conn.cursor()


# ── СОЗДАТЬ ИГРОКА ──
def get_or_create_player(username):
    cur.execute("SELECT id FROM players WHERE username=%s", (username,))
    res = cur.fetchone()

    if res:
        return res[0]

    cur.execute(
        "INSERT INTO players (username) VALUES (%s) RETURNING id",
        (username,)
    )
    conn.commit()
    return cur.fetchone()[0]


# ── СОХРАНИТЬ РЕЗУЛЬТАТ ──
def save_game(player_id, score, level):
    cur.execute(
        "INSERT INTO game_sessions (player_id, score, level_reached) VALUES (%s, %s, %s)",
        (player_id, score, level)
    )
    conn.commit()


# ── ТОП 10 ──
def get_top_scores():
    cur.execute("""
        SELECT p.username, g.score
        FROM game_sessions g
        JOIN players p ON g.player_id = p.id
        ORDER BY g.score DESC
        LIMIT 10
    """)
    return cur.fetchall()


# ── ЛУЧШИЙ РЕЗУЛЬТАТ ──
def get_best_score(player_id):
    cur.execute(
        "SELECT MAX(score) FROM game_sessions WHERE player_id=%s",
        (player_id,)
    )
    res = cur.fetchone()[0]
    return res if res else 0
