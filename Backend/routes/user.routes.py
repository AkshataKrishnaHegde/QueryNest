from flask import Blueprint, request
from controllers.user_controller import (
    register_user,
    login_user,
    logout_user,
    get_logged_in_user_details,
    forgot_password,
    reset_password,
    change_password,
    update_user,
)
from middlewares.auth_middleware import is_logged_in
from middlewares.upload_middleware import upload_file

user_bp = Blueprint("user", __name__, url_prefix="/user")

# Routes
@user_bp.route("/register", methods=["POST"])
def register():
    return register_user(request)

@user_bp.route("/login", methods=["POST"])
def login():
    return login_user(request)

@user_bp.route("/logout", methods=["POST"])
def logout():
    return logout_user(request)

@user_bp.route("/me", methods=["GET"])
@is_logged_in
def me():
    return get_logged_in_user_details(request)

@user_bp.route("/reset", methods=["POST"])
def reset_request():
    return forgot_password(request)

@user_bp.route("/reset/<reset_token>", methods=["POST"])
def reset(reset_token):
    return reset_password(request, reset_token)

@user_bp.route("/change-password", methods=["POST"])
@is_logged_in
def change_pwd():
    return change_password(request)

@user_bp.route("/update/<id>", methods=["PUT"])
@is_logged_in
def update(id):
    file = upload_file(request, "avatar")  # like multer.single("avatar")
    return update_user(request, id, file)
