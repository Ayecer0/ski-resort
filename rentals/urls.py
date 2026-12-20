from rest_framework.routers import DefaultRouter

from .views import EquipmentViewSet, RentalViewSet


router = DefaultRouter()
router.register("equipment", EquipmentViewSet)
router.register("rentals", RentalViewSet, basename="rental")

urlpatterns = router.urls