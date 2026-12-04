#Este archivo toma las claves generadas en test y las protege
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(dotenv_path=BASE_DIR / ".env")
print("Usuario MySQL:", os.getenv("MYSQL_USER"))

class Config:
    API_KEY= os.getenv("API_KEY")
    SECRET_KEY = os.getenv("API_KEY")

    MYSQL_HOST= os.getenv("MYSQL_HOST")
    MYSQL_USER= os.getenv("MYSQL_USER")
    MYSQL_PASSWORD= os.getenv("MYSQL_PASSWORD")
    MYSQL_DB= os.getenv("MYSQL_DATABASE")