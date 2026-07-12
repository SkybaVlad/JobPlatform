from django.test import TestCase
from User.models import User
from tests.mixins import CreateCandidateMixin, CreateRecruiterMixin
from tests.base import ValidUsernamePasswordCredentials
from django.db import IntegrityError
from django.contrib.auth.models import Permission

class UserModelTests(ValidUsernamePasswordCredentials, CreateCandidateMixin, CreateRecruiterMixin , TestCase):
    pass

class UserModelCRUDTests(UserModelTests):

    def test_create_candidate(self):
        self.create_candidate_for_test(**self.credentials)
        self.assertTrue(User.objects.filter(username=self.credentials["username"]).exists())

    def test_create_recruiter(self):
        self.create_recruiter_for_test(**self.credentials)
        self.assertTrue(User.objects.filter(username=self.credentials["username"]).exists())

    def test_update(self):
        pass

    def test_delete(self):
        pass

class UserModelInvalidInputTests(UserModelTests):
    def test_create_user_without_role(self):
        with self.assertRaises(IntegrityError):
            User.objects.create(
                username="TestUser",
                role=None
            )
