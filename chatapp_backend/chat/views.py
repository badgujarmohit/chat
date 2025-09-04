from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from django.contrib.auth import login, logout
from django.db.models import Q
from django.middleware.csrf import get_token
from django.views.decorators.csrf import ensure_csrf_cookie
from .models import User, FriendRequest, Friendship, Message
from .serializers import (
    UserRegistrationSerializer, 
    UserLoginSerializer, 
    UserSerializer,
    FriendRequestSerializer,
    CreateFriendRequestSerializer,
    MessageSerializer
)

@api_view(['GET'])
@permission_classes([AllowAny])
@ensure_csrf_cookie
def get_csrf_token(request):
    return Response({'csrfToken': get_token(request)})

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def test_auth(request):
    return Response({
        'authenticated': True,
        'user': UserSerializer(request.user).data,
        'message': 'Authentication working'
    })

@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    serializer = UserRegistrationSerializer(data=request.data)
    if serializer.is_valid():
        try:
            user = serializer.save()
            return Response({
                'user': UserSerializer(user).data,
                'message': 'Registration successful'
            }, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({
                'error': 'Registration failed. Please try again.'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    # Format validation errors for better user experience
    formatted_errors = {}
    for field, errors in serializer.errors.items():
        if isinstance(errors, list):
            formatted_errors[field] = errors
        else:
            formatted_errors[field] = [str(errors)]
    
    return Response(formatted_errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([AllowAny])
@ensure_csrf_cookie
def user_login(request):
    try:
        serializer = UserLoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']
            login(request, user)
            user.is_online = True
            user.save()
            
            # Force session save
            request.session.save()
            
            return Response({
                'user': UserSerializer(user).data,
                'message': 'Login successful',
                'sessionid': request.session.session_key
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    except Exception as e:
        # Log the detailed error for debugging
        print(f"❌ Login error: {str(e)}")
        import traceback
        traceback.print_exc()
        
        return Response({
            'error': 'An error occurred during login',
            'details': str(e) if hasattr(e, '__str__') else 'Unknown error'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def user_logout(request):
    request.user.is_online = False
    request.user.save()
    logout(request)
    return Response({'message': 'Logout successful'}, status=status.HTTP_200_OK)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_user_profile(request):
    # Add session logging for debugging user switching
    print(f"🔍 Profile request: User {request.user.id} ({request.user.username}), Session: {request.session.session_key}")
    return Response(UserSerializer(request.user).data)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def send_friend_request(request):
    try:
        serializer = CreateFriendRequestSerializer(data=request.data)
        if serializer.is_valid():
            receiver_email = serializer.validated_data['receiver_email']
            
            # Handle user not found error
            try:
                receiver = User.objects.get(email=receiver_email)
            except User.DoesNotExist:
                return Response({'error': 'User with this email does not exist'}, 
                              status=status.HTTP_404_NOT_FOUND)
            
            if receiver == request.user:
                return Response({'error': 'Cannot send friend request to yourself'}, 
                              status=status.HTTP_400_BAD_REQUEST)
            
            # Check if friendship already exists
            friendship_exists = Friendship.objects.filter(
                Q(user1=request.user, user2=receiver) | 
                Q(user1=receiver, user2=request.user)
            ).exists()
            
            if friendship_exists:
                return Response({'error': 'Already friends with this user'}, 
                              status=status.HTTP_400_BAD_REQUEST)
            
            # Check if request already exists
            existing_request = FriendRequest.objects.filter(
                sender=request.user, 
                receiver=receiver,
                status='pending'
            ).first()
            
            if existing_request:
                return Response({'error': 'Friend request already sent to this user'}, 
                              status=status.HTTP_400_BAD_REQUEST)
            
            friend_request = FriendRequest.objects.create(
                sender=request.user,
                receiver=receiver
            )
            
            return Response({
                'message': f'Friend request sent to {receiver.first_name} {receiver.last_name}',
                'request': FriendRequestSerializer(friend_request).data
            }, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    except Exception as e:
        # Catch any other unexpected errors
        return Response({
            'error': 'An unexpected error occurred while sending friend request',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_friend_requests(request):
    try:
        requests = FriendRequest.objects.filter(
            receiver=request.user, 
            status='pending'
        )
        return Response(FriendRequestSerializer(requests, many=True).data)
    except Exception as e:
        return Response(
            {'error': f'Failed to retrieve friend requests: {str(e)}'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def respond_friend_request(request, request_id):
    try:
        friend_request = FriendRequest.objects.get(
            id=request_id, 
            receiver=request.user,
            status='pending'
        )
    except FriendRequest.DoesNotExist:
        return Response({'error': 'Friend request not found'}, 
                       status=status.HTTP_404_NOT_FOUND)
    
    action = request.data.get('action')
    
    if action == 'accept':
        friend_request.status = 'accepted'
        friend_request.save()
        
        # Create friendship
        Friendship.objects.create(
            user1=friend_request.sender,
            user2=friend_request.receiver
        )
        
        return Response({'message': 'Friend request accepted'})
    
    elif action == 'reject':
        friend_request.status = 'rejected'
        friend_request.save()
        return Response({'message': 'Friend request rejected'})
    
    return Response({'error': 'Invalid action'}, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_friends(request):
    friendships = Friendship.objects.filter(
        Q(user1=request.user) | Q(user2=request.user)
    )
    
    friends = []
    for friendship in friendships:
        friend = friendship.user2 if friendship.user1 == request.user else friendship.user1
        friends.append(friend)
    
    return Response(UserSerializer(friends, many=True).data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_messages(request, friend_id):
    try:
        friend = User.objects.get(id=friend_id)
    except User.DoesNotExist:
        return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
    
    # Check if they are friends (temporarily disabled for testing)
    # friendship_exists = Friendship.objects.filter(
    #     Q(user1=request.user, user2=friend) | 
    #     Q(user1=friend, user2=request.user)
    # ).exists()
    
    # if not friendship_exists:
    #     return Response({'error': 'Not friends'}, status=status.HTTP_403_FORBIDDEN)
    
    messages = Message.objects.filter(
        Q(sender=request.user, receiver=friend) |
        Q(sender=friend, receiver=request.user)
    ).order_by('timestamp')
    
    return Response(MessageSerializer(messages, many=True).data)



@api_view(['POST'])
@permission_classes([IsAuthenticated])
def send_message(request):
    receiver_id = request.data.get('receiver_id')
    message_content = request.data.get('message')
    
    if not receiver_id or not message_content:
        return Response({'error': 'receiver_id and message are required'}, 
                       status=status.HTTP_400_BAD_REQUEST)
    
    try:
        receiver = User.objects.get(id=receiver_id)
    except User.DoesNotExist:
        return Response({'error': 'Receiver not found'}, status=status.HTTP_404_NOT_FOUND)
    
    # Check if they are friends (temporarily disabled for testing)
    # friendship_exists = Friendship.objects.filter(
    #     Q(user1=request.user, user2=receiver) | 
    #     Q(user1=receiver, user2=request.user)
    # ).exists()
    # 
    # if not friendship_exists:
    #     return Response({'error': 'You can only send messages to friends'}, 
    #                    status=status.HTTP_403_FORBIDDEN)
    
    # Create the message
    message = Message.objects.create(
        sender=request.user,
        receiver=receiver,
        content=message_content.strip()
    )
    
    return Response({
        'id': message.id,
        'timestamp': message.timestamp,
        'message': 'Message sent successfully'
    }, status=status.HTTP_201_CREATED)
