"""Outils d'administration Civitas.

    python manage.py train                         réentraîne et évalue tous les modèles
    python manage.py add-user LOGIN MOTDEPASSE "Nom Prénom" [admin|agent]
    python manage.py refresh new-york              données quotidiennes en direct (Socrata)
    python manage.py extract-ore COM_conso.zip     régénère les données énergie des villes françaises
    python manage.py build-demo                    génère dist/civitas-demo.html (démo autonome)
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "backend"))


def main(argv):
    if not argv:
        sys.exit(__doc__)
    cmd, args = argv[0], argv[1:]
    if cmd == "train":
        from app.ml.training import train_all
        train_all()
    elif cmd == "add-user":
        from app.auth import add_user
        login, pwd, nom = args[:3]
        add_user(login, pwd, nom, args[3] if len(args) > 3 else "agent")
        print(f"Utilisateur {login} enregistré.")
    elif cmd == "refresh":
        from app.live import refresh_city
        print(refresh_city(args[0]))
        from app.ml.training import train_all
        train_all()
    elif cmd == "extract-ore":
        sys.path.insert(0, str(ROOT / "scripts"))
        import extract_ore
        extract_ore.main(args[0])
    elif cmd == "build-demo":
        sys.path.insert(0, str(ROOT / "scripts"))
        import build_demo
        build_demo.main()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
