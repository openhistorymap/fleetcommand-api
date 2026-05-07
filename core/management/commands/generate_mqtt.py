from django.core.management.base import BaseCommand, CommandError
import csv
from core.models import * 
import paho.mqtt.client as mqtt
import json
import random
class Command(BaseCommand):
    help = "Closes the specified poll for voting"

    def handle(self, *args, **options): 
        mqttc = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)

        def on_connect(client, userdata, flags, reason_code, properties):
            print(f"Connected with result code {reason_code}")
            # Subscribing in on_connect() means that if we lose the connection and
            # reconnect then subscriptions will be renewed.
            client.subscribe("startrader/#")
        mqttc.on_connect = on_connect
        mqttc.connect("mqtt.fantasymaps.org", 1883, 60)
        mqttc.loop_start()

        m = "1f810f0d-838a-4b38-9d59-b5007c028a3a"
        for s in Ship.objects.filter(callsign__isnull=False):
            print(s)
            try:
                mqttc.publish(f'startrader/{m}/presence', json.dumps({"op": "connect", "ship": str(s.id)}))
                mqttc.publish(f'startrader/{m}/{s.id}/x', str(0.03))
                mqttc.publish(f'startrader/{m}/{s.id}/y', str(0.1))
                mqttc.publish(f'startrader/{m}/{s.id}/b', str(20))

                position = {"t": s.callsign, "n": s.name, "model": s.model.name, "id": s.id}
                mqttc.publish(f'startrader/{m}/{s.id}/p', json.dumps({"type":"Feature", "properties": position, "geometry": {"type": "Point", "coordinates": [random.uniform(-1,1), random.uniform(-1,1)]}}))
            except Exception as ex:
                print(ex)

        mqttc.loop_stop()