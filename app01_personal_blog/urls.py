from django.urls import path
from . import views

urlpatterns = [
    path('', views.send, name='send'),
    path('home/', views.home, name='home'),
    path('firstsight/', views.firstsight, name='firstsight'),
    path('conflict/', views.conflict, name='conflict'),
    path('movement/', views.movement, name='movement'),
    path('graduation/', views.graduation, name='graduation'),
    # 用户认证
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    # 个人中心
    path('user/', views.user_profile, name='user_profile'),
    path('diary/create/', views.create_diary, name='create_diary'),
    path('diary/<int:diary_id>/', views.diary_detail, name='diary_detail'),
    path('diary/<int:diary_id>/like/', views.like_diary, name='like_diary'),
    path('diary/<int:diary_id>/favorite/', views.favorite_diary, name='favorite_diary'),
    path('diary/<int:diary_id>/delete/', views.delete_diary, name='delete_diary'),
]