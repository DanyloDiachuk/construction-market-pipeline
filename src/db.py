from sqlalchemy import create_engine, text
import logging
import os
from dotenv import load_dotenv
load_dotenv()


def get_engine():
    engine = create_engine(
        f"postgresql+psycopg://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
    )
    return engine


def init_db(file_path, engine):
    with open(file_path, 'r', encoding='utf-8') as file:
        sql_script = file.read()

    with engine.connect() as connection:
        with connection.begin():
            connection.execute(text(sql_script))
    logging.info(f"File {file_path} successfully executed!")
