import os
from pathlib import Path

from django.conf import settings
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response

from ml_engine.dataset_loaders import load_uci_sms
from ml_engine.train import train_from_uci_path

from .models import DatasetUpload


def _uploads_dir() -> Path:
    d = Path(getattr(settings, "UPLOAD_DATA_DIR", Path(settings.BASE_DIR) / "uploads"))
    d.mkdir(parents=True, exist_ok=True)
    return d


@api_view(["POST"])
@permission_classes([IsAdminUser])
def dataset_upload(request):
    f = request.FILES.get("file")
    if not f:
        return Response({"detail": "No file uploaded. Use form field 'file'."}, status=status.HTTP_400_BAD_REQUEST)
    name = f.name.lower()
    if not (name.endswith(".csv") or name.endswith(".txt") or name.endswith(".tsv") or name.endswith(".zip")):
        return Response({"detail": "Unsupported file type. Use .csv/.txt/.tsv/.zip (UCI SMS format)."}, status=status.HTTP_400_BAD_REQUEST)

    uploads = _uploads_dir()
    safe_name = f.name.replace("..", "_")
    dest = uploads / safe_name
    # avoid overwrite by suffixing if exists
    counter = 1
    while dest.exists():
        dest = uploads / f"{dest.stem}_{counter}{dest.suffix}"
        counter += 1
    with open(dest, "wb") as out:
        for chunk in f.chunks():
            out.write(chunk)

    try:
        df = load_uci_sms(str(dest))
    except Exception as e:
        try:
            dest.unlink(missing_ok=True)
        except Exception:
            pass
        return Response({"detail": f"Validation failed: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)

    row_count = len(df)
    spam_count = int((df["label"] == "SPAM").sum())
    legit_count = int((df["label"] == "NOT_SPAM").sum())
    preview = df.head(10).to_dict(orient="records")

    rec = DatasetUpload.objects.create(
        original_filename=f.name,
        stored_path=str(dest),
        row_count=row_count,
        spam_count=spam_count,
        legit_count=legit_count,
        validation_ok=True,
        notes="UCI SMS format parsed successfully.",
    )
    return Response(
        {
            "id": rec.id,
            "original_filename": rec.original_filename,
            "row_count": row_count,
            "spam_count": spam_count,
            "legit_count": legit_count,
            "preview": preview,
        },
        status=status.HTTP_201_CREATED,
    )


@api_view(["GET"])
@permission_classes([IsAdminUser])
def dataset_list(request):
    items = list(
        DatasetUpload.objects.all().values(
            "id", "original_filename", "uploaded_at", "row_count", "spam_count", "legit_count", "validation_ok"
        )
    )
    return Response({"results": items})


@api_view(["GET"])
@permission_classes([IsAdminUser])
def dataset_detail(request, pk):
    try:
        rec = DatasetUpload.objects.get(pk=pk)
    except DatasetUpload.DoesNotExist:
        return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
    return Response(
        {
            "id": rec.id,
            "original_filename": rec.original_filename,
            "stored_path": rec.stored_path,
            "uploaded_at": rec.uploaded_at,
            "row_count": rec.row_count,
            "spam_count": rec.spam_count,
            "legit_count": rec.legit_count,
            "validation_ok": rec.validation_ok,
            "notes": rec.notes,
        }
    )


@api_view(["POST"])
@permission_classes([IsAdminUser])
def model_train(request):
    dataset_id = request.data.get("dataset_id") if hasattr(request, "data") else None
    dataset_path = request.data.get("dataset_path") if hasattr(request, "data") else None

    path_to_use = None
    if dataset_id:
        try:
            rec = DatasetUpload.objects.get(pk=dataset_id, validation_ok=True)
            path_to_use = rec.stored_path
        except DatasetUpload.DoesNotExist:
            return Response({"detail": "Dataset not found or not validated."}, status=status.HTTP_404_NOT_FOUND)
    elif dataset_path:
        path_to_use = str(dataset_path)
    else:
        return Response({"detail": "Provide 'dataset_id' (recommended) or 'dataset_path'."}, status=status.HTTP_400_BAD_REQUEST)

    if not Path(path_to_use).exists():
        return Response({"detail": "Dataset file not found on server."}, status=status.HTTP_400_BAD_REQUEST)

    try:
        metadata = train_from_uci_path(path_to_use)
    except Exception as e:
        return Response({"detail": f"Training failed: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    return Response(
        {
            "message": "Training complete.",
            "model_version": metadata.get("model_version"),
            "algorithm_name": metadata.get("algorithm_name"),
            "test_metrics": metadata.get("test_metrics"),
        },
        status=status.HTTP_200_OK,
    )
