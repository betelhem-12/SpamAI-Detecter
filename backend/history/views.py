from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response

from .models import PredictionRecord


@api_view(["GET"])
@permission_classes([AllowAny])
def history_list(request):
    qs = PredictionRecord.objects.all()
    label = request.query_params.get("label")
    if label in ("SPAM", "NOT_SPAM"):
        qs = qs.filter(label=label)
    search = request.query_params.get("search", "").strip()
    if search:
        qs = qs.filter(message_text__icontains=search)
    ordering = request.query_params.get("ordering", "-created_at")
    if ordering in ("created_at", "-created_at"):
        qs = qs.order_by(ordering)
    else:
        qs = qs.order_by("-created_at")
    total = qs.count()
    try:
        page = max(int(request.query_params.get("page", 1)), 1)
    except ValueError:
        page = 1
    try:
        page_size = min(max(int(request.query_params.get("page_size", 20)), 1), 100)
    except ValueError:
        page_size = 20
    start = (page - 1) * page_size
    end = start + page_size
    items = list(qs[start:end].values(
        "id", "message_text", "label", "spam_probability", "legitimate_probability",
        "model_version", "channel", "created_at"
    ))
    return Response({"results": items, "count": total, "page": page, "page_size": page_size})


@api_view(["GET"])
@permission_classes([AllowAny])
def history_detail(request, pk):
    try:
        obj = PredictionRecord.objects.get(pk=pk)
    except PredictionRecord.DoesNotExist:
        return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
    return Response({
        "id": obj.id,
        "message_text": obj.message_text,
        "label": obj.label,
        "spam_probability": obj.spam_probability,
        "legitimate_probability": obj.legitimate_probability,
        "model_version": obj.model_version,
        "channel": obj.channel,
        "created_at": obj.created_at,
    })


@api_view(["DELETE"])
@permission_classes([IsAdminUser])
def history_delete(request, pk):
    try:
        obj = PredictionRecord.objects.get(pk=pk)
    except PredictionRecord.DoesNotExist:
        return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
    obj.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(["POST"])
@permission_classes([IsAdminUser])
def history_clear(request):
    count, _ = PredictionRecord.objects.all().delete()
    return Response({"deleted": count})
