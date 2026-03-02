from django.urls import path
from . import views

app_name = 'services'

urlpatterns = [
    # Services Home
    path('', views.ServicesHomeView.as_view(), name='home'),
    
    # Find Room Service - Tenant posts room requests
    path('find-room/', views.FindRoomCreateView.as_view(), name='find_room'),
    path('find-room/my-requests/', views.MyRoomRequestsView.as_view(), name='my_room_requests'),
    path('find-room/<uuid:pk>/close/', views.CloseRoomRequestView.as_view(), name='close_room_request'),
    path('find-room/<uuid:pk>/delete/', views.DeleteRoomRequestView.as_view(), name='delete_room_request'),
    
    # Room Requests - Landlords view tenant requests
    path('room-requests/', views.RoomRequestListView.as_view(), name='room_requests'),
    path('room-requests/<uuid:pk>/', views.RoomRequestDetailView.as_view(), name='room_request_detail'),
    path('room-requests/<uuid:pk>/reply/', views.RoomRequestReplyView.as_view(), name='room_request_reply'),
    

    
    # Legacy URLs for compatibility
    path('find-room/success/<uuid:pk>/', views.RoomRequestDetailView.as_view(), name='find_room_success'),
    path('find-room/my-requests-legacy/', views.MyRoomRequestsView.as_view(), name='find_room_list'),
    path('find-room/<uuid:pk>/', views.RoomRequestDetailView.as_view(), name='find_room_detail'),
]
