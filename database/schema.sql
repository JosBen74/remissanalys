-- AI-analys av Remissyttranden - Databasschema
-- Länsstyrelsen Västra Götaland
-- Version: 1.0
-- Skapad: 2025-11-29

-- =============================================================================
-- TABELLER
-- =============================================================================

-- SOU-utredningar
CREATE TABLE sou_utredning (
    id SERIAL PRIMARY KEY,
    sou_nummer VARCHAR(50) UNIQUE NOT NULL,
    titel TEXT NOT NULL,
    utredningsår INTEGER,
    departement VARCHAR(100),
    ämnesområde VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

COMMENT ON TABLE sou_utredning IS 'Statliga utredningar (SOU) som remissyttranden avser';
COMMENT ON COLUMN sou_utredning.sou_nummer IS 'Format: SOU YYYY:XX';
COMMENT ON COLUMN sou_utredning.ämnesområde IS 'T.ex. Miljö, Infrastruktur, Social välfärd';

-- Remissyttranden
CREATE TABLE remissyttrande (
    id SERIAL PRIMARY KEY,
    sou_id INTEGER REFERENCES sou_utredning(id) ON DELETE CASCADE,
    diarienummer VARCHAR(50) UNIQUE NOT NULL,
    yttrande_datum DATE,
    handläggare VARCHAR(100),
    råtext_sökväg VARCHAR(500),
    extraherad_text TEXT,
    pdf_hash VARCHAR(64),
    version INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

COMMENT ON TABLE remissyttrande IS 'Länsstyrelsens yttranden på SOU-utredningar';
COMMENT ON COLUMN remissyttrande.pdf_hash IS 'SHA-256 hash för duplettkontroll';
COMMENT ON COLUMN remissyttrande.version IS 'Versionsnummer om yttrande uppdateras';

-- Perspektivkatalog
CREATE TABLE perspektiv_katalog (
    id SERIAL PRIMARY KEY,
    perspektiv_namn VARCHAR(100) NOT NULL,
    kategori VARCHAR(50) CHECK (kategori IN ('primär', 'sekundär')),
    beskrivning TEXT,
    indikatorer JSONB, -- Array med indikatorer
    version VARCHAR(10),
    aktiv_från DATE,
    aktiv_till DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

COMMENT ON TABLE perspektiv_katalog IS 'Katalog över perspektiv som ska analyseras';
COMMENT ON COLUMN perspektiv_katalog.kategori IS 'primär = alltid relevant, sekundär = kontextberoende';
COMMENT ON COLUMN perspektiv_katalog.indikatorer IS 'JSON-array med indikatorer för perspektivet';

-- Perspektivanalyser
CREATE TABLE perspektiv_analys (
    id SERIAL PRIMARY KEY,
    yttrande_id INTEGER REFERENCES remissyttrande(id) ON DELETE CASCADE,
    perspektiv_id INTEGER REFERENCES perspektiv_katalog(id),
    närvaro VARCHAR(20) CHECK (närvaro IN ('Explicit', 'Implicit', 'Frånvarande')),
    konfidens VARCHAR(20) CHECK (konfidens IN ('Hög', 'Medel', 'Låg')),
    textbelägg TEXT,
    relevansgrad INTEGER CHECK (relevansgrad BETWEEN 1 AND 3),
    analysversion VARCHAR(20),
    llm_modell VARCHAR(50),
    analyserad_datum TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    validerad BOOLEAN DEFAULT FALSE,
    validerad_av VARCHAR(100),
    validerad_datum TIMESTAMP
);

COMMENT ON TABLE perspektiv_analys IS 'LLM-genererade analyser av perspektiv i yttranden';
COMMENT ON COLUMN perspektiv_analys.närvaro IS 'Explicit/Implicit/Frånvarande';
COMMENT ON COLUMN perspektiv_analys.textbelägg IS 'Citat från yttrandet som stödjer bedömningen';
COMMENT ON COLUMN perspektiv_analys.relevansgrad IS 'Endast för frånvarande perspektiv: 1=låg, 3=hög relevans';

-- Bilagor
CREATE TABLE bilaga (
    id SERIAL PRIMARY KEY,
    yttrande_id INTEGER REFERENCES remissyttrande(id) ON DELETE CASCADE,
    filnamn VARCHAR(500),
    bilagetyp VARCHAR(50), -- 'tabell', 'statistik', 'karta', etc.
    extraherad_text TEXT,
    bearbetad BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

COMMENT ON TABLE bilaga IS 'Bilagor till remissyttranden';
COMMENT ON COLUMN bilaga.bilagetyp IS 'Klassificering av bilageinnehåll';

-- Analysversioner (för spårbarhet)
CREATE TABLE analysversion (
    id SERIAL PRIMARY KEY,
    version VARCHAR(20) UNIQUE NOT NULL,
    beskrivning TEXT,
    prompt_version VARCHAR(20),
    llm_modell VARCHAR(50),
    aktiv_från DATE,
    aktiv_till DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

COMMENT ON TABLE analysversion IS 'Versionshantering av analysprompts och LLM-modeller';

-- Guldstandard-korpus
CREATE TABLE guldstandard (
    id SERIAL PRIMARY KEY,
    yttrande_id INTEGER REFERENCES remissyttrande(id),
    perspektiv_id INTEGER REFERENCES perspektiv_katalog(id),
    manuell_bedömning_närvaro VARCHAR(20) CHECK (manuell_bedömning_närvaro IN ('Explicit', 'Implicit', 'Frånvarande')),
    manuell_bedömning_konfidens VARCHAR(20) CHECK (manuell_bedömning_konfidens IN ('Hög', 'Medel', 'Låg')),
    manuell_bedömning_belägg TEXT,
    bedömare VARCHAR(100),
    bedömd_datum TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    kommentar TEXT
);

COMMENT ON TABLE guldstandard IS 'Manuellt analyserade yttranden för kvalitetssäkring';

-- =============================================================================
-- INDEX för prestanda
-- =============================================================================

CREATE INDEX idx_yttrande_sou ON remissyttrande(sou_id);
CREATE INDEX idx_yttrande_datum ON remissyttrande(yttrande_datum);
CREATE INDEX idx_yttrande_hash ON remissyttrande(pdf_hash);

CREATE INDEX idx_analys_yttrande ON perspektiv_analys(yttrande_id);
CREATE INDEX idx_analys_perspektiv ON perspektiv_analys(perspektiv_id);
CREATE INDEX idx_analys_närvaro ON perspektiv_analys(närvaro);
CREATE INDEX idx_analys_validerad ON perspektiv_analys(validerad);

CREATE INDEX idx_perspektiv_kategori ON perspektiv_katalog(kategori);
CREATE INDEX idx_perspektiv_aktiv ON perspektiv_katalog(aktiv_från, aktiv_till);

CREATE INDEX idx_bilaga_yttrande ON bilaga(yttrande_id);

-- =============================================================================
-- TRIGGERS för uppdateringstidsstämplar
-- =============================================================================

-- Funktion för att uppdatera updated_at
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Applicera trigger på relevanta tabeller
CREATE TRIGGER update_sou_utredning_updated_at
    BEFORE UPDATE ON sou_utredning
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_remissyttrande_updated_at
    BEFORE UPDATE ON remissyttrande
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_perspektiv_katalog_updated_at
    BEFORE UPDATE ON perspektiv_katalog
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- =============================================================================
-- INITIALA DATA - Perspektivkatalog
-- =============================================================================

-- Primära perspektiv
INSERT INTO perspektiv_katalog (perspektiv_namn, kategori, beskrivning, indikatorer, version, aktiv_från) VALUES
('Regional utveckling', 'primär',
 'Bedömning av hur förslaget påverkar regional tillväxt, näringslivsutveckling, infrastruktur och utjämning av regionala skillnader inom länet.',
 '["Koppling till regionala utvecklingsplaner", "Påverkan på arbetsmarknad och kompetensförsörjning", "Infrastrukturkonsekvenser", "Demografiska effekter"]'::jsonb,
 '1.0', CURRENT_DATE),

('Juridiska aspekter', 'primär',
 'Analys av rättslig grund, kompetensfördelning mellan myndigheter, förhållande till befintlig lagstiftning och juridisk tillämpbarhet.',
 '["Författningsenlighet", "Kompetensfördelning stat-region-kommun", "Tillämpningsproblem", "Behov av kompletterande författningsändringar"]'::jsonb,
 '1.0', CURRENT_DATE),

('Civilt försvar', 'primär',
 'Bedömning av förslagets konsekvenser för samhällets krishantering, beredskap och resiliens enligt totalförsvarsperspektiv.',
 '["Påverkan på kritisk infrastruktur", "Beredskapsaspekter", "Sårbarhetsanalys", "Koppling till totalförsvaret"]'::jsonb,
 '1.0', CURRENT_DATE),

('Demokrati', 'primär',
 'Analys av påverkan på demokratiska processer, medborgerligt inflytande, transparens och rättssäkerhet.',
 '["Medborgarinflytande och delaktighet", "Transparens i beslutsprocesser", "Rättssäkerhet", "Maktfördelning"]'::jsonb,
 '1.0', CURRENT_DATE);

-- Sekundära perspektiv
INSERT INTO perspektiv_katalog (perspektiv_namn, kategori, beskrivning, indikatorer, version, aktiv_från) VALUES
('Miljöpåverkan', 'sekundär',
 'Bedömning av direkta och indirekta miljöeffekter enligt miljömålssystemet.',
 '["Klimatpåverkan", "Biologisk mångfald", "Resurshushållning", "Miljökvalitetsnormer"]'::jsonb,
 '1.0', CURRENT_DATE),

('Barnperspektiv', 'sekundär',
 'Analys enligt FN:s barnkonvention – barnets bästa som utgångspunkt.',
 '["Direkta effekter för barn", "Barnets rätt att komma till tals", "Långsiktig påverkan på barnets utveckling", "Likabehandling av barn"]'::jsonb,
 '1.0', CURRENT_DATE),

('Jämställdhet', 'sekundär',
 'Bedömning av könsperspektivet och jämställdhetseffekter.',
 '["Fördelning av resurser mellan könen", "Påverkan på makt och inflytande", "Könsstereotyper", "Intersektionalitet"]'::jsonb,
 '1.0', CURRENT_DATE),

('Integration', 'sekundär',
 'Analys av påverkan på integration, mångfald och inkludering i samhället.',
 '["Tillgänglighet för nyanlända", "Inkludering av minoritetsgrupper", "Språklig tillgänglighet", "Kulturell mångfald"]'::jsonb,
 '1.0', CURRENT_DATE),

('Kulturmiljö', 'sekundär',
 'Bedömning av konsekvenser för kulturarv, bebyggelse och historiska värden.',
 '["Påverkan på skyddade byggnader/miljöer", "Kulturhistoriska värden", "Traditionella näringar", "Immateriellt kulturarv"]'::jsonb,
 '1.0', CURRENT_DATE),

('Folkhälsa', 'sekundär',
 'Analys av hälsoeffekter på befolkningen.',
 '["Fysisk och psykisk hälsa", "Levnadsvanor", "Hälsoklyftor", "Tillgång till vård"]'::jsonb,
 '1.0', CURRENT_DATE),

('Tillgänglighet', 'sekundär',
 'Bedömning av funktionshindersperspektiv och universell utformning.',
 '["Fysisk tillgänglighet", "Digital tillgänglighet", "Kognitiv tillgänglighet", "Likvärdighet"]'::jsonb,
 '1.0', CURRENT_DATE),

('Landsbygdsutveckling', 'sekundär',
 'Analys av specifika konsekvenser för landsbygd och glesbygd.',
 '["Service och infrastruktur", "Näringslivsmöjligheter", "Befolkningsutveckling", "Digital infrastruktur"]'::jsonb,
 '1.0', CURRENT_DATE);

-- =============================================================================
-- VYER för vanliga frågor
-- =============================================================================

-- Vy: Yttranden med antal analyserade perspektiv
CREATE VIEW v_yttrande_översikt AS
SELECT
    r.id,
    r.diarienummer,
    r.yttrande_datum,
    s.sou_nummer,
    s.titel AS sou_titel,
    s.ämnesområde,
    COUNT(DISTINCT pa.perspektiv_id) AS antal_analyserade_perspektiv,
    COUNT(DISTINCT CASE WHEN pa.närvaro IN ('Explicit', 'Implicit') THEN pa.perspektiv_id END) AS antal_närvarande_perspektiv,
    MAX(pa.analyserad_datum) AS senast_analyserad
FROM remissyttrande r
LEFT JOIN sou_utredning s ON r.sou_id = s.id
LEFT JOIN perspektiv_analys pa ON r.id = pa.yttrande_id
GROUP BY r.id, r.diarienummer, r.yttrande_datum, s.sou_nummer, s.titel, s.ämnesområde;

-- Vy: Perspektivstatistik
CREATE VIEW v_perspektiv_statistik AS
SELECT
    pk.perspektiv_namn,
    pk.kategori,
    COUNT(pa.id) AS totalt_antal_analyser,
    COUNT(CASE WHEN pa.närvaro = 'Explicit' THEN 1 END) AS explicit_förekomst,
    COUNT(CASE WHEN pa.närvaro = 'Implicit' THEN 1 END) AS implicit_förekomst,
    COUNT(CASE WHEN pa.närvaro = 'Frånvarande' THEN 1 END) AS frånvarande,
    ROUND(100.0 * COUNT(CASE WHEN pa.närvaro IN ('Explicit', 'Implicit') THEN 1 END) / NULLIF(COUNT(pa.id), 0), 1) AS närvaroankel_procent
FROM perspektiv_katalog pk
LEFT JOIN perspektiv_analys pa ON pk.id = pa.perspektiv_id
GROUP BY pk.id, pk.perspektiv_namn, pk.kategori
ORDER BY pk.kategori, pk.perspektiv_namn;

-- =============================================================================
-- KOMMENTARER och DOKUMENTATION
-- =============================================================================

COMMENT ON DATABASE remissanalys IS 'AI-analys av remissyttranden - Länsstyrelsen Västra Götaland';
