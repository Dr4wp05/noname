# Inacap-SGIT/backend_proyect/urls.py

from django.contrib import admin
from django.urls import path, include  # <-- 1. Añade 'include' aquí

from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # --- 2. Esta es la línea que debes AÑADIR ---
    # Le dice a Django: "Cualquier URL que empiece con 'api/v1/',
    # envíasela al archivo 'urls.py' de nuestra 'backend_app'".
    path('api/v1/', include('backend_app.urls')),
    # Endpoint para que Vue haga "login" (enviar user/pass y recibir tokens)
    path('api/v1/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    
    # Endpoint para "refrescar" un token que está por expirar
    path('api/v1/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]