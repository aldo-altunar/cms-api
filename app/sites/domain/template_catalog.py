import copy
from typing import Any, Dict, List

from app.shared.domain.errors import DomainValidationError

LEGACY_TEMPLATE_KEYS = ("", "static-site")
DEFAULT_TEMPLATE_KEY = "product-landing"
TEMPLATE_CATALOG = [
    {
        "key": "product-landing",
        "name": "Landing de producto",
        "description": "Presenta un producto o servicio con una llamada a la acción y tarjetas de beneficios.",
        "layout": "landing",
        "defaults": {
            "name": "Nuevo sitio de producto",
            "blog_key": "product-landing",
            "style_label": "Landing Moderna",
            "description": "Una página clara para presentar un producto, servicio o proyecto.",
            "status": "active",
            "hero_title": "Una propuesta clara para tus clientes",
            "hero_subtitle": "Explica el valor principal de tu producto en una frase.",
            "cta_label": "Conocer beneficios",
            "cta_url": "#secciones",
            "theme_mode": "dark",
            "accent_color": "#a3e635",
            "theme_settings": {
                "background_color": "#090d16",
                "text_color": "#f8fafc",
                "gradient_enabled": False,
                "gradient_angle": 135,
                "gradient_intensity": 35,
                "card_radius": 14,
                "button_radius": 10,
                "density": "comfortable",
            },
            "media_url": "",
            "media_type": "none",
            "sections": [
                {"tag": "Beneficio", "title": "Una ventaja principal", "body": "Describe el beneficio más importante de tu propuesta."},
                {"tag": "Servicio", "title": "Cómo funciona", "body": "Resume qué obtiene el usuario y cómo puede comenzar."},
                {"tag": "Contacto", "title": "Siguiente paso", "body": "Invita a conocer más o ponerse en contacto."},
            ],
            "custom_html": "",
        },
    },
    {
        "key": "editorial-microsite",
        "name": "Micrositio editorial",
        "description": "Estructura de lectura para una historia, evento, iniciativa o contenido informativo.",
        "layout": "editorial",
        "defaults": {
            "name": "Nuevo micrositio editorial",
            "blog_key": "editorial-microsite",
            "style_label": "Editorial Claro",
            "description": "Un espacio editorial independiente y organizado por secciones.",
            "status": "active",
            "hero_title": "Una historia que merece ser contada",
            "hero_subtitle": "Introduce el tema y orienta a tus lectores.",
            "cta_label": "Leer la historia",
            "cta_url": "#secciones",
            "theme_mode": "light",
            "accent_color": "#2563eb",
            "theme_settings": {
                "background_color": "#f8fafc",
                "text_color": "#0f172a",
                "gradient_enabled": False,
                "gradient_angle": 135,
                "gradient_intensity": 20,
                "card_radius": 8,
                "button_radius": 8,
                "density": "comfortable",
            },
            "media_url": "",
            "media_type": "none",
            "sections": [
                {"tag": "Contexto", "title": "El punto de partida", "body": "Presenta los antecedentes y por qué importa este tema."},
                {"tag": "Desarrollo", "title": "Ideas principales", "body": "Organiza aqui la información central de la historia."},
                {"tag": "Cierre", "title": "Qué sigue", "body": "Comparte conclusiones, recursos o próximos pasos."},
            ],
            "custom_html": "",
        },
    },
    {
        "key": "portfolio-projects",
        "name": "Portafolio de proyectos",
        "description": "Portada personal con una cuadrícula visual de proyectos, servicios o casos de estudio.",
        "layout": "portfolio",
        "defaults": {
            "name": "Nuevo portafolio",
            "blog_key": "portfolio-projects",
            "style_label": "Portafolio",
            "description": "Muestra proyectos seleccionados y explica brevemente cada resultado.",
            "status": "active",
            "hero_title": "Proyectos seleccionados",
            "hero_subtitle": "Una selección de trabajos, ideas y soluciones.",
            "cta_label": "Explorar proyectos",
            "cta_url": "#secciones",
            "theme_mode": "dark",
            "accent_color": "#38bdf8",
            "theme_settings": {
                "background_color": "#090d16",
                "text_color": "#f8fafc",
                "gradient_enabled": True,
                "gradient_angle": 135,
                "gradient_intensity": 32,
                "card_radius": 18,
                "button_radius": 12,
                "density": "spacious",
            },
            "media_url": "",
            "media_type": "none",
            "sections": [
                {"tag": "Proyecto 01", "title": "Nombre del proyecto", "body": "Describe el reto, tu contribución y el resultado."},
                {"tag": "Proyecto 02", "title": "Otro caso de estudio", "body": "Resume el enfoque y el impacto de este trabajo."},
                {"tag": "Servicio", "title": "En qué puedo ayudar", "body": "Explica cómo puedes colaborar en nuevos proyectos."},
            ],
            "custom_html": "",
        },
    },
]


class UnknownTemplateError(DomainValidationError):
    def __init__(self, template_key: str):
        super().__init__(f"Plantilla estatica desconocida: {template_key}")
        self.template_key = template_key


def list_templates() -> List[Dict[str, Any]]:
    return copy.deepcopy(TEMPLATE_CATALOG)


def get_template(template_key: str) -> Dict[str, Any]:
    key = DEFAULT_TEMPLATE_KEY if template_key in LEGACY_TEMPLATE_KEYS else template_key
    for template in TEMPLATE_CATALOG:
        if template["key"] == key:
            return template
    raise UnknownTemplateError(template_key)
