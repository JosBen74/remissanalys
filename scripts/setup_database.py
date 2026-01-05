#!/usr/bin/env python3
"""
Setup script för databas
Kör detta script för att skapa databas och ladda initial data
"""

import subprocess
import sys
from pathlib import Path

def run_command(cmd, description):
    """Kör ett kommando och hantera errors"""
    print(f"\n{description}...")
    try:
        result = subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True)
        print(f"✓ {description} klar!")
        if result.stdout:
            print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Fel: {description} misslyckades!")
        print(f"Error: {e.stderr}")
        return False

def main():
    """Huvudfunktion"""
    print("="*60)
    print("DATABAS-SETUP - REMISSANALYS")
    print("="*60)

    # Kontrollera att schema.sql finns
    schema_path = Path(__file__).parent.parent / "database" / "schema.sql"
    if not schema_path.exists():
        print(f"✗ Fel: schema.sql hittades inte på {schema_path}")
        sys.exit(1)

    # Fråga efter databasinformation
    print("\nAnge databasinformation:")
    db_user = input("PostgreSQL användarnamn (default: postgres): ") or "postgres"
    db_name = input("Databasnamn (default: remissanalys): ") or "remissanalys"

    # Skapa databas
    create_db_cmd = f'psql -U {db_user} -c "CREATE DATABASE {db_name};"'
    if not run_command(create_db_cmd, f"Skapar databas '{db_name}'"):
        print("\nOBS: Om databasen redan finns, fortsätt till nästa steg.")

    # Kör schema
    schema_cmd = f'psql -U {db_user} -d {db_name} -f "{schema_path}"'
    if run_command(schema_cmd, "Laddar databasschema"):
        print("\n" + "="*60)
        print("DATABAS-SETUP KLAR!")
        print("="*60)
        print(f"\nDatabasen '{db_name}' är klar att använda.")
        print("\nNästa steg:")
        print("1. Konfigurera .env med DATABASE_URL")
        print(f"   DATABASE_URL=postgresql://{db_user}:PASSWORD@localhost:5432/{db_name}")
        print("2. Starta backend: cd backend && uvicorn app.main:app --reload")
    else:
        print("\n✗ Databas-setup misslyckades!")
        sys.exit(1)

if __name__ == "__main__":
    main()
