# management/commands/test_backblaze_upload.py
from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.conf import settings

class Command(BaseCommand):
    help = 'Test Backblaze B2 upload'
    
    def handle(self, *args, **options):
        self.stdout.write('Testing Backblaze B2 upload...')
        
        try:
            # Test upload
            test_content = ContentFile(b'This is a test file from Django HRMS')
            test_path = default_storage.save('test/hello.txt', test_content)
            test_url = default_storage.url(test_path)
            
            self.stdout.write(self.style.SUCCESS(f'✅ Upload successful!'))
            self.stdout.write(f'File path: {test_path}')
            self.stdout.write(f'File URL: {test_url}')
            self.stdout.write(f'Media URL setting: {settings.MEDIA_URL}')
            self.stdout.write(f'Storage backend: {settings.DEFAULT_FILE_STORAGE}')
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'❌ Upload failed: {str(e)}'))