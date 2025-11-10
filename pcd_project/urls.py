"""
URL configuration for pcd_project project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from core import views

urlpatterns = [
    path("admin/", admin.site.urls),

    # Páginas públicas
    path('', views.index_view, name='index'),
    path('cadastro/pcd/', views.cadastro_pcd_view, name='cadastro_pcd'),
    path('cadastro/empresa/', views.cadastro_empresa_view, name='cadastro_empresa'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Dashboard
    path('dashboard/', views.dashboard_view, name='dashboard'),

    # PCD
    path('pcd/completar-perfil/', views.completar_perfil_pcd_view, name='completar_perfil_pcd'),

    # Empresa
    path('empresa/criar-vaga/', views.criar_vaga_view, name='criar_vaga'),

    # Médico
    path('medico/avaliar-pcd/<int:pcd_id>/', views.avaliar_pcd_view, name='avaliar_pcd'),
    path('medico/avaliar-vaga/<int:vaga_id>/', views.avaliar_vaga_view, name='avaliar_vaga'),
]

# Servir arquivos de media em desenvolvimento
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
