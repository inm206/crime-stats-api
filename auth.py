import os
from functools import wraps
from flask import request, jsonify
from itsdangerous import (TimedJSONWebSignatureSerializer as Serializer)

SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-only-not-a-secret')


def authenticate_by_token_admin(token):
    if token is None:
        return False
    s = Serializer(SECRET_KEY)
    try:
        username = s.loads(token.encode())
        if username == 'admin':
            return True
    except:
        return False

    return False


def authenticate_by_token(token):
    if token is None:
        return False
    s = Serializer(SECRET_KEY)
    try:
        username = s.loads(token.encode())
        if username == 'guest' or username == 'admin':
            return True
    except:
        return False

    return False


def admin_required(f, message="You are not authorized"):
    @wraps(f)
    def decorated_function(*args, **kwargs):

        token = request.headers.get("AUTH_TOKEN")
        if not authenticate_by_token_admin(token):
            return jsonify(message=message), 401
        return f(*args, **kwargs)
    return decorated_function


def login_required(f, message="You are not authorized"):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = request.headers.get("AUTH_TOKEN")
        if not authenticate_by_token(token):
            return jsonify(message=message), 401
        return f(*args, **kwargs)

    return decorated_function


