-- ============================================
-- CAPABILITY INDEX SCHEMA
-- SQLite + sqlite-vss for vector search
-- ============================================

-- Enable foreign keys
PRAGMA foreign_keys = ON;

-- ============================================
-- CORE TABLES
-- ============================================

-- Main repo table
CREATE TABLE IF NOT EXISTS repos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    -- GitHub identifiers
    github_id INTEGER UNIQUE,
    full_name TEXT NOT NULL UNIQUE,
    owner TEXT NOT NULL,
    name TEXT NOT NULL,

    -- Metadata
    description TEXT,
    url TEXT NOT NULL,
    homepage_url TEXT,
    language TEXT,
    license TEXT,

    -- Quality signals
    stars INTEGER DEFAULT 0,
    forks INTEGER DEFAULT 0,
    open_issues INTEGER DEFAULT 0,
    last_commit_at DATETIME,
    created_at DATETIME,

    -- Our metadata
    indexed_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    index_version INTEGER DEFAULT 1,
    extraction_status TEXT DEFAULT 'pending',

    -- LLM-generated summary
    summary TEXT,

    UNIQUE(owner, name)
);

CREATE INDEX IF NOT EXISTS idx_repos_language ON repos(language);
CREATE INDEX IF NOT EXISTS idx_repos_stars ON repos(stars DESC);
CREATE INDEX IF NOT EXISTS idx_repos_extraction_status ON repos(extraction_status);

-- ============================================
-- TAXONOMY TABLES
-- ============================================

-- Technical domain taxonomy (hierarchical)
CREATE TABLE IF NOT EXISTS technical_domains (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    slug TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    parent_slug TEXT,
    depth INTEGER NOT NULL DEFAULT 0,
    description TEXT,

    FOREIGN KEY (parent_slug) REFERENCES technical_domains(slug)
);

CREATE INDEX IF NOT EXISTS idx_technical_parent ON technical_domains(parent_slug);

-- Vertical domain taxonomy (hierarchical)
CREATE TABLE IF NOT EXISTS vertical_domains (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    slug TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    parent_slug TEXT,
    depth INTEGER NOT NULL DEFAULT 0,
    description TEXT,

    FOREIGN KEY (parent_slug) REFERENCES vertical_domains(slug)
);

CREATE INDEX IF NOT EXISTS idx_vertical_parent ON vertical_domains(parent_slug);

-- ============================================
-- REPO <-> DOMAIN MAPPINGS
-- ============================================

-- Repos to technical domains (many-to-many)
CREATE TABLE IF NOT EXISTS repo_technical_tags (
    repo_id INTEGER NOT NULL,
    domain_slug TEXT NOT NULL,
    confidence REAL DEFAULT 1.0,
    source TEXT DEFAULT 'auto',

    PRIMARY KEY (repo_id, domain_slug),
    FOREIGN KEY (repo_id) REFERENCES repos(id) ON DELETE CASCADE,
    FOREIGN KEY (domain_slug) REFERENCES technical_domains(slug)
);

CREATE INDEX IF NOT EXISTS idx_repo_tech_domain ON repo_technical_tags(domain_slug);

-- Repos to vertical domains (many-to-many)
CREATE TABLE IF NOT EXISTS repo_vertical_tags (
    repo_id INTEGER NOT NULL,
    domain_slug TEXT NOT NULL,
    confidence REAL DEFAULT 1.0,
    source TEXT DEFAULT 'auto',

    PRIMARY KEY (repo_id, domain_slug),
    FOREIGN KEY (repo_id) REFERENCES repos(id) ON DELETE CASCADE,
    FOREIGN KEY (domain_slug) REFERENCES vertical_domains(slug)
);

CREATE INDEX IF NOT EXISTS idx_repo_vert_domain ON repo_vertical_tags(domain_slug);

-- ============================================
-- SEMANTIC CAPABILITIES
-- ============================================

-- Capabilities extracted by LLM
CREATE TABLE IF NOT EXISTS capabilities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    slug TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    description TEXT,
    canonical_id INTEGER,

    FOREIGN KEY (canonical_id) REFERENCES capabilities(id)
);

-- Repos to capabilities (many-to-many)
CREATE TABLE IF NOT EXISTS repo_capabilities (
    repo_id INTEGER NOT NULL,
    capability_id INTEGER NOT NULL,
    confidence REAL DEFAULT 1.0,

    PRIMARY KEY (repo_id, capability_id),
    FOREIGN KEY (repo_id) REFERENCES repos(id) ON DELETE CASCADE,
    FOREIGN KEY (capability_id) REFERENCES capabilities(id)
);

CREATE INDEX IF NOT EXISTS idx_repo_cap ON repo_capabilities(capability_id);

-- ============================================
-- INTERFACES
-- ============================================

-- Input/output interfaces for repos
CREATE TABLE IF NOT EXISTS repo_interfaces (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    repo_id INTEGER NOT NULL,

    interface_type TEXT NOT NULL,
    cli_command TEXT,
    primary_class TEXT,
    language TEXT,
    inputs TEXT,      -- JSON array
    outputs TEXT,     -- JSON array
    integrates_with TEXT,  -- JSON array

    FOREIGN KEY (repo_id) REFERENCES repos(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_interface_repo ON repo_interfaces(repo_id);
CREATE INDEX IF NOT EXISTS idx_interface_type ON repo_interfaces(interface_type);

-- ============================================
-- INDEXING METADATA
-- ============================================

-- Track bootstrap/crawl sources
CREATE TABLE IF NOT EXISTS index_sources (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_type TEXT NOT NULL,
    source_url TEXT,
    domain_slug TEXT,
    last_crawled_at DATETIME,
    repos_found INTEGER DEFAULT 0,
    status TEXT DEFAULT 'pending'
);

-- Track indexing jobs
CREATE TABLE IF NOT EXISTS index_jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    repo_id INTEGER NOT NULL,
    job_type TEXT NOT NULL,
    status TEXT DEFAULT 'pending',
    started_at DATETIME,
    completed_at DATETIME,
    error_message TEXT,

    FOREIGN KEY (repo_id) REFERENCES repos(id) ON DELETE CASCADE
);

-- ============================================
-- VIEWS
-- ============================================

-- Full repo view with tags
CREATE VIEW IF NOT EXISTS v_repos_full AS
SELECT
    r.*,
    GROUP_CONCAT(DISTINCT rt.domain_slug) AS technical_domains,
    GROUP_CONCAT(DISTINCT rv.domain_slug) AS vertical_domains
FROM repos r
LEFT JOIN repo_technical_tags rt ON r.id = rt.repo_id
LEFT JOIN repo_vertical_tags rv ON r.id = rv.repo_id
GROUP BY r.id;

-- Domain intersection view (for Concept A)
CREATE VIEW IF NOT EXISTS v_domain_intersections AS
SELECT
    t.domain_slug AS technical_domain,
    v.domain_slug AS vertical_domain,
    COUNT(DISTINCT t.repo_id) AS repo_count
FROM repo_technical_tags t
JOIN repo_vertical_tags v ON t.repo_id = v.repo_id
GROUP BY t.domain_slug, v.domain_slug
HAVING repo_count > 0;

-- ============================================
-- VECTOR TABLES (sqlite-vss)
-- Note: These require sqlite-vss extension loaded
-- Commented out for initial setup without vss
-- ============================================

-- CREATE VIRTUAL TABLE IF NOT EXISTS repo_embeddings USING vss0(
--     embedding(1536)
-- );

-- CREATE TABLE IF NOT EXISTS repo_embedding_map (
--     vss_rowid INTEGER PRIMARY KEY,
--     repo_id INTEGER NOT NULL UNIQUE,
--     model TEXT DEFAULT 'text-embedding-ada-002',
--     created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
--     FOREIGN KEY (repo_id) REFERENCES repos(id) ON DELETE CASCADE
-- );

-- CREATE VIRTUAL TABLE IF NOT EXISTS capability_embeddings USING vss0(
--     embedding(1536)
-- );

-- CREATE TABLE IF NOT EXISTS capability_embedding_map (
--     vss_rowid INTEGER PRIMARY KEY,
--     capability_id INTEGER NOT NULL UNIQUE,
--     model TEXT DEFAULT 'text-embedding-ada-002',
--     created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
--     FOREIGN KEY (capability_id) REFERENCES capabilities(id) ON DELETE CASCADE
-- );
