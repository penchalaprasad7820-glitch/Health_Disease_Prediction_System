import os
from mongoengine import connect
from mongoengine.connection import get_db, disconnect
from dotenv import load_dotenv
from bson.json_util import dumps, loads

# Load .env from project root or current dir
base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
env_path = os.path.join(base_dir, '.env')
if os.path.exists(env_path):
    load_dotenv(env_path)
else:
    load_dotenv()

def get_mock_db_path():
    if os.environ.get('VERCEL'):
        return '/tmp/mock_db.json'
    # Check root dir first, then backend dir
    root_mock = os.path.join(base_dir, 'mock_db.json')
    backend_mock = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'mock_db.json')
    if os.path.exists(root_mock):
        return root_mock
    if os.path.exists(backend_mock):
        return backend_mock
    return root_mock

def dump_mock_db():
    try:
        db = get_db()
        data = {}
        for coll_name in ['users', 'prediction_history']:
            data[coll_name] = list(db[coll_name].find())
        target_path = get_mock_db_path()
        with open(target_path, 'w') as f:
            f.write(dumps(data))
    except Exception:
        pass

def load_mock_db():
    try:
        target_path = get_mock_db_path()
        if os.path.exists(target_path):
            with open(target_path, 'r') as f:
                data = loads(f.read())
            db = get_db()
            for coll_name, docs in data.items():
                if docs:
                    # Drop first to ensure fresh data (password updates etc.)
                    db[coll_name].drop()
                    db[coll_name].insert_many(docs)
    except Exception as e:
        print(f"[Database] Warning: could not load mock_db.json: {e}")

def init_db():
    mongo_uri = os.environ.get('MONGO_URI')

    if not mongo_uri or mongo_uri == 'mongodb://localhost:27017/disease_prediction':
        print("[Database] MONGO_URI not set or default. Using local persistent mock database.")
        try:
            import mongomock
        except ModuleNotFoundError:
            raise RuntimeError("mongomock is required for local fallback mode. Install with: pip install mongomock")
        connect('disease_prediction', host='localhost', mongo_client_class=mongomock.MongoClient)
        load_mock_db()
    else:
        try:
            conn = connect(
                host=mongo_uri,
                serverSelectionTimeoutMS=2500,
                connectTimeoutMS=2500,
                socketTimeoutMS=2500
            )
            conn.admin.command('ping')
            print("[Database] Connected to MongoDB Atlas successfully.")
        except Exception as e:
            print(f"[Database] MongoDB Atlas unreachable ({e}). Falling back to local persistent mock database.")
            try:
                disconnect(alias='default')
            except Exception:
                pass
            try:
                import mongomock
                connect('disease_prediction', host='localhost', mongo_client_class=mongomock.MongoClient)
                load_mock_db()
                print("[Database] Local mock database activated with existing user accounts.")
            except Exception as e2:
                print(f"[Database] Mock DB activation failed: {e2}")
