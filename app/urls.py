
from django.urls import path,include
from app.views import company_Views
from rest_framework import routers
router=routers.DefaultRouter()
router.register(r'company',company_Views)

urlpatterns = [
      path("",include(router.urls))  

]
