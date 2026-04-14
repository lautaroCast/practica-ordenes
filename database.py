from sqlmodel import create_engine, Session

sqlite_file_name = "database.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

# echo=True ayuda a ver las sentencias SQL durante el desarrollo, lo dejo False para que la salida sea limpia
engine = create_engine(sqlite_url, echo=False)

def get_session():
    """
    Patrón Unit of Work simple usando Session.
    Cualquier error dentro de la ruta (endpoint) generará una excepción,
    y FastAPI cerrará la sesión. Si hubo un error no se hace commit.
    """
    with Session(engine) as session:
        yield session
