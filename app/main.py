from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
from fastapi_pagination import add_pagination
from app.auth.controllers import router as auth_router
from app.companies.controllers import company_controller
from app.roles.controllers import role_controller
from app.social_networks.controllers import social_network_controller
from app.cards.controllers import card_controller
from app.apps.controllers import app_controller
from app.repositories.controllers import repository_controller
from app.domains.controllers import domain_controller
from app.cases.controllers import case_controller
from app.users.controllers import user_controller
from app.social_media.controllers import social_media_controller
from app.phishing.controllers import phishing_controller
from app.compromised_cards.controllers import compromised_card_controller
from app.compromised_credentials_internal.controllers import compromised_credentials_internal_controller
from app.compromised_credentials_external.controllers import compromised_credentials_external_controller
from app.exposed_repositories_findings.controllers import exposed_repositories_controller
from app.suspicious_apps_findings.controllers import suspicious_app_controller
from app.brands.controllers import brand_controller

tags_metadata = [
	{"name": "auth", "description": "Autenticación: login, rutas protegidas y tokens."},
	{"name": "companies", "description": "Gestión de compañías."},
	{"name": "roles", "description": "Listado y detalle de roles."},
	{"name": "social-networks", "description": "Redes sociales asociadas a compañías."},
	{"name": "cards", "description": "Tarjetas asociadas a compañías con búsqueda y paginación."},
	{"name": "apps", "description": "Aplicaciones móviles/paquetes por compañía."},
	{"name": "repositories", "description": "Repositorios por compañía."},
	{"name": "domains", "description": "Dominios por compañía."},
	{"name": "users", "description": "Usuarios por compañía."},
	{"name": "cases", "description": "Casos por compañía."},
	{"name": "social-medias", "description": "Medios sociales por compañía."},
	{"name": "phishings", "description": "Detecciones de phishing por compañía."},
]

app = FastAPI(
	title="Forxite API",
	description="API de Forxite para autenticación y recursos por compañía (assets). Incluye paginación con fastapi-pagination.",
	version="0.1.0",
	contact={"name": "Forxite", "url": "https://forxite.com"},
	license_info={"name": "Proprietary"},
	openapi_tags=tags_metadata,
	docs_url="/docs",
	redoc_url="/redoc",
	openapi_url="/openapi.json",
)

# CORS configuration: only allow specific frontends
allowed_origins_env = os.getenv("ALLOWED_ORIGINS", "http://localhost:4200,https://forxite-app.web.app")
allowed_origins = [o.strip() for o in allowed_origins_env.split(",") if o.strip()]

app.add_middleware(
	CORSMiddleware,
	allow_origins=allowed_origins,
	allow_credentials=True,
	allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
	allow_headers=["Authorization", "Content-Type", "Accept"],
	expose_headers=["Authorization"],
)

app.include_router(auth_router, prefix="/api/auth", tags=["auth"])
app.include_router(company_controller.router, prefix="/api", tags=["companies"])
app.include_router(role_controller.router, prefix="/api", tags=["roles"])
app.include_router(social_network_controller.router, prefix="/api/assets", tags=["social-networks"])
app.include_router(card_controller.router, prefix="/api/assets", tags=["cards"])
app.include_router(app_controller.router, prefix="/api/assets", tags=["apps"])
app.include_router(repository_controller.router, prefix="/api/assets", tags=["repositories"])
app.include_router(domain_controller.router, prefix="/api/assets", tags=["domains"])
app.include_router(brand_controller.router, prefix="/api/assets", tags=["brands"])
app.include_router(user_controller.router, prefix="/api", tags=["users"])
app.include_router(case_controller.router, prefix="/api", tags=["cases"])
app.include_router(social_media_controller.router, prefix="/api/findings", tags=["social-medias"])
app.include_router(phishing_controller.router, prefix="/api/findings", tags=["phishings"])
app.include_router(compromised_card_controller.router, prefix="/api/findings", tags=["compromised-cards"])
app.include_router(compromised_credentials_internal_controller.router, prefix="/api/findings", tags=["compromised-credentials-internal"])
app.include_router(compromised_credentials_external_controller.router, prefix="/api/findings", tags=["compromised-credentials-external"])
app.include_router(exposed_repositories_controller.router, prefix="/api/findings", tags=["exposed-repositories-findings"])
app.include_router(suspicious_app_controller.router, prefix="/api/findings", tags=["suspicious-app-findings"])

# Enable global pagination support
add_pagination(app)