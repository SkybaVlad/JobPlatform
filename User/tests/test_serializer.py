from rest_framework.test import APITestCase

from User.models import User
from User.serializer import UserSerializer
from tests.helpers import configure_basic_groups_and_assign_permissions_to_groups


class SerializerTests(APITestCase):

    @classmethod
    def setUpTestData(cls):
        configure_basic_groups_and_assign_permissions_to_groups()

    def test_representation(self):
        credentials = {
            "username": "TestUserName",
            "password": "TestUserPassword",
            "role": "Candidate"
        }

        user = User.objects.create_user(**credentials)
        serializer = UserSerializer(instance=user)

        expected_repr = {
            "id": user.id,
            "username": credentials['username'],
            "role": credentials['role'],
        }

        self.assertEqual(serializer.data, expected_repr)
