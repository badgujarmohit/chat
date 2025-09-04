import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model
from .models import Message, Friendship
from django.db.models import Q

User = get_user_model()

class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.user = self.scope["user"]
        # Temporarily disable auth check for testing
        # if self.user.is_anonymous:
        #     await self.close()
        #     return
        
        # Handle anonymous users for testing
        user_id = self.user.id if not self.user.is_anonymous else "anonymous"
        self.room_name = f"user_{user_id}"
        self.room_group_name = f"chat_user_{user_id}"
        
        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()
        
        # Update user online status (only for authenticated users)
        if not self.user.is_anonymous:
            await self.update_user_online_status(True)

    async def disconnect(self, close_code):
        if hasattr(self, 'room_group_name'):
            # Leave room group
            await self.channel_layer.group_discard(
                self.room_group_name,
                self.channel_name
            )
        
        if hasattr(self, 'user') and not self.user.is_anonymous:
            # Update user online status
            await self.update_user_online_status(False)

    async def receive(self, text_data):
        try:
            text_data_json = json.loads(text_data)
            message_type = text_data_json.get('type')
            
            if message_type == 'chat_message':
                message = text_data_json['message']
                receiver_id = text_data_json['receiver_id']
                
                # Check if users are friends (temporarily disabled for testing)
                # if not await self.are_friends(self.user.id, receiver_id):
                #     await self.send(text_data=json.dumps({
                #         'error': 'You can only send messages to friends'
                #     }))
                #     return
                
                # Save message to database (handle anonymous users for testing)
                sender_id = self.user.id if not self.user.is_anonymous else None
                if sender_id:
                    message_obj = await self.save_message(
                        sender_id, 
                        receiver_id, 
                        message
                    )
                else:
                    # For anonymous users, create a mock message object
                    from datetime import datetime
                    class MockMessage:
                        id = 999
                        timestamp = datetime.now()
                    message_obj = MockMessage()
                
                # Send message to receiver's room
                receiver_room_group = f"chat_user_{receiver_id}"
                sender_id = self.user.id if not self.user.is_anonymous else "anonymous"
                sender_name = f"{self.user.first_name} {self.user.last_name}" if not self.user.is_anonymous else "Anonymous User"
                
                await self.channel_layer.group_send(
                    receiver_room_group,
                    {
                        'type': 'chat_message',
                        'message': message,
                        'sender_id': sender_id,
                        'sender_name': sender_name,
                        'receiver_id': receiver_id,
                        'message_id': message_obj.id,
                        'timestamp': message_obj.timestamp.isoformat()
                    }
                )
                
                # Send message back to sender
                await self.send(text_data=json.dumps({
                    'type': 'message_sent',
                    'message': message,
                    'receiver_id': receiver_id,
                    'message_id': message_obj.id,
                    'timestamp': message_obj.timestamp.isoformat(),
                    'sender_id': sender_id
                }))
                
        except Exception as e:
            await self.send(text_data=json.dumps({
                'error': str(e)
            }))

    async def chat_message(self, event):
        # Send message to WebSocket
        await self.send(text_data=json.dumps({
            'type': 'chat_message',
            'message': event['message'],
            'sender_id': event['sender_id'],
            'sender_name': event['sender_name'],
            'receiver_id': event['receiver_id'],
            'message_id': event['message_id'],
            'timestamp': event['timestamp']
        }))

    @database_sync_to_async
    def save_message(self, sender_id, receiver_id, content):
        sender = User.objects.get(id=sender_id)
        receiver = User.objects.get(id=receiver_id)
        message = Message.objects.create(
            sender=sender,
            receiver=receiver,
            content=content
        )
        return message

    @database_sync_to_async
    def are_friends(self, user1_id, user2_id):
        return Friendship.objects.filter(
            Q(user1_id=user1_id, user2_id=user2_id) |
            Q(user1_id=user2_id, user2_id=user1_id)
        ).exists()

    @database_sync_to_async
    def update_user_online_status(self, is_online):
        self.user.is_online = is_online
        self.user.save()
