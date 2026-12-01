from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from accounts.models import User, Department
from unittest.mock import patch

class ChatbotPermissionTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.url = reverse('v1:chat_bot')
        self.department = Department.objects.create(name="Computer Science", code="CS")
        self.user = User.objects.create_user(
            email='testuser@example.com',
            password='testpassword123',
            college_id='12345678',
            role='student',
            department=self.department
        )

    def test_anonymous_user_cannot_access_chatbot(self):
        response = self.client.post(self.url, {"message": "Hello"})
        self.assertEqual(response.status_code, 401)

    @patch('AI.Chat.genai.Client')
    def test_authenticated_user_can_access_chatbot(self, mock_client_class):
        mock_client = mock_client_class.return_value
        mock_client.models.generate_content.return_value.text = "Hello from AI"
        self.client.force_authenticate(user=self.user)
        response = self.client.post(self.url, {"message": "Hello"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["response"], "Hello from AI")

    @patch('chatbot.views.chat_bot', side_effect=TimeoutError("Gemini timeout"))
    def test_chatbot_timeout_returns_504(self, _mock_chat_bot):
        self.client.force_authenticate(user=self.user)
        response = self.client.post(self.url, {"message": "Hello"})
        self.assertEqual(response.status_code, 504)

    @patch('chatbot.views.chat_bot', side_effect=ValueError("Missing key"))
    def test_chatbot_missing_config_returns_503(self, _mock_chat_bot):
        self.client.force_authenticate(user=self.user)
        response = self.client.post(self.url, {"message": "Hello"})
        self.assertEqual(response.status_code, 503)

    @patch('chatbot.views.chat_bot', side_effect=RuntimeError("Upstream crash"))
    def test_chatbot_unexpected_error_returns_502(self, _mock_chat_bot):
        self.client.force_authenticate(user=self.user)
        response = self.client.post(self.url, {"message": "Hello"})
        self.assertEqual(response.status_code, 502)
