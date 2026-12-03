import os
from dotenv import load_dotenv
import pymysql

load_dotenv()


def get_db_connection():
  return pymysql.connect(
      host=os.getenv("DB_HOST", "localhost"),
      port=int(os.getenv("DB_PORT", 3306)),
      user=os.getenv("DB_USER", "root"),
      password=os.getenv("DB_PASSWORD", ""),
      database=os.getenv("DB_NAME", "quan_ly_hoc_sinh_db"),
      charset="utf8mb4",
      cursorclass=pymysql.cursors.DictCursor,
  )
