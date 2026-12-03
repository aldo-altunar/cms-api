CREATE TABLE IF NOT EXISTS posts (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    status VARCHAR(32) NOT NULL DEFAULT 'published',
    category VARCHAR(120) NOT NULL DEFAULT 'Ingenieria & UX',
    tags JSON NOT NULL DEFAULT '[]',
    author VARCHAR(120) NOT NULL DEFAULT 'Aldo Cruz Altunar',
    excerpt TEXT NOT NULL,
    content TEXT NOT NULL,
    blocks JSON NOT NULL DEFAULT '[]',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS site_templates (
    id SERIAL PRIMARY KEY,
    name VARCHAR(160) NOT NULL,
    blog_key VARCHAR(80) NOT NULL DEFAULT 'product-landing',
    style_label VARCHAR(120) NOT NULL DEFAULT 'Landing Moderna',
    description TEXT NOT NULL DEFAULT '',
    status VARCHAR(32) NOT NULL DEFAULT 'active',
    hero_title VARCHAR(255) NOT NULL DEFAULT 'Proyecto Estatico',
    hero_subtitle TEXT NOT NULL DEFAULT 'Sitio estatico independiente creado desde el CMS.',
    cta_label VARCHAR(100) NOT NULL DEFAULT 'Explorar mas',
    cta_url VARCHAR(255) NOT NULL DEFAULT '#secciones',
    theme_mode VARCHAR(24) NOT NULL DEFAULT 'dark',
    accent_color VARCHAR(32) NOT NULL DEFAULT '#a3e635',
    theme_settings JSON NOT NULL DEFAULT '{}',
    media_url TEXT NOT NULL DEFAULT '',
    media_type VARCHAR(24) NOT NULL DEFAULT 'none',
    sections JSON NOT NULL DEFAULT '[]',
    custom_html TEXT NOT NULL DEFAULT '',
    generated_html TEXT NOT NULL DEFAULT '',
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS activity_logs (
    id SERIAL PRIMARY KEY,
    site_id INTEGER,
    event_name VARCHAR(120) NOT NULL DEFAULT 'navigation_view',
    target VARCHAR(255) NOT NULL DEFAULT '/',
    meta JSON NOT NULL DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS cms_settings (
    key VARCHAR(80) PRIMARY KEY,
    value JSON NOT NULL
);
