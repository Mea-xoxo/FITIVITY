from django.urls import path
from . import views

urlpatterns = [
    path('',views.home,name = "home"),
    path('onboarding/',views.onboarding,name = 'onboarding'),
    path('register/',views.register,name = "register"),
    path("login/",views.login_view,name = 'login'),
    path('dashboard/',views.dashboard, name = 'dashboard'),
    path('preferences/', views.edit_preferences, name='edit_preferences'),
    path('workout/<int:activity_id>/',views.workout_session,name = 'Workout_Session'),
    path('workout/<int:activity_id>/complete/',views.complete_workout,name = "complete_workout"),
    path('logout/',views.logout_view,name = 'logout'),
    path(
        'workout_videos/<int:video_id>/frames/',
        views.frame_preview,name = "frame_preview"
         
         ),
    path(
        'workout_videos/<int:video_id>/frames/<str:filename>/',
        views.frame_image,
        name = 'frame_image'
    ),
    path(
        'workout-videos/<int:video_id>/approve/',
        views.approve_exercise,
        name = "approve_exercise"
    )
]