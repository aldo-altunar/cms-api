ALTER TABLE site_templates
    ADD COLUMN IF NOT EXISTS theme_settings JSON NOT NULL DEFAULT '{}';
