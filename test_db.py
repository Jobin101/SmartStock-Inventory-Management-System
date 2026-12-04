

from db import get_db_connection

try:
    connection = get_db_connection()

    print("MySQL Connected Successfully!")

    with connection.cursor() as cursor:

        cursor.execute("SHOW TABLES")

        tables = cursor.fetchall()

        print("Available Tables:")

        for table in tables:
            print(table)

    connection.close()

except Exception as e:

    print("Connection Failed!")
    print(e)
