#!/usr/bin/env python3
"""
Test script för att verifiera installation
"""

import sys
from pathlib import Path

# Lägg till backend till path
backend_path = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_path))

def test_imports():
    """Testa att alla moduler kan importeras"""
    print("\n1. Testar imports...")
    try:
        from app.core.config import settings
        from app.models.database import Base, Remissyttrande
        from app.services.pdf_processor import PDFProcessor
        from app.services.llm_analyzer import LLMAnalyzer
        print("   ✓ Alla moduler kan importeras")
        return True
    except ImportError as e:
        print(f"   ✗ Import-fel: {e}")
        return False

def test_config():
    """Testa konfiguration"""
    print("\n2. Testar konfiguration...")
    try:
        from app.core.config import settings

        # Kontrollera obligatoriska variabler
        if not settings.DATABASE_URL:
            print("   ⚠ DATABASE_URL är inte satt i .env")
            return False

        if "your_api_key_here" in settings.ANTHROPIC_API_KEY:
            print("   ⚠ ANTHROPIC_API_KEY är inte konfigurerad i .env")
            return False

        print(f"   ✓ Konfiguration OK")
        print(f"     - App: {settings.APP_NAME} v{settings.APP_VERSION}")
        print(f"     - Database: {settings.DATABASE_URL.split('@')[-1] if '@' in settings.DATABASE_URL else 'konfigurerad'}")
        return True
    except Exception as e:
        print(f"   ✗ Konfigurations-fel: {e}")
        return False

def test_database():
    """Testa databaskoppling"""
    print("\n3. Testar databaskoppling...")
    try:
        from sqlalchemy import create_engine
        from app.core.config import settings

        engine = create_engine(settings.DATABASE_URL)
        with engine.connect() as conn:
            result = conn.execute("SELECT 1")
            result.fetchone()

        print("   ✓ Databaskoppling fungerar")
        return True
    except Exception as e:
        print(f"   ✗ Databaskoppling misslyckades: {e}")
        return False

def test_directories():
    """Testa att nödvändiga kataloger finns"""
    print("\n4. Testar projektstruktur...")

    base_path = Path(__file__).parent.parent
    required_dirs = [
        "backend/app/api",
        "backend/app/core",
        "backend/app/models",
        "backend/app/services",
        "database",
        "docs",
        "data"
    ]

    all_exist = True
    for dir_path in required_dirs:
        full_path = base_path / dir_path
        if full_path.exists():
            print(f"   ✓ {dir_path}")
        else:
            print(f"   ✗ {dir_path} saknas")
            all_exist = False

    return all_exist

def main():
    """Huvudfunktion"""
    print("="*60)
    print("INSTALLATION VERIFICATION - REMISSANALYS")
    print("="*60)

    tests = [
        test_imports,
        test_config,
        test_database,
        test_directories
    ]

    results = []
    for test in tests:
        try:
            results.append(test())
        except Exception as e:
            print(f"\n✗ Test kraschade: {e}")
            results.append(False)

    print("\n" + "="*60)
    print("SAMMANFATTNING")
    print("="*60)

    if all(results):
        print("\n✓ Alla tester godkända! Systemet är redo att användas.")
        print("\nNästa steg:")
        print("  cd backend")
        print("  uvicorn app.main:app --reload")
        print("\nSedan besök: http://localhost:8000/docs")
        return 0
    else:
        print("\n✗ Vissa tester misslyckades. Se ovan för detaljer.")
        print("\nSe docs/INSTALLATION.md för installationsinstruktioner.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
