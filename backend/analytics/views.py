from datetime import datetime, timedelta

from django.db.models import Count
from django.db.models.functions import TruncDate, TruncMonth, TruncWeek
from django.http import HttpResponse
from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from history.models import PredictionRecord
from ml_engine.model_manager import load_active_metadata


@api_view(["GET"])
@permission_classes([AllowAny])
def dashboard(request):
    total = PredictionRecord.objects.count()
    spam_count = PredictionRecord.objects.filter(label="SPAM").count()
    legit_count = PredictionRecord.objects.filter(label="NOT_SPAM").count()
    spam_pct = (spam_count / total * 100.0) if total > 0 else 0.0
    recent = list(
        PredictionRecord.objects.order_by("-created_at")[:10].values(
            "id", "message_text", "label", "spam_probability", "legitimate_probability", "created_at", "model_version"
        )
    )
    meta = load_active_metadata()
    model_status = {
        "available": meta is not None,
        "model_version": meta.get("model_version") if meta else None,
        "algorithm_name": meta.get("algorithm_name") if meta else None,
        "trained_at": meta.get("trained_at") if meta else None,
    }
    return Response(
        {
            "totals": {
                "total_messages": total,
                "spam_count": spam_count,
                "legit_count": legit_count,
                "spam_percentage": round(spam_pct, 2),
            },
            "recent_predictions": recent,
            "model_status": model_status,
        }
    )


def _parse_date(s):
    if not s:
        return None
    try:
        return datetime.strptime(s, "%Y-%m-%d").date()
    except ValueError:
        return None


@api_view(["GET"])
@permission_classes([AllowAny])
def trends(request):
    # date range
    start_date = _parse_date(request.query_params.get("start_date"))
    end_date = _parse_date(request.query_params.get("end_date"))
    if start_date and end_date and start_date > end_date:
        return Response({"detail": "start_date must be <= end_date."}, status=400)

    granularity = request.query_params.get("granularity", "day")
    if granularity not in ("day", "week", "month"):
        granularity = "day"

    label = request.query_params.get("label", "").strip().upper()
    if label not in ("SPAM", "NOT_SPAM", ""):
        label = ""

    qs = PredictionRecord.objects.all()
    if start_date:
        qs = qs.filter(created_at__date__gte=start_date)
    if end_date:
        qs = qs.filter(created_at__date__lte=end_date)
    if label:
        qs = qs.filter(label=label)

    if granularity == "day":
        qs = qs.annotate(period=TruncDate("created_at"))
    elif granularity == "week":
        qs = qs.annotate(period=TruncWeek("created_at"))
    else:
        qs = qs.annotate(period=TruncMonth("created_at"))

    qs = qs.values("period").annotate(total=Count("id")).order_by("period")
    data = [{"period": str(row["period"]), "total": row["total"]} for row in qs]
    return Response({"granularity": granularity, "label": label or "ALL", "series": data})


@api_view(["GET"])
@permission_classes([AllowAny])
def trends_export_csv(request):
    # reuse same filters
    start_date = _parse_date(request.query_params.get("start_date"))
    end_date = _parse_date(request.query_params.get("end_date"))
    if start_date and end_date and start_date > end_date:
        return Response({"detail": "start_date must be <= end_date."}, status=400)
    granularity = request.query_params.get("granularity", "day")
    if granularity not in ("day", "week", "month"):
        granularity = "day"
    label = request.query_params.get("label", "").strip().upper()
    if label not in ("SPAM", "NOT_SPAM", ""):
        label = ""

    qs = PredictionRecord.objects.all()
    if start_date:
        qs = qs.filter(created_at__date__gte=start_date)
    if end_date:
        qs = qs.filter(created_at__date__lte=end_date)
    if label:
        qs = qs.filter(label=label)
    if granularity == "day":
        qs = qs.annotate(period=TruncDate("created_at"))
    elif granularity == "week":
        qs = qs.annotate(period=TruncWeek("created_at"))
    else:
        qs = qs.annotate(period=TruncMonth("created_at"))
    qs = qs.values("period").annotate(total=Count("id")).order_by("period")

    import csv
    import io
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["period", "total"])
    for row in qs:
        writer.writerow([str(row["period"]), row["total"]])
    resp = HttpResponse(output.getvalue(), content_type="text/csv")
    resp["Content-Disposition"] = 'attachment; filename="analytics_trends.csv"'
    return resp
