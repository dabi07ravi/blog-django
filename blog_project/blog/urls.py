from django.urls import path
from . import views
from rest_framework.routers import DefaultRouter
from .views import PostViewSet
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)


router = DefaultRouter()
router.register(r'posts', PostViewSet)


urlpatterns = [
    path('signup/', views.signup, name='signup'),
    path('', views.home, name='home'),
    path('post/<int:id>/', views.post_detail, name='post_detail'),
    path('create/', views.create_post, name='create_post'),
    path('update/<int:id>/', views.update_post, name='update_post'),
    path('delete/<int:id>/', views.delete_post, name='delete_post'),
    path('post/<int:id>/comment/', views.add_comment, name='add_comment'),
    path('comment/edit/<int:id>/', views.edit_comment, name='edit_comment'),
    path('comment/delete/<int:id>/', views.delete_comment, name='delete_comment'),
    path('api/posts/', views.post_list_create),
    path('api/posts/<int:id>/', views.post_detail_api),
    path('api/token/', TokenObtainPairView.as_view()),
    path('api/token/refresh/', TokenRefreshView.as_view()),
]