from django.contrib import admin
from django.urls import path, include
from socialmedia import settings
from userauth import views
from django.conf.urls.static import static

urlpatterns = [
    path('', views.home),
    path('signup/', views.signup),
    path('loginn/', views.login_view),
    path('logout/', views.logout_view),
    path('upload/', views.upload),
    path('like-post/<str:id>/', views.likes, name='like-post'),
    path('#<str:id>/', views.home_post),
    path('explore/', views.explore),
    path('profile/<str:username>/', views.profile, name='profile'),  # <-- URL passes username
    path('follow/<str:username>/', views.follow, name='follow'),
    path('delete/<str:id>/', views.delete),
    path('search/', views.search_results, name='search_results'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
