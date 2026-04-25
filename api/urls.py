from django.urls import path
from api.views import IndexView, RouteView, CitySuggestView

urlpatterns = [
    path('', IndexView.as_view(), name='index'),
    path('api/route/', RouteView.as_view(), name='route'),
    path('api/cities/', CitySuggestView.as_view(), name='cities'),
]
