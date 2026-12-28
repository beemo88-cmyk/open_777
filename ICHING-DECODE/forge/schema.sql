PRAGMA foreign_keys=ON;
CREATE TABLE hexagram(hex INTEGER PRIMARY KEY CHECK(hex BETWEEN 1 AND 64),symbol TEXT NOT NULL UNIQUE,codepoint TEXT UNIQUE,unicode_name TEXT,chinese TEXT,pinyin TEXT,source_english_label TEXT,binary TEXT UNIQUE CHECK(length(binary)=6 AND binary NOT GLOB '*[^01]*'),source_od INTEGER,upper_trigram TEXT,lower_trigram TEXT,source_blob TEXT);
CREATE TABLE relation(source INTEGER REFERENCES hexagram(hex),relation TEXT,target INTEGER REFERENCES hexagram(hex),line INTEGER,PRIMARY KEY(source,relation,target),CHECK(line IS NULL OR line BETWEEN 1 AND 6));
CREATE TABLE codon(hex INTEGER PRIMARY KEY REFERENCES hexagram(hex),binary TEXT UNIQUE,experimental_rna TEXT UNIQUE,standard_code_aa TEXT,mapping_status TEXT);
CREATE TABLE taoism_bridge(category TEXT PRIMARY KEY,source_value TEXT,csv_line_end INTEGER,source_git_blob TEXT,candidate_links TEXT);
