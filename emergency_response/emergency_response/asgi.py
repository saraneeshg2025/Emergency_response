import os
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
import emergency_app.routing

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'emergency_response.settings')

application = ProtocolTypeRouter({
    'http': get_asgi_application(),
    'websocket': AuthMiddlewareStack(
        URLRouter(
            emergency_app.routing.websocket_urlpatterns
        )
    ),
})
