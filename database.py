import sqlite3

class DatabaseManager:
    def __init__(self, db_name):
        self.connection = sqlite3.connect(db_name)
        self.cursor = self.connection.cursor()

    def create_table(self, create_table_sql):
        """
        Create a table using the create_table_sql statement
        """
        try:
            self.cursor.execute(create_table_sql)
        except sqlite3.Error as e:
            print(e)

    def insert_data(self, insert_sql, data):
        """
        Insert data into the table
        """
        try:
            self.cursor.execute(insert_sql, data)
            self.connection.commit()
        except sqlite3.Error as e:
            print(e)

    def query_data(self, query_sql):
        """
        Query data from the table
        """
        self.cursor.execute(query_sql)
        return self.cursor.fetchall()

    def close_connection(self):
        """
        Close the database connection
        """
        if self.connection:
            self.connection.close()