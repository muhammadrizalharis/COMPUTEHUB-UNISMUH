"""Perintah pengelola: python -m app.cli buat-admin NAMA_PENGGUNA "Nama Lengkap" """
import argparse
import getpass
import sys

from pydantic import ValidationError
from sqlalchemy.orm import sessionmaker

from .core.config import load
from .core.database import Base, make_engine
from .models import Role, record
from .schemas.account import Registration
from .services.accounts import AccountError, create_user


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Pengelolaan ComputeHub")
    command = parser.add_subparsers(dest="command", required=True).add_parser("buat-admin", help="membuat akun admin")
    command.add_argument("username")
    command.add_argument("name")
    args = parser.parse_args(argv)
    # Kata sandi diketik, bukan ditulis di perintah, supaya tidak tersimpan di riwayat terminal.
    password = getpass.getpass("Kata sandi (min. 10 huruf): ") if sys.stdin.isatty() else sys.stdin.readline().strip()
    try:
        data = Registration(username=args.username, name=args.name, password=password)
    except ValidationError as error:
        print("Belum benar:", ", ".join(str(e["loc"][0]) for e in error.errors()), file=sys.stderr)
        return 1
    engine = make_engine(load().database_url)
    Base.metadata.create_all(engine)
    try:
        with sessionmaker(engine).begin() as db:
            create_user(db, data.username, data.name, data.password, Role.ADMIN)
            record(db, data.username, "admin dibuat", "lewat terminal")
    except AccountError as error:
        print(error, file=sys.stderr)
        return 1
    print(f"Admin {data.username} siap dipakai.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
