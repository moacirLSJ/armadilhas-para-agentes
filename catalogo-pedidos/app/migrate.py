from app.container import database_path
from app.migrations import upgrade

if __name__ == "__main__":
    applied = upgrade(database_path())
    print("\n".join(applied) if applied else "Nenhuma migração pendente.")
