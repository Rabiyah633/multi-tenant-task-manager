
from rest_framework.renderers import JSONRenderer

class CustomJSONRenderer(JSONRenderer):
    def render(self, data, accepted_media_type=None, renderer_context=None):
        response = renderer_context.get("response", None)
        success = response is not None and 200 <= response.status_code < 300

        # Avoid wrapping error responses twice
        if isinstance(data, dict) and "success" in data:
            return super().render(data, accepted_media_type, renderer_context)

        wrapped = {
            "success": success,
            "message": "Request successful" if success else "Request failed",
            "data": data if success else None,
            "errors": None if success else data,
        }
        return super().render(wrapped, accepted_media_type, renderer_context)
