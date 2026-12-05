from psycopg import sql

def tasks_get(
    connection, 
    completed : bool |None = None,
    priority : int | None = None,
    user_id : int | None = None,
    page : int = 1,
    ):
    limit = 10
    offset = (page - 1) * limit

    conditions = []
    values = []
    if completed is not None:
        conditions.append(sql.SQL("completed = %s"))
        values.append(completed)

    if priority is not None:
        conditions.append(sql.SQL("priority = %s"))
        values.append(priority)

    if user_id is not None:
        conditions.append(sql.SQL("user_id = %s"))
        values.append(user_id)

    where_clause = (
        sql.SQL("WHERE ") + sql.SQL(" AND ").join(conditions)
        if conditions
        else sql.SQL("")
    )
    count_query = sql.SQL("SELECT COUNT(*) AS total FROM tasks {};").format(where_clause)

    data_query = sql.SQL(
        """
        SELECT id, title, description, priority, completed, user_id, created_at
        FROM tasks 
        {}
        ORDER BY id ASC
        LIMIT %s OFFSET %s;
        """
    ).format(where_clause)
   
    with connection.cursor() as cursor:
        cursor.execute(count_query, values)
        total = cursor.fetchone()["total"]
        values.append(limit)
        values.append(offset)
        cursor.execute(data_query, values)
        items = cursor.fetchall()

    return {
        "items": items,
        "total": total,
        "limit": limit,
        "offset": offset,
    }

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
            RETURNING id, title, description, priority, completed, user_id, created_at;
            """,
            (task.title, task.description, task.priority, task.completed, task.user_id, task_id),
        )
        return cursor.fetchone()

def task_update(task_id, task, connection):

    updates = task.model_dump(exclude_unset=True, exclude_none=True)
    updates.pop("id", None)
    updates.pop("created_at", None)

    if not updates:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT id, title, description, priority, completed, user_id, created_at FROM tasks WHERE id = %s;",
                (task_id,),
            )
            return cursor.fetchone()

    columns = list(updates.keys())
    values = list(updates.values())

    set_clauses = [
        sql.SQL(" {} = %s").format(sql.Identifier(column))
        for column in columns
    ]

    query = sql.SQL(
        """ 
        UPDATE tasks
        SET {}
        WHERE id = %s
        RETURNING id, title, description, priority, completed, user_id, created_at;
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

