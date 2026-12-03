from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent
DATA = ROOT / "data"
DOCS = DATA / "documents"
DB = DATA / "knowledge_base.db"
CERT = BASE / "certs" / "russian_trusted_root_ca_pem.crt"

MODEL = "tf-idf-v1"
DEFAULT_MODEL = "GigaChat-2-Pro"
