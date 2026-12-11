from rest_framework import status
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle

from history.models import PredictionRecord
from ml_engine.model_manager import load_active_metadata
from ml_engine.predict import predict_message


class DetectThrottle(AnonRateThrottle):
    rate = "30/min"


@api_view(["GET"])
@permission_classes([AllowAny])
def health(request):
    return Response({"status": "ok", "service": "spamguard-backend"})


@api_view(["GET"])
@permission_classes([AllowAny])
def model_status(request):
    meta = load_active_metadata()
    if meta is None:
        return Response({"available": False, "message": "No trained model available."})
    return Response(
        {
            "available": True,
            "model_version": meta.get("model_version"),
            "algorithm_name": meta.get("algorithm_name"),
            "trained_at": meta.get("trained_at"),
            "dataset_source": meta.get("dataset_source"),
        }
    )


@api_view(["GET"])
@permission_classes([AllowAny])
def model_performance(request):
    meta = load_active_metadata()
    if meta is None:
        return Response({"available": False, "message": "No trained model available."}, status=status.HTTP_404_NOT_FOUND)
    return Response(
        {
            "available": True,
            "model_version": meta.get("model_version"),
            "algorithm_name": meta.get("algorithm_name"),
            "trained_at": meta.get("trained_at"),
            "dataset_source": meta.get("dataset_source"),
            "train_size": meta.get("train_size"),
            "test_size": meta.get("test_size"),
            "class_distribution_train": meta.get("class_distribution_train"),
            "class_distribution_test": meta.get("class_distribution_test"),
            "cv_results": meta.get("cv_results"),
            "test_metrics": meta.get("test_metrics"),
            "selection_criterion": meta.get("selection_criterion"),
        }
    )


@api_view(["POST"])
@permission_classes([AllowAny])
@throttle_classes([DetectThrottle])
def detect(request):
    message = request.data.get("message") if hasattr(request, "data") else None
    if message is None:
        return Response({"detail": "Field 'message' is required."}, status=status.HTTP_400_BAD_REQUEST)
    if not str(message).strip():
        return Response({"detail": "Message must not be empty."}, status=status.HTTP_400_BAD_REQUEST)
    try:
        result = predict_message(str(message))
    except FileNotFoundError:
        return Response(
            {"detail": "No trained model available. Train a model first.", "code": "MODEL_UNAVAILABLE"},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )
    except ValueError as e:
        return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({"detail": "Prediction failed.", "error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    # Persist history (best-effort)
    try:
        PredictionRecord.objects.create(
            message_text=str(message),
            label=result["label"],
            spam_probability=result["spam_probability"],
            legitimate_probability=result["legitimate_probability"],
            model_version=result.get("model_version", ""),
            channel="text",
        )
    except Exception:
        pass

    return Response(
        {
            "label": result["label"],
            "spam_probability": result["spam_probability"],
            "legitimate_probability": result["legitimate_probability"],
            "confidence": result["confidence"],
            "model_version": result["model_version"],
            "algorithm": result["algorithm"],
            "explanation": result["explanation"],
        },
        status=status.HTTP_200_OK,
    )
