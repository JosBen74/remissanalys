"""
Seed-script för att ladda verksamhetsområden och perspektiv till databasen
Kör detta script efter att ha kört migreringarna
"""

import json
import sys
from pathlib import Path
from datetime import date

# Lägg till backend till path
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings
from app.models.database import (
    Base, Verksamhetsområde, StrategiskPrioritering,
    PerspektivKatalog, PerspektivVerksamhetsområde
)


def load_json_data(filepath: Path) -> dict:
    """Läs in JSON-data från fil"""
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)


def seed_verksamhetsomraden(session, data_dir: Path):
    """Seed verksamhetsområden och strategiska prioriteringar"""

    # Läs in data
    verksamhetsomraden_data = load_json_data(data_dir / "verksamhetsomraden_seed.json")

    print("Seedar verksamhetsområden...")
    for vo_data in verksamhetsomraden_data["verksamhetsområden"]:
        # Kontrollera om redan finns
        existing = session.query(Verksamhetsområde).filter_by(namn=vo_data["namn"]).first()
        if existing:
            print(f"  - {vo_data['namn']} finns redan, hoppar över")
            continue

        vo = Verksamhetsområde(
            namn=vo_data["namn"],
            beskrivning=vo_data["beskrivning"],
            kärnuppgifter=vo_data["kärnuppgifter"],
            nyckelord=vo_data["nyckelord"],
            nyckelord_vikt=vo_data.get("nyckelord_vikt", 0.5),
            prioritet=vo_data["prioritet"],
            aktiv=True
        )
        session.add(vo)
        print(f"  + Lade till: {vo_data['namn']}")

    session.commit()
    print(f"✓ {len(verksamhetsomraden_data['verksamhetsområden'])} verksamhetsområden seedade\n")

    print("Seedar strategiska prioriteringar...")
    for sp_data in verksamhetsomraden_data["strategiska_prioriteringar"]:
        existing = session.query(StrategiskPrioritering).filter_by(namn=sp_data["namn"]).first()
        if existing:
            print(f"  - {sp_data['namn']} finns redan, hoppar över")
            continue

        sp = StrategiskPrioritering(
            namn=sp_data["namn"],
            beskrivning=sp_data["beskrivning"],
            fokusområden=sp_data["fokusområden"],
            konkreta_insatser=sp_data["konkreta_insatser"],
            aktiv=True
        )
        session.add(sp)
        print(f"  + Lade till: {sp_data['namn']}")

    session.commit()
    print(f"✓ {len(verksamhetsomraden_data['strategiska_prioriteringar'])} strategiska prioriteringar seedade\n")


def seed_perspektiv(session, data_dir: Path):
    """Seed perspektivkatalog"""

    perspektiv_data = load_json_data(data_dir / "perspektiv_katalog_utokad.json")

    print("Seedar perspektiv...")
    for p_data in perspektiv_data["perspektiv"]:
        existing = session.query(PerspektivKatalog).filter_by(
            perspektiv_namn=p_data["perspektiv_namn"]
        ).first()

        if existing:
            print(f"  - {p_data['perspektiv_namn']} finns redan, hoppar över")
            continue

        perspektiv = PerspektivKatalog(
            perspektiv_namn=p_data["perspektiv_namn"],
            kategori=p_data["kategori"],
            beskrivning=p_data["beskrivning"],
            indikatorer=p_data["indikatorer"],
            version="3.0",
            aktiv_från=date.today()
        )
        session.add(perspektiv)
        print(f"  + Lade till: {p_data['perspektiv_namn']}")

    session.commit()
    print(f"✓ {len(perspektiv_data['perspektiv'])} perspektiv seedade\n")


def seed_perspektiv_verksamhetsomrade_mappning(session, data_dir: Path):
    """Skapa kopplingar mellan perspektiv och verksamhetsområden"""

    perspektiv_data = load_json_data(data_dir / "perspektiv_katalog_utokad.json")

    print("Skapar kopplingar perspektiv <-> verksamhetsområden...")

    for p_data in perspektiv_data["perspektiv"]:
        perspektiv = session.query(PerspektivKatalog).filter_by(
            perspektiv_namn=p_data["perspektiv_namn"]
        ).first()

        if not perspektiv:
            print(f"  ! Perspektiv '{p_data['perspektiv_namn']}' saknas, kan inte skapa kopplingar")
            continue

        for vo_namn in p_data.get("verksamhetsområden", []):
            vo = session.query(Verksamhetsområde).filter_by(namn=vo_namn).first()

            if not vo:
                print(f"  ! Verksamhetsområde '{vo_namn}' saknas, hoppar över")
                continue

            # Kontrollera om koppling redan finns
            existing = session.query(PerspektivVerksamhetsområde).filter_by(
                perspektiv_id=perspektiv.id,
                verksamhetsområde_id=vo.id
            ).first()

            if existing:
                continue

            # Skapa koppling
            relevans_nivå = p_data.get("relevans_nivå", "Ibland")
            koppling = PerspektivVerksamhetsområde(
                perspektiv_id=perspektiv.id,
                verksamhetsområde_id=vo.id,
                relevans=relevans_nivå
            )
            session.add(koppling)
            print(f"  + Kopplade '{perspektiv.perspektiv_namn}' till '{vo_namn}' (Relevans: {relevans_nivå})")

    session.commit()
    print("✓ Kopplingar skapade\n")


def main():
    """Huvudfunktion"""
    print("=" * 60)
    print("SEED DATABAS - Remissanalys")
    print("=" * 60)
    print()

    # Skapa databasanslutning
    engine = create_engine(settings.DATABASE_URL)
    Session = sessionmaker(bind=engine)
    session = Session()

    # Data directory
    data_dir = Path(__file__).parent.parent / "backend" / "app" / "data"

    if not data_dir.exists():
        print(f"❌ Data-katalog saknas: {data_dir}")
        return

    try:
        # Seed data
        seed_verksamhetsomraden(session, data_dir)
        seed_perspektiv(session, data_dir)
        seed_perspektiv_verksamhetsomrade_mappning(session, data_dir)

        print("=" * 60)
        print("✓ SEEDING KLAR!")
        print("=" * 60)

    except Exception as e:
        print(f"\n❌ FEL vid seeding: {e}")
        session.rollback()
        raise
    finally:
        session.close()


if __name__ == "__main__":
    main()
