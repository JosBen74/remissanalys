-- Migration: Lägg till verksamhetsområden och strategiska prioriteringar
-- Version: 002
-- Datum: 2025-11-30

-- Skapa tabell för verksamhetsområden
CREATE TABLE IF NOT EXISTS verksamhetsområde (
    id SERIAL PRIMARY KEY,
    namn VARCHAR(200) UNIQUE NOT NULL,
    beskrivning TEXT,
    kärnuppgifter JSONB,
    nyckelord JSONB,
    nyckelord_vikt JSONB,
    prioritet VARCHAR(20) CHECK (prioritet IN ('Hög', 'Medelhög', 'Låg')),
    aktiv BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Skapa tabell för strategiska prioriteringar
CREATE TABLE IF NOT EXISTS strategisk_prioritering (
    id SERIAL PRIMARY KEY,
    namn VARCHAR(100) UNIQUE NOT NULL,
    beskrivning TEXT,
    fokusområden JSONB,
    konkreta_insatser JSONB,
    aktiv BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Skapa kopplingstabeller
CREATE TABLE IF NOT EXISTS yttrande_verksamhetsområde (
    id SERIAL PRIMARY KEY,
    yttrande_id INTEGER REFERENCES remissyttrande(id) ON DELETE CASCADE,
    verksamhetsområde_id INTEGER REFERENCES verksamhetsområde(id),
    relevans VARCHAR(20) CHECK (relevans IN ('Hög', 'Medelhög', 'Låg')),
    nyckelordsmatchning_score INTEGER,
    automatisk_identifiering BOOLEAN DEFAULT TRUE,
    kommentar TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(yttrande_id, verksamhetsområde_id)
);

CREATE TABLE IF NOT EXISTS yttrande_prioritering (
    id SERIAL PRIMARY KEY,
    yttrande_id INTEGER REFERENCES remissyttrande(id) ON DELETE CASCADE,
    prioritering_id INTEGER REFERENCES strategisk_prioritering(id),
    relevans VARCHAR(20) CHECK (relevans IN ('Hög', 'Medel', 'Låg')),
    textbelägg TEXT,
    kommentar TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(yttrande_id, prioritering_id)
);

CREATE TABLE IF NOT EXISTS perspektiv_verksamhetsområde (
    id SERIAL PRIMARY KEY,
    perspektiv_id INTEGER REFERENCES perspektiv_katalog(id),
    verksamhetsområde_id INTEGER REFERENCES verksamhetsområde(id),
    relevans VARCHAR(20) CHECK (relevans IN ('Alltid', 'Ofta', 'Ibland', 'Sällan')),
    kommentar TEXT,
    UNIQUE(perspektiv_id, verksamhetsområde_id)
);

-- Skapa index för prestanda
CREATE INDEX IF NOT EXISTS idx_yttrande_verksamhetsområde_yttrande ON yttrande_verksamhetsområde(yttrande_id);
CREATE INDEX IF NOT EXISTS idx_yttrande_verksamhetsområde_område ON yttrande_verksamhetsområde(verksamhetsområde_id);
CREATE INDEX IF NOT EXISTS idx_yttrande_prioritering_yttrande ON yttrande_prioritering(yttrande_id);
CREATE INDEX IF NOT EXISTS idx_yttrande_prioritering_prio ON yttrande_prioritering(prioritering_id);
CREATE INDEX IF NOT EXISTS idx_perspektiv_verksamhetsområde_persp ON perspektiv_verksamhetsområde(perspektiv_id);
CREATE INDEX IF NOT EXISTS idx_perspektiv_verksamhetsområde_område ON perspektiv_verksamhetsområde(verksamhetsområde_id);

-- Trigger för updated_at på verksamhetsområde
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER update_verksamhetsområde_updated_at
    BEFORE UPDATE ON verksamhetsområde
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Kommentarer
COMMENT ON TABLE verksamhetsområde IS 'Länsstyrelsens 10 verksamhetsområden enligt kunskapsunderlag från Årsredovisning 2024';
COMMENT ON TABLE strategisk_prioritering IS 'Länsstyrelsens tre strategiska prioriteringar: Grön omställning, Civilt försvar, Demokrati';
COMMENT ON TABLE yttrande_verksamhetsområde IS 'Koppling mellan remissyttranden och relevanta verksamhetsområden';
COMMENT ON TABLE yttrande_prioritering IS 'Koppling mellan remissyttranden och strategiska prioriteringar';
COMMENT ON TABLE perspektiv_verksamhetsområde IS 'Definierar vilka perspektiv som är relevanta för vilka verksamhetsområden';
