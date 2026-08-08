MAX_UPLOAD_BYTES = 5 * 1024 * 1024
ALLOWED_SUFFIXES = {".log", ".txt"}
ALLOWED_CONTENT_TYPES = {
    "text/plain",
    "text/x-log",
    "application/octet-stream",  # Some browsers use this for .log files.
}
