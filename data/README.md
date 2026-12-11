# Data directory

This folder is for **local datasets** used for training/evaluation. **Do not commit** raw datasets or large files (see repo `.gitignore`).

## Initial dataset (required for first training)

**UCI SMS Spam Collection** (used as the initial real training dataset)

- Download (zip): https://archive.ics.uci.edu/static/public/228/sms+spam+collection.zip
- After extracting, the main file is typically named `SMSSpamCollection` (tab-separated, no header in the original file).
- Typical format: `<label>\t<message_text>` where `label` is `ham` or `spam` (encoding is often Latin-1).

Place the extracted file somewhere accessible to the training command (for example under this `data/` folder), then run the backend training command as documented in the root `README.md`.

### Notes
- Labels are mapped internally to: `ham` → `NOT_SPAM`, `spam` → `SPAM`.
- This project is designed so additional email spam datasets can be integrated later via dataset loaders/adapters (see `backend/ml_engine/dataset_loaders.py` once implemented).

## Adding other datasets later
When adding new datasets, document:
- Source URL and license
- File format and columns
- Label mapping
- Any preprocessing caveats (encoding, quoting, etc.)
