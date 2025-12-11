from django.contrib import admin
from django.urls import path
from myapp.views import chat_endpoint

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/chat', chat_endpoint), # 映射路由
]