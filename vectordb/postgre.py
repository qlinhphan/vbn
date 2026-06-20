import psycopg2
import psycopg2.extras
from dotenv import load_dotenv
load_dotenv()
import os

def init_postgre():
    conn = psycopg2.connect(
        host=os.getenv("HOST_POSTGRE"),
        port=os.getenv("PORT_POSTGRE"),
        database=os.getenv("DATABASE_PORTGRE"),
        user=os.getenv("USER_POSTGRE"),
        password=os.getenv("PASSWORD_POSTGRE")
    )
    cursor = conn.cursor()

    return cursor

def create_table_postgre(cursor):
    create_table_query = """
        CREATE TABLE IF NOT EXISTS history (
            id SERIAL PRIMARY KEY,
            sessionId VARCHAR(100) NOT NULL,
            userId VARCHAR(100) NOT NULL,
            content TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS knowledge (
            id SERIAL PRIMARY KEY,
            name_doc TEXT NOT NULL,
            content TEXT NOT NULL,
            vector JSONB NOT NULL
        );
    """
    cursor.execute(create_table_query)
    cursor.connection.commit()

def save_data_into_postgre(cursor, sessionId, userId, content):
    insert_query = """
        INSERT INTO history (sessionId, userId, content) 
        VALUES (%s, %s, %s);
    """
    data_to_insert = (sessionId, userId, content) 
    
    cursor.execute(insert_query, data_to_insert)
    cursor.connection.commit()


def load_knowledge_postgre(cursor):
    cursor.execute(
        """
            SELECT name_doc, content, vector
            FROM knowledge
            ORDER BY id ASC;
        """
    )
    rows = cursor.fetchall()
    return [
        {
            "name_doc": name_doc,
            "content": content,
            "vector": vector,
        }
        for name_doc, content, vector in rows
    ]


def save_knowledge_postgre(list_path_file, load_data, cursor, get_embedding):
    name_docs = []
    attentions = []
    content_table = []
    for file_path in list_path_file:
        chunks = load_data(file_name=file_path)
        chunks = [chunk for chunk in chunks if len(chunk[0]) > 0]
        name_docs.append(os.path.basename(file_path))
        attentions.append(chunks[-1][0])
        content = chunks[2 : len(chunks) - 1]

        data_need = []
        for cont in content:
            table = {}
            table['Dáº¤U HIá»†U LÃ‚M SÃ€NG Gá»¢I Ã'] = cont[1]
            table['PHÆ¯Æ NG PHÃP'] = cont[2]
            table['GHI CHÃš'] = cont[3]
            data_need.append(table)
        content_table.append(data_need)

    insert_query = """
        INSERT INTO knowledge (name_doc, content, vector)
        VALUES (%s, %s, %s);
    """
    for nd, a, ct in zip(name_docs, attentions, content_table):
        for c in ct:
            content = (
                'Dáº¤U HIá»†U LÃ‚M SÃ€NG Gá»¢I Ã: '
                + c['Dáº¤U HIá»†U LÃ‚M SÃ€NG Gá»¢I Ã']
                + ", "
                + 'PHÆ¯Æ NG PHÃP: '
                + c['PHÆ¯Æ NG PHÃP']
                + ", "
                + 'GHI CHÃš: '
                + c['GHI CHÃš']
                + ", "
                + 'LÆ¯U Ã: '
                + a
            )
            vector = get_embedding(content)
            if not isinstance(vector, list) or len(vector) == 0:
                raise RuntimeError("Khong tao duoc embedding, khong luu knowledge vao PostgreSQL")

            cursor.execute(
                insert_query,
                (nd, content, psycopg2.extras.Json(vector)),
            )

    cursor.connection.commit()
    print("saved knowledge into postgre successfully!!!")
