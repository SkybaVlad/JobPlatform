from django.db import IntegrityError
from django.test import TestCase
from User.models import User
from tests.mixins import CreateCandidateMixin, CreateRecruiterMixin

class UserModelTests(CreateCandidateMixin, CreateRecruiterMixin , TestCase):
    pass

class UserModelCRUDTests(UserModelTests):

    @classmethod
    def setUpTestData(cls):
        cls.candidate = cls.create_candidate_for_test()
        cls.recruiter = cls.create_recruiter_for_test()

    def test_create_candidate(self):
        self.assertTrue(User.objects.filter(username=self.candidate.username).exists())

    def test_create_recruiter(self):
        self.assertTrue(User.objects.filter(username=self.recruiter.username).exists())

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
