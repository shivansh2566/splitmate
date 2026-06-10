import os
from werkzeug.utils import secure_filename
import uuid

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

class StorageService:
    @staticmethod
    def save_receipt(file, upload_folder):
        """Save a receipt file and return its relative URL."""
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            # Add UUID to prevent collisions
            unique_filename = f"{uuid.uuid4()}_{filename}"
            
            if not os.path.exists(upload_folder):
                os.makedirs(upload_folder)
                
            file.save(os.path.join(upload_folder, unique_filename))
            return unique_filename
        return None
