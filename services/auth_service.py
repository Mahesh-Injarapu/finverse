import re
import secrets

from werkzeug.security import check_password_hash, generate_password_hash

from database.database import execute_query, fetch_one
from models.user import User


def validate_password_strength(password: str) -> tuple[bool, str]:
    """Validate password against complexity requirements."""

    if len(password) < 8:
        return False, "Password must be at least 8 characters long."

    if not re.search(r"[A-Z]", password):
        return False, "Password must contain at least one uppercase letter."

    if not re.search(r"[a-z]", password):
        return False, "Password must contain at least one lowercase letter."

    if not re.search(r"[0-9]", password):
        return False, "Password must contain at least one number."

    if not re.search(
        r"""[!@#$%^&*()_+\-=\[\]{};:'",.<>/?\\|~`]""",
        password,
    ):
        return False, "Password must contain at least one special character."

    return True, ""


def validate_registration_input(
    full_name: str,
    username: str,
    email: str,
    password: str,
    confirm_password: str,
) -> tuple[bool, str]:
    """Validate user registration inputs."""

    if not full_name or len(full_name.strip()) < 2:
        return False, "Full name must be at least 2 characters long."

    username = username.strip() if username else ""

    if not username or not re.match(
        r"^[a-zA-Z0-9_]{3,30}$",
        username,
    ):
        return (
            False,
            "Username must be 3-30 characters long and contain only "
            "letters, numbers, and underscores.",
        )

    email = email.strip() if email else ""

    email_regex = (
        r"^[a-zA-Z0-9._%+-]+@"
        r"[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    )

    if not email or not re.match(email_regex, email):
        return False, "Please enter a valid email address."

    if password != confirm_password:
        return False, "Passwords do not match."

    is_valid_password, password_error = validate_password_strength(
        password
    )

    if not is_valid_password:
        return False, password_error

    return True, ""


def register_user(
    full_name: str,
    username: str,
    email: str,
    password: str,
    confirm_password: str,
    preferred_currency: str = "INR",
    theme: str = "dark",
    db_path=None,
) -> tuple[bool, str, dict | None]:
    """Register a new user in the system."""

    is_valid, error_message = validate_registration_input(
        full_name,
        username,
        email,
        password,
        confirm_password,
    )

    if not is_valid:
        return False, error_message, None

    full_name = full_name.strip()
    username = username.strip()
    email = email.strip().lower()

    existing_user = fetch_one(
        """
        SELECT id
        FROM users
        WHERE LOWER(username) = LOWER(?)
           OR LOWER(email) = LOWER(?)
        """,
        (username, email),
        db_path=db_path,
    )

    if existing_user:
        return (
            False,
            "Username or email is already registered.",
            None,
        )

    password_hash = generate_password_hash(
        password,
        method="pbkdf2:sha256",
    )

    query = """
        INSERT INTO users (
            full_name,
            username,
            email,
            password_hash,
            preferred_currency,
            theme
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """

    user_id, _ = execute_query(
        query,
        (
            full_name,
            username,
            email,
            password_hash,
            preferred_currency,
            theme,
        ),
        db_path=db_path,
    )

    user_data = fetch_one(
        "SELECT * FROM users WHERE id = ?",
        (user_id,),
        db_path=db_path,
    )

    if not user_data:
        return (
            False,
            "Registration failed. Please try again.",
            None,
        )

    user_object = User.from_dict(user_data)

    return (
        True,
        "Registration successful! You can now log in.",
        user_object.to_dict(),
    )


def log_login_attempt(
    username_or_email: str,
    success: bool,
    db_path=None,
) -> None:
    """Log a login attempt for security tracking."""

    execute_query(
        """
        INSERT INTO login_attempts (
            username_or_email,
            success
        )
        VALUES (?, ?)
        """,
        (
            username_or_email,
            1 if success else 0,
        ),
        db_path=db_path,
    )


def authenticate_user(
    username_or_email: str,
    password: str,
    db_path=None,
) -> tuple[bool, str, dict | None]:
    """Authenticate a user with username/email and password."""

    if not username_or_email or not password:
        return (
            False,
            "Username/email and password are required.",
            None,
        )

    identifier = username_or_email.strip().lower()

    user_data = fetch_one(
        """
        SELECT *
        FROM users
        WHERE LOWER(username) = ?
           OR LOWER(email) = ?
        """,
        (
            identifier,
            identifier,
        ),
        db_path=db_path,
    )

    if not user_data:
        log_login_attempt(
            username_or_email,
            False,
            db_path=db_path,
        )

        return (
            False,
            "Invalid username/email or password.",
            None,
        )

    password_hash = user_data.get("password_hash")

    if not password_hash or not check_password_hash(
        password_hash,
        password,
    ):
        log_login_attempt(
            username_or_email,
            False,
            db_path=db_path,
        )

        return (
            False,
            "Invalid username/email or password.",
            None,
        )

    log_login_attempt(
        username_or_email,
        True,
        db_path=db_path,
    )

    user_object = User.from_dict(user_data)

    return (
        True,
        "Login successful!",
        user_object.to_dict(),
    )


def get_user_by_id(
    user_id: int,
    db_path=None,
) -> dict | None:
    """Retrieve user details by ID."""

    row = fetch_one(
        "SELECT * FROM users WHERE id = ?",
        (user_id,),
        db_path=db_path,
    )

    if not row:
        return None

    user_object = User.from_dict(row)
    return user_object.to_dict()


def update_user_preferences(
    user_id: int,
    preferred_currency: str,
    theme: str,
    db_path=None,
) -> bool:
    """Update user currency and theme preferences."""

    _, affected_rows = execute_query(
        """
        UPDATE users
        SET preferred_currency = ?,
            theme = ?,
            updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
        """,
        (
            preferred_currency,
            theme,
            user_id,
        ),
        db_path=db_path,
    )

    return affected_rows > 0


def _create_unique_google_username(
    email: str,
    db_path=None,
) -> str:
    """Create a unique username from a Google email address."""

    email_prefix = email.split("@", 1)[0].lower()

    base_username = re.sub(
        r"[^a-z0-9_]",
        "_",
        email_prefix,
    ).strip("_")

    if len(base_username) < 3:
        base_username = f"user_{base_username}"

    base_username = base_username[:24]

    candidate = base_username
    counter = 1

    while fetch_one(
        """
        SELECT id
        FROM users
        WHERE LOWER(username) = LOWER(?)
        """,
        (candidate,),
        db_path=db_path,
    ):
        suffix = str(counter)

        candidate = (
            f"{base_username[:30 - len(suffix)]}"
            f"{suffix}"
        )

        counter += 1

    return candidate


def find_or_create_google_user(
    full_name: str,
    email: str,
    email_verified: bool,
    db_path=None,
) -> tuple[bool, str, dict | None]:
    """Find an existing user or create a Google-authenticated user."""

    full_name = (full_name or "").strip()
    email = (email or "").strip().lower()

    if not email:
        return (
            False,
            "Google did not provide an email address.",
            None,
        )

    if not email_verified:
        return (
            False,
            "Your Google email address is not verified.",
            None,
        )

    if len(full_name) < 2:
        full_name = (
            email.split("@", 1)[0]
            .replace(".", " ")
            .replace("_", " ")
            .title()
        )

    existing_user = fetch_one(
        """
        SELECT *
        FROM users
        WHERE LOWER(email) = ?
        """,
        (email,),
        db_path=db_path,
    )

    if existing_user:
        user_object = User.from_dict(existing_user)

        return (
            True,
            "Google sign-in successful.",
            user_object.to_dict(),
        )

    username = _create_unique_google_username(
        email,
        db_path=db_path,
    )

    random_password = secrets.token_urlsafe(64)

    password_hash = generate_password_hash(
        random_password,
        method="pbkdf2:sha256",
    )

    query = """
        INSERT INTO users (
            full_name,
            username,
            email,
            password_hash,
            preferred_currency,
            theme
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """

    user_id, _ = execute_query(
        query,
        (
            full_name,
            username,
            email,
            password_hash,
            "INR",
            "light",
        ),
        db_path=db_path,
    )

    created_user = fetch_one(
        "SELECT * FROM users WHERE id = ?",
        (user_id,),
        db_path=db_path,
    )

    if not created_user:
        return (
            False,
            "Unable to create your FinVerse account.",
            None,
        )

    user_object = User.from_dict(created_user)

    return (
        True,
        "Your FinVerse account was created with Google.",
        user_object.to_dict(),
    )