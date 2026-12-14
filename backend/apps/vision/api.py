from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.response import Response
from rest_framework.views import APIView

from ml.vision.pipeline import MAX_BYTES, PROTOCOL_VERSION, RATES, RESOLUTIONS, Mode, available


class Resolution(serializers.Serializer):
    width = serializers.IntegerField()
    height = serializers.IntegerField()


class Capabilities(serializers.Serializer):
    opencv_available = serializers.BooleanField()
    processing_implemented = serializers.BooleanField()
    modes = serializers.ListField(child=serializers.ChoiceField(choices=list(Mode)))
    resolutions = Resolution(many=True)
    rates = serializers.ListField(child=serializers.IntegerField())
    max_bytes = serializers.IntegerField()
    protocol_version = serializers.IntegerField()


class VisionCapabilities(APIView):
    @extend_schema(responses=Capabilities)
    def get(self, request):
        return Response(
            {
                "opencv_available": available(),
                "processing_implemented": True,
                "modes": list(Mode),
                "resolutions": [{"width": w, "height": h} for w, h in RESOLUTIONS],
                "rates": RATES,
                "max_bytes": MAX_BYTES,
                "protocol_version": PROTOCOL_VERSION,
            }
        )
