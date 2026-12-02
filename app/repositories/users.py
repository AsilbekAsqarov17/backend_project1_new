from psycopg import sql

def users_get(connection):
    with connection.cursor() as cursor:
        cursor.execute("SELECT * FROM users;")
        return cursor.fetchall()

    

def user_get(user_id : int, connection):
    with connection.cursor() as cursor:
        cursor.execute("SELECT * FROM users WHERE id = %s;",(user_id,))
        return cursor.fetchone()


def user_create(user, connection):

    with connection.cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO users (username, email, age, is_active) 
            VALUES(%s, %s, %s, %s)
            RETURNING id, username, email, age, is_active; 
            """,
            (user.username, user.email, user.age, user.is_active,)
        )
        return cursor.fetchone()

def user_replace(user_id,user, connection):

    with connection.cursor() as cursor:
        cursor.execute(
            """
            UPDATE users
            SET username = %s,
                email = %s,
                age = %s,
                is_active = %s
            WHERE id = %s
            RETURNING id, username, email, age, is_active;
            """,
            (user.username, user.email, user.age, user.is_active, user_id),
        )
        return cursor.fetchone()

def user_update(user_id : int, user, connection):
    
    columns = []
    values = []

    if user.username is not None:
        columns.append("username")
        values.append(user.username)

    if user.email is not None:
        columns.append("email")
        values.append(user.email)

    if user.age is not None: 
        columns.append("age")
        values.append(user.age)        

    if user.is_active is not None:
        columns.append("is_active")
        values.append(user.is_active)  
    if not columns:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT id, username, email, age, is_active FROM users WHERE id = %s;",
                    (user_id,),
                )
                return cursor.fetchone()
            
    set_clauses =[
        sql.SQL(" {} = %s").format(sql.Identifier(column))
        for column in columns
        ]
    query = sql.SQL(
        """
        UPDATE users
        SET {}
        WHERE id = %s
        RETURNING id, username, email, age, is_active;
        """
    ).format(sql.SQL(", ").join(set_clauses))

    values.append(user_id)

    with connection.cursor() as cursor:
        cursor.execute(query, values)
        return cursor.fetchone()


def user_delete(user_id, connection):

    with connection.cursor() as cursor:
        cursor.execute("DELETE FROM users WHERE id = %s RETURNING *;",(user_id,))
        return cursor.fetchone()
    