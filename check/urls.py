"""
URL configuration for check project.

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
from app import views
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static



urlpatterns = [
    path('admin/', admin.site.urls),
    path('add/', views.add_purchase, name='add_purchase'),
    path('list/', views.purchase_list, name='purchase_list'),
    path("sell-add/", views.add_sell, name="add_sell"),
    path("sell/list/", views.sell_list, name="sell_list"),
    path("sell/<int:id>/", views.sell_detail, name="sell_detail"),
    path("search/", views.global_search, name="global_search"),
    path('', views.home, name='home'),          # Home search page
    # path("add/", views.add_purchase, name="add_purchase"),
    # path('add-update/', views.update_purchase_create, name='update_purchase_create'),
    path('update/', views.update_purchase_create, name='update_purchase'),
    path('update-purchase/list/', views.update_purchase_list, name='update_purchase_list'),





]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

