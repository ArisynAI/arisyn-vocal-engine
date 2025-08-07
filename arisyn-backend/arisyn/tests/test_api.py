"""
API endpoint tests for Arisyn backend.
"""

import requests
import unittest
import time
import subprocess
import threading
import os
from pathlib import Path
import signal
import sys

class TestAPIEndpoints(unittest.TestCase):
    """Test suite for API endpoints."""
    
    @classmethod
    def setUpClass(cls):
        """Set up test environment and start server if needed."""
        cls.base_url = 'http://localhost:8000'
        cls.test_audio_path = Path('tests/test_audio.wav')
        cls.server_process = None
        
        # Check if server is already running
        try:
            response = requests.get(f'{cls.base_url}/health', timeout=2)
            if response.status_code == 200:
                cls.server_running = True
                print("Server already running")
            else:
                cls.server_running = False
        except requests.exceptions.RequestException:
            cls.server_running = False
        
        # Start server if not running
        if not cls.server_running:
            cls._start_test_server()
            time.sleep(3)  # Give server time to start
    
    @classmethod
    def _start_test_server(cls):
        """Start the test server in the background."""
        try:
            # Activate venv and start server
            cmd = ['bash', '-c', 'source venv/bin/activate && python main.py']
            cls.server_process = subprocess.Popen(
                cmd, 
                cwd=Path(__file__).parent.parent,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                preexec_fn=os.setsid
            )
            cls.server_running = True
            print("Started test server")
        except Exception as e:
            print(f"Failed to start server: {e}")
            cls.server_running = False
    
    @classmethod
    def tearDownClass(cls):
        """Clean up test environment."""
        if cls.server_process and not cls.server_running:
            try:
                os.killpg(os.getpgid(cls.server_process.pid), signal.SIGTERM)
                cls.server_process.wait(timeout=5)
            except:
                pass
    
    def setUp(self):
        """Set up individual test."""
        if not self.server_running:
            self.skipTest("Server not running")
        
        # Verify test audio file exists
        if not self.test_audio_path.exists():
            self.skipTest(f"Test audio file not found: {self.test_audio_path}")
    
    def test_health_endpoint(self):
        """Test the health check endpoint."""
        response = requests.get(f'{self.base_url}/health')
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertIn('status', data)
        self.assertEqual(data['status'], 'healthy')
        self.assertIn('service', data)
        self.assertEqual(data['service'], 'arisyn-api')
    
    def test_root_endpoint(self):
        """Test the root endpoint."""
        response = requests.get(f'{self.base_url}/')
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertIn('message', data)
        self.assertIn('version', data)
        self.assertIn('endpoints', data)
    
    def test_analyze_endpoint_with_default_preset(self):
        """Test the analyze endpoint with default preset."""
        with open(self.test_audio_path, 'rb') as audio_file:
            files = {'file': ('test_audio.wav', audio_file, 'audio/wav')}
            response = requests.post(f'{self.base_url}/analyze', files=files)
            
            self.assertEqual(response.status_code, 200)
            data = response.json()
            
            # Validate response structure
            self.assertIn('status', data)
            self.assertEqual(data['status'], 'success')
            self.assertIn('message', data)
            self.assertIn('processed_file', data)
            self.assertIn('fx_preset', data)
            self.assertEqual(data['fx_preset'], 'default')
            self.assertIn('download_url', data)
    
    def test_analyze_endpoint_with_professional_preset(self):
        """Test the analyze endpoint with professional preset."""
        with open(self.test_audio_path, 'rb') as audio_file:
            files = {'file': ('test_audio.wav', audio_file, 'audio/wav')}
            data = {'fx_preset': 'professional'}
            response = requests.post(f'{self.base_url}/analyze', files=files, data=data)
            
            self.assertEqual(response.status_code, 200)
            response_data = response.json()
            
            # Validate response structure
            self.assertIn('status', response_data)
            self.assertEqual(response_data['status'], 'success')
            self.assertIn('fx_preset', response_data)
            self.assertEqual(response_data['fx_preset'], 'professional')
    
    def test_analyze_endpoint_with_vocal_enhancer_preset(self):
        """Test the analyze endpoint with vocal_enhancer preset."""
        with open(self.test_audio_path, 'rb') as audio_file:
            files = {'file': ('test_audio.wav', audio_file, 'audio/wav')}
            data = {'fx_preset': 'vocal_enhancer'}
            response = requests.post(f'{self.base_url}/analyze', files=files, data=data)
            
            self.assertEqual(response.status_code, 200)
            response_data = response.json()
            
            # Validate response structure
            self.assertEqual(response_data['status'], 'success')
            self.assertEqual(response_data['fx_preset'], 'vocal_enhancer')
    
    def test_analyze_endpoint_invalid_file_type(self):
        """Test the analyze endpoint with invalid file type."""
        # Create a text file to test invalid format
        invalid_file_content = b"This is not an audio file"
        files = {'file': ('test.txt', invalid_file_content, 'text/plain')}
        response = requests.post(f'{self.base_url}/analyze', files=files)
        
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertIn('detail', data)
        self.assertIn('Invalid file type', data['detail'])
    
    def test_analyze_endpoint_no_file(self):
        """Test the analyze endpoint with no file."""
        response = requests.post(f'{self.base_url}/analyze')
        self.assertEqual(response.status_code, 422)  # Unprocessable Entity
    
    def test_download_endpoint(self):
        """Test the download endpoint."""
        # First, process a file to get a download URL
        with open(self.test_audio_path, 'rb') as audio_file:
            files = {'file': ('test_audio.wav', audio_file, 'audio/wav')}
            response = requests.post(f'{self.base_url}/analyze', files=files)
            
            self.assertEqual(response.status_code, 200)
            data = response.json()
            
            # Extract filename from processed_file field
            processed_filename = data['processed_file']
            
            # Test download endpoint
            download_response = requests.get(f'{self.base_url}/download/{processed_filename}')
            self.assertEqual(download_response.status_code, 200)
            
            # Verify it's actually audio content
            self.assertTrue(len(download_response.content) > 0)
            # WAV files start with 'RIFF'
            self.assertTrue(download_response.content.startswith(b'RIFF'))
    
    def test_download_endpoint_nonexistent_file(self):
        """Test the download endpoint with non-existent file."""
        response = requests.get(f'{self.base_url}/download/nonexistent_file.wav')
        self.assertEqual(response.status_code, 404)
        
        data = response.json()
        # The API returns either 'detail' for HTTPException or 'message' for custom error handler
        if 'detail' in data:
            self.assertEqual(data['detail'], 'File not found')
        elif 'message' in data:
            self.assertIn('not found', data['message'].lower())
        else:
            self.fail("Expected either 'detail' or 'message' key in error response")
    
    def test_batch_process_endpoint(self):
        """Test the batch process endpoint."""
        # Prepare multiple files
        files = []
        with open(self.test_audio_path, 'rb') as audio_file:
            audio_content = audio_file.read()
            
        # Create multiple file entries
        files = [
            ('files', ('test_audio1.wav', audio_content, 'audio/wav')),
            ('files', ('test_audio2.wav', audio_content, 'audio/wav')),
        ]
        
        data = {'fx_preset': 'default'}
        response = requests.post(f'{self.base_url}/batch-process', files=files, data=data)
        
        self.assertEqual(response.status_code, 200)
        response_data = response.json()
        
        # Validate batch response structure
        self.assertIn('total_files', response_data)
        self.assertIn('processed', response_data)
        self.assertIn('failed', response_data)
        self.assertIn('results', response_data)
        
        self.assertEqual(response_data['total_files'], 2)
        self.assertEqual(response_data['processed'], 2)
        self.assertEqual(response_data['failed'], 0)

def run_api_tests():
    """Run API tests and return results."""
    # Only run if requests is available
    try:
        import requests
    except ImportError:
        print("Requests library not available, skipping API tests")
        return True
    
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromTestCase(TestAPIEndpoints)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return result.wasSuccessful()

if __name__ == "__main__":
    unittest.main()
