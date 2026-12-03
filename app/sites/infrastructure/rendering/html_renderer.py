import html
import json
from typing import Optional

from app.config import DEFAULT_PUBLIC_API_URL
from app.sites.domain.entities import Site, SiteSection
from app.sites.domain.template_catalog import get_template
from app.sites.infrastructure.rendering.html_safety import bounded_int, safe_hex_color, safe_href


def render_media_html(media_url: str, media_type: str) -> str:
    raw_url = (media_url or "").strip()
    if not raw_url or media_type == "none":
        return ""
    safe_url = html.escape(raw_url)
    if media_type == "video":
        if "youtube.com/watch?v=" in raw_url or "youtu.be/" in raw_url:
            vid = raw_url.split("v=")[-1].split("&")[0] if "v=" in raw_url else raw_url.split("/")[-1].split("?")[0]
            return f'<div class="media-box"><iframe src="https://www.youtube.com/embed/{html.escape(vid)}" title="Video del sitio" allowfullscreen></iframe></div>'
        return f'<div class="media-box"><video controls src="{safe_url}"></video></div>'
    return f'<div class="media-box"><img src="{safe_url}" alt="Multimedia del sitio estatico" /></div>'


def render_site_html(
    site: Site,
    api_base_url: Optional[str] = None,
    track_activity: bool = True,
    default_api_url: str = DEFAULT_PUBLIC_API_URL,
) -> str:
    template = get_template(site.template_key)
    defaults = template["defaults"]
    layout = template["layout"]
    site_id = site.id
    brand_name = html.escape(site.name or defaults["name"])
    title = html.escape(site.hero_title or defaults["hero_title"])
    subtitle = html.escape(site.hero_subtitle or defaults["hero_subtitle"])
    desc_text = html.escape(site.description or "")
    cta_label = html.escape(site.cta_label or defaults["cta_label"])
    cta_url = safe_href(site.cta_url or defaults["cta_url"])
    accent = safe_hex_color(site.accent_color, defaults["accent_color"])
    is_light = (site.theme_mode or defaults["theme_mode"]).lower() == "light"

    visual_settings = dict(defaults.get("theme_settings", {}))
    stored_settings = site.theme_settings
    if isinstance(stored_settings, dict):
        visual_settings.update(stored_settings)

    bg_color = safe_hex_color(
        visual_settings.get("background_color"),
        defaults["theme_settings"]["background_color"],
    )
    card_color = "#ffffff" if is_light else "#111827"
    text_color = safe_hex_color(
        visual_settings.get("text_color"),
        defaults["theme_settings"]["text_color"],
    )
    muted_color = "#475569" if is_light else "#94a3b8"
    border_color = "rgba(15, 23, 42, 0.12)" if is_light else "rgba(255, 255, 255, 0.12)"
    gradient_angle = bounded_int(visual_settings.get("gradient_angle"), 135, 0, 360)
    gradient_intensity = bounded_int(visual_settings.get("gradient_intensity"), 35, 0, 100)
    gradient_opacity = gradient_intensity / 100
    gradient_enabled = (
        not is_light
        and visual_settings.get("gradient_enabled") is True
        and gradient_intensity > 0
    )
    page_background = bg_color
    if gradient_enabled:
        page_background = (
            f"linear-gradient({gradient_angle}deg, "
            f"rgba(0, 0, 0, {gradient_opacity}), "
            f"rgba(255, 255, 255, {gradient_opacity})), {bg_color}"
        )
    card_radius = bounded_int(visual_settings.get("card_radius"), 14, 0, 32)
    button_radius = bounded_int(visual_settings.get("button_radius"), 10, 0, 32)
    density = visual_settings.get("density")
    density_values = {
        "compact": {
            "page_padding": "18px 14px 40px",
            "container_width": "900px",
            "section_gap": "12px",
            "card_padding": "16px",
            "hero_padding": "28px 24px",
        },
        "comfortable": {
            "page_padding": "28px 20px 60px",
            "container_width": "1020px",
            "section_gap": "18px",
            "card_padding": "22px",
            "hero_padding": "36px 32px",
        },
        "spacious": {
            "page_padding": "36px 26px 72px",
            "container_width": "1120px",
            "section_gap": "24px",
            "card_padding": "30px",
            "hero_padding": "48px 40px",
        },
    }
    density_style = density_values.get(density, density_values["comfortable"])
    media_block = render_media_html(site.media_url, site.media_type)

    raw_sections = site.sections or [SiteSection(**item) for item in defaults["sections"]]
    cards = []
    for section in raw_sections:
        tag = html.escape(str(section.tag or "Seccion"))
        section_title = html.escape(str(section.title or "Bloque"))
        body = html.escape(str(section.body or ""))
        cards.append(
            f'<article class="section-card"><span class="pill">{tag}</span>'
            f'<h3>{section_title}</h3><p>{body}</p></article>'
        )
    section_class = {
        "landing": "section-grid",
        "editorial": "editorial-list",
        "portfolio": "portfolio-grid",
    }[layout]
    section_heading = {
        "landing": "Beneficios y detalles",
        "editorial": "La historia",
        "portfolio": "Proyectos y servicios",
    }[layout]
    layout_styles = {
        "landing": ".section-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(240px,1fr)); gap:var(--section-gap); }",
        "editorial": ".editorial-list { display:grid; gap:var(--section-gap); max-width:820px; } .editorial-list .section-card { border-left:3px solid var(--accent); border-radius:0 var(--card-radius) var(--card-radius) 0; }",
        "portfolio": ".portfolio-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(260px,1fr)); gap:var(--section-gap); } .portfolio-grid .section-card { min-height:190px; }",
    }[layout]
    api_url = json.dumps(
        (api_base_url or default_api_url).rstrip("/")
    )
    activity_script = ""
    if track_activity and site_id is not None:
        activity_script = f"""
  <script>
    (function() {{
      const api = (window.CMS_API_URL || {api_url}).replace(/\\/$/, "");
      fetch(api + "/activity", {{
        method: "POST",
        headers: {{ "Content-Type": "application/json" }},
        body: JSON.stringify({{
          site_id: {site_id},
          event_name: "navigation_view",
          target: window.location.pathname || "/index.html",
          meta: {{ referrer: document.referrer || "direct" }}
        }})
      }}).catch(function() {{}});
    }})();
  </script>"""

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{title}</title>
  <style>
    :root {{
      --accent: {accent};
      --bg: {bg_color};
      --page-background: {page_background};
      --card: {card_color};
      --text: {text_color};
      --muted: {muted_color};
      --border: {border_color};
      --page-padding: {density_style["page_padding"]};
      --container-width: {density_style["container_width"]};
      --section-gap: {density_style["section_gap"]};
      --card-padding: {density_style["card_padding"]};
      --hero-padding: {density_style["hero_padding"]};
      --card-radius: {card_radius}px;
      --button-radius: {button_radius}px;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ font-family: 'Segoe UI', system-ui, -apple-system, sans-serif; background:var(--page-background); background-attachment:fixed; color:var(--text); line-height:1.65; padding:var(--page-padding); }}
    .container {{ max-width:var(--container-width); margin:0 auto; }}
    .container:fullscreen {{ width:100%; max-width:none; height:100vh; overflow-y:auto; padding:var(--page-padding); background:var(--page-background); }}
    .nav {{ display:flex; justify-content:space-between; align-items:center; gap:12px; padding-bottom:20px; margin-bottom:28px; border-bottom:1px solid var(--border); flex-wrap:wrap; }}
    .brand {{ font-weight:800; font-size:1.05rem; }}
    .brand span {{ color:var(--accent); }}
    .hero {{ background:var(--card); border:1px solid var(--border); border-radius:var(--card-radius); padding:var(--hero-padding); margin-bottom:32px; }}
    .template-editorial .hero {{ border-radius:0 var(--card-radius) var(--card-radius) 0; border-left:4px solid var(--accent); }}
    .template-portfolio .hero {{ background:linear-gradient(135deg,var(--card),color-mix(in srgb,var(--accent) 12%,var(--card))); }}
    .pill {{ display:inline-block; font-family:monospace; font-size:.76rem; font-weight:700; text-transform:uppercase; color:var(--accent); margin-bottom:10px; }}
    h1 {{ font-size:clamp(2rem,4.5vw,3rem); line-height:1.15; margin-bottom:14px; }}
    .lead {{ font-size:1.08rem; color:var(--muted); max-width:72ch; margin-bottom:12px; }}
    .desc {{ font-size:.95rem; color:var(--muted); max-width:72ch; margin-bottom:20px; }}
    .cta-btn {{ display:inline-block; background:var(--accent); color:#090d16; font-weight:700; text-decoration:none; padding:11px 20px; border-radius:var(--button-radius); font-size:.95rem; }}
    .fullscreen-toggle {{ border:1px solid var(--border); border-radius:var(--button-radius); padding:8px 12px; background:var(--card); color:var(--text); font:inherit; cursor:pointer; }}
    .fullscreen-toggle:hover {{ border-color:var(--accent); }}
    .media-box {{ margin-top:24px; }}
    .media-box img, .media-box video, .media-box iframe {{ width:100%; max-height:420px; object-fit:cover; border-radius:var(--card-radius); border:1px solid var(--border); }}
    .media-box iframe {{ height:350px; }}
    .sections-head {{ margin-bottom:16px; }}
    .sections-head h2 {{ font-size:1.3rem; }}
    .section-card {{ background:var(--card); border:1px solid var(--border); border-radius:var(--card-radius); padding:var(--card-padding); }}
    .section-card h3 {{ font-size:1.12rem; margin-bottom:8px; }}
    .section-card p {{ color:var(--muted); font-size:.94rem; }}
    {layout_styles}
    @media (max-width:600px) {{ .hero {{ padding:26px 20px; }} .container:fullscreen {{ padding:18px 14px 40px; }} }}
  </style>
</head>
<body>
  <div class="container template-{layout}">
    <header class="nav">
      <div class="brand">{brand_name} <span>//</span> {html.escape(template["name"])}</div>
      <span class="pill">{html.escape(site.style_label or defaults["style_label"])}</span>
      <button class="fullscreen-toggle" type="button" aria-pressed="false">Pantalla completa</button>
    </header>
    <main>
      <section class="hero">
        <span class="pill">{html.escape(template["name"])}</span>
        <h1>{title}</h1>
        <p class="lead">{subtitle}</p>
        {f'<p class="desc">{desc_text}</p>' if desc_text else ''}
        <a class="cta-btn" href="{cta_url}">{cta_label}</a>
        {media_block}
      </section>
      <section id="secciones">
        <div class="sections-head"><h2>{section_heading}</h2></div>
        <div class="{section_class}">{''.join(cards)}</div>
      </section>
    </main>
  </div>
  <script>
    (function() {{
      const root = document.querySelector(".container");
      const button = document.querySelector(".fullscreen-toggle");
      if (!root || !button) return;
      function syncFullscreenState() {{
        const active = document.fullscreenElement === root;
        button.textContent = active ? "Salir de pantalla completa" : "Pantalla completa";
        button.setAttribute("aria-pressed", String(active));
      }}
      button.addEventListener("click", async function() {{
        try {{
          if (document.fullscreenElement === root) await document.exitFullscreen();
          else await root.requestFullscreen();
        }} catch (error) {{
          console.error("No se pudo cambiar el modo de pantalla completa.", error);
        }}
      }});
      document.addEventListener("fullscreenchange", syncFullscreenState);
      document.addEventListener("keydown", function(event) {{
        if (event.key === "Escape" && document.fullscreenElement === root) {{
          document.exitFullscreen().catch(function(error) {{
            console.error("No se pudo salir de pantalla completa.", error);
          }});
        }}
      }});
      syncFullscreenState();
    }})();
  </script>
  {activity_script}
</body>
</html>"""


class HtmlSiteRenderer:
    def __init__(self, default_api_url: str = DEFAULT_PUBLIC_API_URL):
        self._default_api_url = default_api_url

    def render(self, site: Site, api_base_url: Optional[str] = None, track_activity: bool = True) -> str:
        return render_site_html(site, api_base_url, track_activity, self._default_api_url)
