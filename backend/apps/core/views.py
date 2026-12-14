from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.response import Response
from rest_framework.views import APIView

from .status import mysql_status, system_status

STATUS_VALUES = ["available", "unavailable", "not_configured", "not_implemented", "not_verified"]


class Liveness(serializers.Serializer):
    status = serializers.ChoiceField(choices=["available"])


class Readiness(serializers.Serializer):
    status = serializers.ChoiceField(choices=["available", "unavailable"])


class System(serializers.Serializer):
    version = serializers.CharField()
    phase = serializers.IntegerField()
    execution = serializers.ChoiceField(choices=["local", "server"])
    backend = serializers.ChoiceField(choices=STATUS_VALUES)
    mysql = serializers.ChoiceField(choices=STATUS_VALUES)
    computer_vision = serializers.ChoiceField(choices=STATUS_VALUES)
    opencv = serializers.ChoiceField(choices=STATUS_VALUES)
    camera_processing = serializers.ChoiceField(choices=STATUS_VALUES)
    mediapipe = serializers.ChoiceField(choices=STATUS_VALUES)
    hand_tracking = serializers.ChoiceField(choices=STATUS_VALUES)
    hand_tracking_model = serializers.ChoiceField(choices=STATUS_VALUES)
    hand_tracking_inference = serializers.ChoiceField(choices=STATUS_VALUES)
    hand_tracking_landmark_schema = serializers.IntegerField()
    gesture = serializers.ChoiceField(choices=STATUS_VALUES)
    air_handwriting = serializers.ChoiceField(choices=STATUS_VALUES)
    cnn = serializers.ChoiceField(choices=STATUS_VALUES)
    bilstm = serializers.ChoiceField(choices=STATUS_VALUES)
    ocr = serializers.ChoiceField(choices=STATUS_VALUES)
    qwen_file = serializers.ChoiceField(choices=STATUS_VALUES)
    qwen_inference = serializers.ChoiceField(choices=STATUS_VALUES)
    qwen_smoke = serializers.ChoiceField(choices=STATUS_VALUES)
    online_ai = serializers.ChoiceField(choices=STATUS_VALUES)


class Live(APIView):
    @extend_schema(responses=Liveness)
    def get(self, request):
        return Response({"status": "available"})


class Ready(APIView):
    @extend_schema(responses={200: Readiness, 503: Readiness})
    def get(self, request):
        status = mysql_status()
        return Response({"status": status}, status=200 if status == "available" else 503)


class SystemStatus(APIView):
    @extend_schema(responses=System)
    def get(self, request):
        return Response(system_status(), headers={"Cache-Control": "no-store"})
