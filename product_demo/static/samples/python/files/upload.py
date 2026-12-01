def save_upload(upload, upload_dir):
    path = upload_dir / upload.filename
    upload.save(path)
    return path
