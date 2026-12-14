from django.conf import settings
from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.response import Response
from rest_framework.views import APIView

from ml.vision.hand_landmarker import capabilities as hand_capabilities
from ml.vision.pipeline import MAX_BYTES, PROTOCOL_VERSION, RATES, RESOLUTIONS, Mode, available


class Resolution(serializers.Serializer):
    width = serializers.IntegerField()
    height = serializers.IntegerField()


class HandTracking(serializers.Serializer):
    enabled = serializers.BooleanField()
    supported = serializers.BooleanField()
    mediapipe_available = serializers.BooleanField()
    model_present = serializers.BooleanField()
    model_verified = serializers.BooleanField()
    runtime_verified = serializers.BooleanField()
    inference_verified = serializers.BooleanField()
    max_hands = serializers.IntegerField()
    preferred_hands = serializers.ListField(child=serializers.CharField())
    smoothing_levels = serializers.ListField(child=serializers.CharField())
    landmark_count = serializers.IntegerField()
    landmark_schema_version = serializers.IntegerField()


class Capabilities(serializers.Serializer):
    opencv_available = serializers.BooleanField()
    processing_implemented = serializers.BooleanField()
    modes = serializers.ListField(child=serializers.ChoiceField(choices=list(Mode)))
    resolutions = Resolution(many=True)
    rates = serializers.ListField(child=serializers.IntegerField())
    max_bytes = serializers.IntegerField()
    protocol_version = serializers.IntegerField()
    hand_tracking = HandTracking()


class VisionCapabilities(APIView):
    @extend_schema(responses=Capabilities)
    def get(self, request):
        hand = hand_capabilities()
        return Response(
            {
                "opencv_available": available(),
                "processing_implemented": True,
                "modes": list(Mode),
                "resolutions": [{"width": w, "height": h} for w, h in RESOLUTIONS],
                "rates": RATES,
                "max_bytes": MAX_BYTES,
                "protocol_version": PROTOCOL_VERSION,
                "hand_tracking": {
                    "enabled": bool(settings.HAND_TRACKING_ENABLED),
                    "supported": hand["hand_tracking_supported"],
                    "mediapipe_available": hand["mediapipe_available"],
                    "model_present": hand["model_present"],
                    "model_verified": hand["model_verified"],
                    "runtime_verified": hand["runtime_verified"],
                    "inference_verified": hand["inference_verified"],
                    "max_hands": hand["max_hands"],
                    "preferred_hands": hand["preferred_hands"],
                    "smoothing_levels": hand["smoothing_levels"],
                    "landmark_count": hand["landmark_count"],
                    "landmark_schema_version": hand["landmark_schema_version"],
                },
            }
        )
