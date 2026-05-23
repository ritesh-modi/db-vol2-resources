-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 53, Listing 53.7 - Lakebase schema for retail session state. Created once via psql or
--
 

-- Lakebase schema for retail session state. Created once via psql or
-- the Databricks UI; UC registers it automatically.

CREATE SCHEMA retail_app;

CREATE TABLE retail_app.user_sessions (
    session_id      UUID PRIMARY KEY,
    user_id         TEXT NOT NULL,
    started_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    last_seen_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    country         TEXT,
    device          TEXT,
    UNIQUE (user_id, started_at)
);
CREATE INDEX ON retail_app.user_sessions (user_id, last_seen_at DESC);

CREATE TABLE retail_app.carts (
    cart_id         UUID PRIMARY KEY,
    session_id      UUID NOT NULL REFERENCES retail_app.user_sessions(session_id),
    items           JSONB NOT NULL DEFAULT '[]',
    total_amount    NUMERIC(12,2) NOT NULL DEFAULT 0,
    version         INT NOT NULL DEFAULT 1,
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX ON retail_app.carts (session_id);

CREATE TABLE retail_app.recently_viewed (
    session_id      UUID NOT NULL REFERENCES retail_app.user_sessions(session_id),
    product_id      TEXT NOT NULL,
    viewed_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (session_id, product_id)
);

CREATE TABLE retail_app.applied_promotions (
    cart_id         UUID NOT NULL REFERENCES retail_app.carts(cart_id),
    promo_code      TEXT NOT NULL,
    applied_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (cart_id, promo_code)
);

CREATE TABLE retail_app.assistant_messages (
    session_id      UUID NOT NULL REFERENCES retail_app.user_sessions(session_id),
    message_id      UUID PRIMARY KEY,
    role            TEXT NOT NULL,          -- 'user' | 'assistant'
    content         TEXT NOT NULL,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX ON retail_app.assistant_messages (session_id, created_at);
