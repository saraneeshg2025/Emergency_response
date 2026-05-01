import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.utils import timezone


class AlertConsumer(AsyncWebsocketConsumer):
    """
    WebSocket consumer that broadcasts real-time disaster alerts
    to all connected clients in the 'alerts' group.
    """

    async def connect(self):
        self.group_name = 'emergency_alerts'
        # Join the broadcast group
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()
        # Send welcome ping
        await self.send(text_data=json.dumps({
            'type': 'connection',
            'message': '✅ Connected to Emergency Alert System',
            'timestamp': timezone.now().isoformat(),
        }))

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    # Receive message from WebSocket (client → server)
    async def receive(self, text_data):
        data = json.loads(text_data)
        # Acknowledge ping
        if data.get('type') == 'ping':
            await self.send(text_data=json.dumps({'type': 'pong'}))

    # ── Handlers for messages sent via channel_layer.group_send ────────────────

    async def new_alert(self, event):
        """Broadcast a new alert to all clients."""
        await self.send(text_data=json.dumps({
            'type':       'new_alert',
            'alert_id':   event['alert_id'],
            'alert_type': event['alert_type'],
            'message':    event['message'],
            'incident':   event['incident'],
            'severity':   event['severity'],
            'location':   event['location'],
            'sent_by':    event['sent_by'],
            'timestamp':  event['timestamp'],
        }))

    async def incident_update(self, event):
        """Broadcast an incident status update."""
        await self.send(text_data=json.dumps({
            'type':        'incident_update',
            'incident_id': event['incident_id'],
            'title':       event['title'],
            'status':      event['status'],
            'severity':    event['severity'],
            'message':     event['message'],
            'timestamp':   event['timestamp'],
        }))

    async def new_incident(self, event):
        """Broadcast when a new incident is reported."""
        await self.send(text_data=json.dumps({
            'type':          'new_incident',
            'incident_id':   event['incident_id'],
            'title':         event['title'],
            'disaster_type': event['disaster_type'],
            'severity':      event['severity'],
            'location':      event['location'],
            'timestamp':     event['timestamp'],
        }))
