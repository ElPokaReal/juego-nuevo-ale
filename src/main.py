import sys

from .config import settings
from .db import ensure_database_exists, init_db, SessionLocal, test_mysql_connection
from .save_manager import ensure_default_slots, list_slots
from .ui_eel import run_login_ui
from .models import User


def prompt(msg: str) -> str:
    try:
        return input(msg)
    except EOFError:
        return ""


def main() -> None:
    print("=== Granja Financiera (modo consola temporal) ===")
    print("Parámetros de conexión (efectivos):")
    print(f"  Host: {settings.db_host}")
    print(f"  Puerto: {settings.db_port}")
    print(f"  Usuario: {settings.db_user}")
    print(f"  Base de datos: {settings.db_name}")
    print(f"  Password definido: {'sí' if bool(settings.db_password) else 'no'}")

    print("\nVerificando conexión a MySQL...")
    test = test_mysql_connection()
    if test["server_ok"]:
        print("  ✅ Conexión al servidor MySQL: OK")
    else:
        print("  ❌ Conexión al servidor MySQL: ERROR")
        if test["server_error"]:
            print(f"     Detalle: {test['server_error']}")
        print("Corrige las credenciales en .env y vuelve a intentar.")
        return

    if test["db_ok"]:
        print("  ✅ Conexión a la base de datos específica: OK")
    else:
        print("  ⚠️ No se pudo conectar a la base de datos específica. Se intentará crearla si no existe.")

    print("Inicializando base de datos...")
    ensure_database_exists()
    init_db()

    with SessionLocal() as db:
        user_id = run_login_ui(db)
        if user_id is None:
            print("Salida desde la UI de login.")
            return

        user = db.query(User).filter(User.id == user_id).one()
        ensure_default_slots(db, user)

        # Placeholder: después del login, mostrar/gestionar slots por consola (temporal)
        # Próximo paso: escena principal del juego.
        print(f"Bienvenido, {user.username}!")
        print("Tus slots de guardado:")
        slots = list_slots(db, user)
        for s in slots:
            status = "vacío" if not s.data else "con datos"
            print(f"  {s.slot_index}) {status}")

    print("Hasta pronto. Próximo paso: menú Pygame de login.")


if __name__ == "__main__":
    main()
