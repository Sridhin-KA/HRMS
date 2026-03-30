# services/dropbox_storage.py
import dropbox
import os
import uuid
import time
from django.conf import settings

class DropboxStorageService:
    """Service for handling Dropbox storage operations"""
    
    def __init__(self):
        # Initialize Dropbox client with your access token
        self.client = dropbox.Dropbox(settings.DROPBOX_ACCESS_TOKEN)
        self.app_folder = '/HRMS_Projects'
    
    def upload_project_file(self, file, project_id, employee_id, file_name=None):
        """
        Upload project file to Dropbox and return public URL
        """
        try:
            # Generate unique filename
            if not file_name:
                file_name = file.name
            
            file_extension = os.path.splitext(file_name)[1]
            unique_filename = f"{project_id}_{employee_id}_{int(time.time())}_{uuid.uuid4().hex}{file_extension}"
            
            # Create folder structure: /HRMS_Projects/employee_id/project_id/
            dropbox_path = f"{self.app_folder}/{employee_id}/{project_id}/{unique_filename}"
            
            # Read file content
            file_content = file.read()
            file_size = len(file_content)
            
            print(f"📤 Uploading to Dropbox: {dropbox_path}")
            
            # Upload to Dropbox
            upload_result = self.client.files_upload(
                file_content,
                dropbox_path,
                mode=dropbox.files.WriteMode.overwrite,
                mute=True
            )
            
            print(f"✅ Upload successful!")
            
            # Create a shared link (public URL) for the file
            try:
                # Try to create a shared link
                shared_link = self.client.sharing_create_shared_link_with_settings(
                    dropbox_path
                )
            except dropbox.exceptions.ApiError as e:
                # If link already exists, get it
                if "shared_link_already_exists" in str(e):
                    shared_links = self.client.sharing_list_shared_links(path=dropbox_path)
                    if shared_links.links:
                        shared_link = shared_links.links[0]
                    else:
                        raise
                else:
                    raise
            
            # Convert to direct download link
            direct_url = shared_link.url.replace('www.dropbox.com', 'dl.dropboxusercontent.com')
            
            print(f"🔗 Public URL: {direct_url}")
            
            return {
                'file_url': direct_url,
                'storage_path': dropbox_path,
                'file_name': file_name,
                'file_size': file_size,
                'success': True
            }
            
        except dropbox.exceptions.AuthError as e:
            raise Exception(f"Authentication error: Please regenerate your access token. Error: {e}")
        except dropbox.exceptions.ApiError as e:
            error_msg = str(e)
            if "insufficient_permissions" in error_msg:
                raise Exception("Insufficient permissions. Please enable all required scopes in Dropbox App Console.")
            raise Exception(f"Dropbox upload failed: {error_msg}")
        except Exception as e:
            raise Exception(f"Upload error: {str(e)}")
    
    def delete_project_file(self, storage_path):
        """Delete file from Dropbox"""
        try:
            self.client.files_delete_v2(storage_path)
            return True
        except dropbox.exceptions.ApiError as e:
            print(f"Delete failed: {e}")
            return False
    
    def get_file_info(self, storage_path):
        """Get file metadata from Dropbox"""
        try:
            metadata = self.client.files_get_metadata(storage_path)
            return {
                'size': metadata.size,
                'modified': metadata.client_modified,
                'path': metadata.path_display,
                'name': metadata.name,
                'rev': metadata.rev
            }
        except dropbox.exceptions.ApiError:
            return None