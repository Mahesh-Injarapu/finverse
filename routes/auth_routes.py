from functools import wraps

from authlib.integrations.base_client.errors import OAuthError
from flask import (
    Blueprint,
    current_app,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from extensions import oauth
from services.auth_service import (
    authenticate_user,
    find_or_create_google_user,
    get_user_by_id,
    register_user,
    update_user_preferences,
)
from services.backup_service import (
    create_database_backup,
    list_database_backups,
    restore_database_backup,
)


auth_bp = Blueprint("auth", __name__)


def login_required(function):
    """Require an authenticated session."""

    @wraps(function)
    def decorated_function(*args, **kwargs):
        if not session.get("user_id"):
            flash(
                "Please log in to access this page.",
                "warning",
            )

            return redirect(
                url_for(
                    "auth.login",
                    next=request.url,
                )
            )

        return function(*args, **kwargs)

    return decorated_function


def create_user_session(user: dict) -> None:
    """Create a consistent authenticated Flask session."""

    session.clear()

    session["user_id"] = user["id"]
    session["username"] = user["username"]
    session["full_name"] = user["full_name"]
    session["email"] = user.get("email", "")

    session["currency"] = user.get(
        "preferred_currency",
        "INR",
    )

    session["theme"] = user.get(
        "theme",
        "light",
    )

    session.permanent = True


def get_safe_next_page(default_endpoint: str) -> str:
    """Return a safe local redirect destination."""

    next_page = session.pop(
        "oauth_next_page",
        None,
    )

    if not next_page:
        next_page = request.args.get("next")

    if (
        next_page
        and next_page.startswith("/")
        and not next_page.startswith("//")
    ):
        return next_page

    return url_for(default_endpoint)


@auth_bp.before_app_request
def load_logged_in_user():
    """Load the authenticated user into Flask's g object."""

    user_id = session.get("user_id")

    if user_id is None:
        g.user = None
        return

    g.user = get_user_by_id(user_id)

    if g.user is None:
        session.clear()


@auth_bp.route(
    "/register",
    methods=["GET", "POST"],
)
def register():
    """Register a user with email and password."""

    if session.get("user_id"):
        return redirect(
            url_for("dashboard.dashboard")
        )

    if request.method == "POST":
        full_name = request.form.get(
            "full_name",
            "",
        )

        username = request.form.get(
            "username",
            "",
        )

        email = request.form.get(
            "email",
            "",
        )

        password = request.form.get(
            "password",
            "",
        )

        confirm_password = request.form.get(
            "confirm_password",
            "",
        )

        preferred_currency = request.form.get(
            "preferred_currency",
            "INR",
        )

        success, message, user = register_user(
            full_name,
            username,
            email,
            password,
            confirm_password,
            preferred_currency,
        )

        if success:
            flash(
                message,
                "success",
            )

            return redirect(
                url_for("auth.login")
            )

        flash(
            message,
            "danger",
        )

    return render_template(
        "register.html"
    )


@auth_bp.route(
    "/login",
    methods=["GET", "POST"],
)
def login():
    """Authenticate a local FinVerse account."""

    if session.get("user_id"):
        return redirect(
            url_for("dashboard.dashboard")
        )

    if request.method == "POST":
        username_or_email = request.form.get(
            "username_or_email",
            "",
        )

        password = request.form.get(
            "password",
            "",
        )

        success, message, user = authenticate_user(
            username_or_email,
            password,
        )

        if success and user:
            create_user_session(user)

            flash(
                f"Welcome back, {user['full_name']}!",
                "success",
            )

            next_page = request.form.get(
                "next"
            ) or request.args.get(
                "next"
            )

            if (
                next_page
                and next_page.startswith("/")
                and not next_page.startswith("//")
            ):
                return redirect(next_page)

            return redirect(
                url_for("dashboard.dashboard")
            )

        flash(
            message,
            "danger",
        )

    return render_template(
        "login.html"
    )


@auth_bp.route("/auth/google")
def google_login():
    """Redirect the user to Google's login and consent page."""

    if session.get("user_id"):
        return redirect(
            url_for("dashboard.dashboard")
        )

    google_client_id = current_app.config.get(
        "GOOGLE_CLIENT_ID"
    )

    google_client_secret = current_app.config.get(
        "GOOGLE_CLIENT_SECRET"
    )

    if not google_client_id or not google_client_secret:
        flash(
            "Google Sign-In is not configured yet.",
            "warning",
        )

        return redirect(
            url_for("auth.login")
        )

    next_page = request.args.get("next")

    if (
        next_page
        and next_page.startswith("/")
        and not next_page.startswith("//")
    ):
        session["oauth_next_page"] = next_page

    redirect_uri = current_app.config.get(
        "GOOGLE_REDIRECT_URI"
    )

    if not redirect_uri:
        redirect_uri = url_for(
            "auth.google_callback",
            _external=True,
        )

    current_app.logger.info(
        "Google OAuth redirect URI: %s",
        redirect_uri,
    )

    return oauth.google.authorize_redirect(
        redirect_uri
    )


@auth_bp.route("/auth/google/callback")
def google_callback():
    """Complete Google OpenID Connect authentication."""

    try:
        token = oauth.google.authorize_access_token()

        if not token:
            flash(
                "Google did not return an authentication token.",
                "danger",
            )

            return redirect(
                url_for("auth.login")
            )

        user_info = token.get("userinfo")

        if not user_info:
            user_info = oauth.google.userinfo(
                token=token
            )

        if not user_info:
            flash(
                "Google did not return your account information.",
                "danger",
            )

            return redirect(
                url_for("auth.login")
            )

        email = user_info.get("email")
        full_name = user_info.get("name")

        email_verified = bool(
            user_info.get(
                "email_verified",
                False,
            )
        )

        success, message, user = (
            find_or_create_google_user(
                full_name=full_name,
                email=email,
                email_verified=email_verified,
            )
        )

        if not success or not user:
            flash(
                message,
                "danger",
            )

            return redirect(
                url_for("auth.login")
            )

        create_user_session(user)

        flash(
            f"Welcome, {user['full_name']}! "
            "Google Sign-In was successful.",
            "success",
        )

        return redirect(
            get_safe_next_page(
                "dashboard.dashboard"
            )
        )

    except OAuthError as error:
        current_app.logger.exception(
            "Google OAuth provider error: %s",
            error,
        )

        error_description = getattr(
            error,
            "description",
            None,
        )

        flash(
            error_description
            or f"Google OAuth error: {str(error)}",
            "danger",
        )

        return redirect(
            url_for("auth.login")
        )

    except Exception as error:
        current_app.logger.exception(
            "Unexpected Google Sign-In error: %s",
            error,
        )

        flash(
            f"Google Sign-In failed: {str(error)}",
            "danger",
        )

        return redirect(
            url_for("auth.login")
        )


@auth_bp.route(
    "/logout",
    methods=["GET", "POST"],
)
def logout():
    """Log out the current user."""

    session.clear()

    flash(
        "You have been logged out safely.",
        "info",
    )

    return redirect(
        url_for("index")
    )


@auth_bp.route(
    "/profile",
    methods=["GET", "POST"],
)
@login_required
def profile():
    """View profile and manage preferences and backups."""

    user_id = session.get("user_id")

    if request.method == "POST":
        action = request.form.get("action")

        if action == "update_preferences":
            currency = request.form.get(
                "preferred_currency",
                "INR",
            )

            theme = request.form.get(
                "theme",
                "light",
            )

            updated = update_user_preferences(
                user_id,
                currency,
                theme,
            )

            if updated:
                session["currency"] = currency
                session["theme"] = theme

                flash(
                    "Profile preferences updated successfully!",
                    "success",
                )
            else:
                flash(
                    "Failed to update preferences.",
                    "danger",
                )

        return redirect(
            url_for("auth.profile")
        )

    backups = list_database_backups()

    user_info = get_user_by_id(
        user_id
    )

    return render_template(
        "profile.html",
        user=user_info,
        backups=backups,
    )


@auth_bp.route(
    "/backup/create",
    methods=["POST"],
)
@login_required
def backup_create():
    """Create a manual database backup."""

    success, message, _ = create_database_backup()

    flash(
        message,
        "success" if success else "danger",
    )

    return redirect(
        url_for("auth.profile")
    )


@auth_bp.route(
    "/backup/restore",
    methods=["POST"],
)
@login_required
def backup_restore():
    """Restore the selected database backup."""

    filename = request.form.get(
        "filename"
    )

    if not filename:
        flash(
            "No backup file selected.",
            "danger",
        )

        return redirect(
            url_for("auth.profile")
        )

    success, message = restore_database_backup(
        filename
    )

    flash(
        message,
        "success" if success else "danger",
    )

    return redirect(
        url_for("auth.profile")
    )