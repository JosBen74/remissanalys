"""
SQLAlchemy modeller
Mappning till PostgreSQL-databas
"""

from sqlalchemy import (
    Column, Integer, String, Text, Date, DateTime, Boolean,
    ForeignKey, CheckConstraint, func, TIMESTAMP
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()


class SOUUtredning(Base):
    """SOU-utredningar"""
    __tablename__ = "sou_utredning"

    id = Column(Integer, primary_key=True)
    sou_nummer = Column(String(50), unique=True, nullable=False)
    titel = Column(Text, nullable=False)
    utredningsår = Column(Integer)
    departement = Column(String(100))
    ämnesområde = Column(String(100))
    created_at = Column(TIMESTAMP, server_default=func.current_timestamp())
    updated_at = Column(TIMESTAMP, server_default=func.current_timestamp(), onupdate=func.current_timestamp())

    # Relationer
    remissyttranden = relationship("Remissyttrande", back_populates="sou_utredning", cascade="all, delete-orphan")


class Remissyttrande(Base):
    """Länsstyrelsens remissyttranden"""
    __tablename__ = "remissyttrande"

    id = Column(Integer, primary_key=True)
    sou_id = Column(Integer, ForeignKey("sou_utredning.id", ondelete="CASCADE"))
    diarienummer = Column(String(50), unique=True, nullable=False)
    yttrande_datum = Column(Date)
    handläggare = Column(String(100))
    råtext_sökväg = Column(String(500))
    extraherad_text = Column(Text)
    pdf_hash = Column(String(64))
    version = Column(Integer, default=1)
    created_at = Column(TIMESTAMP, server_default=func.current_timestamp())
    updated_at = Column(TIMESTAMP, server_default=func.current_timestamp(), onupdate=func.current_timestamp())

    # Relationer
    sou_utredning = relationship("SOUUtredning", back_populates="remissyttranden")
    perspektiv_analyser = relationship("PerspektivAnalys", back_populates="remissyttrande", cascade="all, delete-orphan")
    bilagor = relationship("Bilaga", back_populates="remissyttrande", cascade="all, delete-orphan")
    guldstandard = relationship("Guldstandard", back_populates="remissyttrande", cascade="all, delete-orphan")


class PerspektivKatalog(Base):
    """Katalog över perspektiv som ska analyseras"""
    __tablename__ = "perspektiv_katalog"

    id = Column(Integer, primary_key=True)
    perspektiv_namn = Column(String(100), nullable=False)
    kategori = Column(String(50), CheckConstraint("kategori IN ('primär', 'sekundär')"))
    beskrivning = Column(Text)
    indikatorer = Column(JSONB)
    version = Column(String(10))
    aktiv_från = Column(Date)
    aktiv_till = Column(Date)
    created_at = Column(TIMESTAMP, server_default=func.current_timestamp())
    updated_at = Column(TIMESTAMP, server_default=func.current_timestamp(), onupdate=func.current_timestamp())

    # Relationer
    analyser = relationship("PerspektivAnalys", back_populates="perspektiv")
    guldstandard = relationship("Guldstandard", back_populates="perspektiv")


class PerspektivAnalys(Base):
    """LLM-genererade perspektivanalyser"""
    __tablename__ = "perspektiv_analys"

    id = Column(Integer, primary_key=True)
    yttrande_id = Column(Integer, ForeignKey("remissyttrande.id", ondelete="CASCADE"))
    perspektiv_id = Column(Integer, ForeignKey("perspektiv_katalog.id"))
    närvaro = Column(String(20), CheckConstraint("närvaro IN ('Explicit', 'Implicit', 'Frånvarande')"))
    konfidens = Column(String(20), CheckConstraint("konfidens IN ('Hög', 'Medel', 'Låg')"))
    textbelägg = Column(Text)
    relevansgrad = Column(Integer, CheckConstraint("relevansgrad BETWEEN 1 AND 3"))
    analysversion = Column(String(20))
    llm_modell = Column(String(50))
    analyserad_datum = Column(TIMESTAMP, server_default=func.current_timestamp())
    validerad = Column(Boolean, default=False)
    validerad_av = Column(String(100))
    validerad_datum = Column(TIMESTAMP)

    # Relationer
    remissyttrande = relationship("Remissyttrande", back_populates="perspektiv_analyser")
    perspektiv = relationship("PerspektivKatalog", back_populates="analyser")


class Bilaga(Base):
    """Bilagor till remissyttranden"""
    __tablename__ = "bilaga"

    id = Column(Integer, primary_key=True)
    yttrande_id = Column(Integer, ForeignKey("remissyttrande.id", ondelete="CASCADE"))
    filnamn = Column(String(500))
    bilagetyp = Column(String(50))
    extraherad_text = Column(Text)
    bearbetad = Column(Boolean, default=False)
    created_at = Column(TIMESTAMP, server_default=func.current_timestamp())

    # Relationer
    remissyttrande = relationship("Remissyttrande", back_populates="bilagor")


class Analysversion(Base):
    """Versionshantering av analysprompts och LLM-modeller"""
    __tablename__ = "analysversion"

    id = Column(Integer, primary_key=True)
    version = Column(String(20), unique=True, nullable=False)
    beskrivning = Column(Text)
    prompt_version = Column(String(20))
    llm_modell = Column(String(50))
    aktiv_från = Column(Date)
    aktiv_till = Column(Date)
    created_at = Column(TIMESTAMP, server_default=func.current_timestamp())


class Guldstandard(Base):
    """Manuellt analyserade yttranden för kvalitetssäkring"""
    __tablename__ = "guldstandard"

    id = Column(Integer, primary_key=True)
    yttrande_id = Column(Integer, ForeignKey("remissyttrande.id"))
    perspektiv_id = Column(Integer, ForeignKey("perspektiv_katalog.id"))
    manuell_bedömning_närvaro = Column(String(20), CheckConstraint("manuell_bedömning_närvaro IN ('Explicit', 'Implicit', 'Frånvarande')"))
    manuell_bedömning_konfidens = Column(String(20), CheckConstraint("manuell_bedömning_konfidens IN ('Hög', 'Medel', 'Låg')"))
    manuell_bedömning_belägg = Column(Text)
    bedömare = Column(String(100))
    bedömd_datum = Column(TIMESTAMP, server_default=func.current_timestamp())
    kommentar = Column(Text)

    # Relationer
    remissyttrande = relationship("Remissyttrande", back_populates="guldstandard")
    perspektiv = relationship("PerspektivKatalog", back_populates="guldstandard")


class Verksamhetsområde(Base):
    """Länsstyrelsens verksamhetsområden enligt kunskapsunderlag"""
    __tablename__ = "verksamhetsområde"

    id = Column(Integer, primary_key=True)
    namn = Column(String(200), unique=True, nullable=False)
    beskrivning = Column(Text)
    kärnuppgifter = Column(JSONB)  # Lista med kärnuppgifter
    nyckelord = Column(JSONB)  # Nyckelord för automatisk identifiering
    nyckelord_vikt = Column(JSONB)  # Viktning av nyckelord (högprioritet: 1.0, medel: 0.7, låg: 0.3)
    prioritet = Column(String(20), CheckConstraint("prioritet IN ('Hög', 'Medelhög', 'Låg')"))
    aktiv = Column(Boolean, default=True)
    created_at = Column(TIMESTAMP, server_default=func.current_timestamp())
    updated_at = Column(TIMESTAMP, server_default=func.current_timestamp(), onupdate=func.current_timestamp())

    # Relationer
    yttrande_kopplingar = relationship("YttrandeVerksamhetsområde", back_populates="verksamhetsområde")
    perspektiv_kopplingar = relationship("PerspektivVerksamhetsområde", back_populates="verksamhetsområde")


class StrategiskPrioritering(Base):
    """Länsstyrelsens strategiska prioriteringar"""
    __tablename__ = "strategisk_prioritering"

    id = Column(Integer, primary_key=True)
    namn = Column(String(100), unique=True, nullable=False)
    beskrivning = Column(Text)
    fokusområden = Column(JSONB)  # Lista med fokusområden
    konkreta_insatser = Column(JSONB)  # Lista med konkreta insatser
    aktiv = Column(Boolean, default=True)
    created_at = Column(TIMESTAMP, server_default=func.current_timestamp())

    # Relationer
    yttrande_kopplingar = relationship("YttrandePrioritering", back_populates="prioritering")


class YttrandeVerksamhetsområde(Base):
    """Koppling mellan yttranden och verksamhetsområden"""
    __tablename__ = "yttrande_verksamhetsområde"

    id = Column(Integer, primary_key=True)
    yttrande_id = Column(Integer, ForeignKey("remissyttrande.id", ondelete="CASCADE"))
    verksamhetsområde_id = Column(Integer, ForeignKey("verksamhetsområde.id"))
    relevans = Column(String(20), CheckConstraint("relevans IN ('Hög', 'Medelhög', 'Låg')"))
    nyckelordsmatchning_score = Column(Integer)  # Poäng baserat på nyckelordsmatchning
    automatisk_identifiering = Column(Boolean, default=True)  # Om identifierat automatiskt eller manuellt
    kommentar = Column(Text)
    created_at = Column(TIMESTAMP, server_default=func.current_timestamp())

    # Relationer
    yttrande = relationship("Remissyttrande", backref="verksamhetsområde_kopplingar")
    verksamhetsområde = relationship("Verksamhetsområde", back_populates="yttrande_kopplingar")


class YttrandePrioritering(Base):
    """Koppling mellan yttranden och strategiska prioriteringar"""
    __tablename__ = "yttrande_prioritering"

    id = Column(Integer, primary_key=True)
    yttrande_id = Column(Integer, ForeignKey("remissyttrande.id", ondelete="CASCADE"))
    prioritering_id = Column(Integer, ForeignKey("strategisk_prioritering.id"))
    relevans = Column(String(20), CheckConstraint("relevans IN ('Hög', 'Medel', 'Låg')"))
    textbelägg = Column(Text)
    kommentar = Column(Text)
    created_at = Column(TIMESTAMP, server_default=func.current_timestamp())

    # Relationer
    yttrande = relationship("Remissyttrande", backref="prioritering_kopplingar")
    prioritering = relationship("StrategiskPrioritering", back_populates="yttrande_kopplingar")


class PerspektivVerksamhetsområde(Base):
    """Koppling mellan perspektiv och verksamhetsområden"""
    __tablename__ = "perspektiv_verksamhetsområde"

    id = Column(Integer, primary_key=True)
    perspektiv_id = Column(Integer, ForeignKey("perspektiv_katalog.id"))
    verksamhetsområde_id = Column(Integer, ForeignKey("verksamhetsområde.id"))
    relevans = Column(String(20), CheckConstraint("relevans IN ('Alltid', 'Ofta', 'Ibland', 'Sällan')"))
    kommentar = Column(Text)

    # Relationer
    perspektiv = relationship("PerspektivKatalog", backref="verksamhetsområde_kopplingar")
    verksamhetsområde = relationship("Verksamhetsområde", back_populates="perspektiv_kopplingar")
