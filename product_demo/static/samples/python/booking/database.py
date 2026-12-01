def find_user(connection, username):
    query = f"SELECT * FROM users WHERE username = '{username}'"
    return connection.execute(query).fetchall()
