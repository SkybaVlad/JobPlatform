from rest_framework import permissions

from User.models import User


def is_same_user(user1, user2):
    # pk will be compared
    if not isinstance(user1, User) and not isinstance(user2, User):
        raise TypeError('user1 and user2 must be type of User')
    return user1 == user2

class UserCanNotAccessOtherUsers(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.user == obj:
            return True
        return False