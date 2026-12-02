from psycopg import sql

def tasks_get(connection):
    with connection.cursor() as cursor:
        cursor.execute("SELECT * FROM tasks;")
        return cursor.fetchall()

def task_get(task_id, conection):
    with conection.cursor() as cursor:
        cursor.execute("SELECT * FROM tasks WHERE id = %s", (task_id,))
        return cursor.fetchone()

def task_get_by_user_id(user_id, connection):
    with connection.cursor() as cursor:
        cursor.execute("SELECT * FROM tasks WHERE user_id = %s", (user_id,))
        return cursor.fetchall()

def task_create(task,connection):
    
    with connection.cursor() as cursor:
        cursor.execute("""
            INSERT INTO tasks (title, description, priority, completed, user_id)
            VALUES(%s, %s, %s, %s, %s)
            RETURNING *
            """, 
            (task.title, task.description, task.priority, task.completed, task.user_id),)
        return cursor.fetchone()

def task_replace(task_id,task, connection):

    with connection.cursor() as cursor:
        
        cursor.execute(
            """
            UPDATE tasks
            SET title = %s,
                description = %s,
                priority = %s,
                completed = %s,
                user_id = %s
            WHERE id = %s
            RETURNING id, title, description, priority, completed, user_id;
            """,
            (task.title, task.description, task.priority, task.completed, task.user_id, task_id),
        )
        return cursor.fetchone()

def task_update(task_id, task, connection):

    columns = []
    values = []

    if task.title is not None:
        columns.append("title")
        values.append(task.title)

    if task.description is not None:
        columns.append("description")
        values.append(task.description)

    if task.priority is not None:
        columns.append("priority")
        values.append(task.priority)

    if task.completed is not None:
        columns.append("completed")
        values.append(task.completed)

    if task_id is not None:
        columns.append("id")
        values.append(task_id)

    if not columns:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT id, title, description, priority, completed, user_id FROM tasks WHERE id = %s;",
                (task_id,),
            )
            return cursor.fetchone()

    set_clauses = []
    for column in columns:
        set_clauses.append(
            sql.SQL(" {} = %s").format(sql.Identifier(column))
        )

    query = sql.SQL(
            """
                UPDATE tasks
                SET {}
                WHERE id = %s
                RETURNING id,title , description, priority, completed, user_id;
            """
        ).format(sql.SQL(", ").join(set_clauses))
    values.append(task_id)
    with connection.cursor() as cursor:
        cursor.execute(query, values)
        return cursor.fetchone()  


def task_delete(task_id, conection):
    with conection.cursor() as cursor:
        cursor.execute("DELETE FROM tasks WHERE id = %s RETURNING *", (task_id,))
        return cursor.fetchone()

