from django.urls import path
from .views import CustomLoginView, CustomLogoutView, UploadView

urlpatterns = [
    path('', CustomLoginView.as_view(), name='login'),
    path('logout/', CustomLogoutView.as_view(), name='logout'),
    path('upload/', UploadView.as_view(), name='upload'),
]