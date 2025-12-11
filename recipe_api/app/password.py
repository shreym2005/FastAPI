from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["sha256_crypt"], deprecated="auto")


def hash_pwd(password: str) -> str:
    password = password.encode("utf-8")
    if len(password) > 72:
        password = password[:72]
    return pwd_context.hash(password)
def verify_pwd(plain_password: str, hashed: str) -> bool:
    plain_password = plain_password.encode("utf-8")
    if len(plain_password) > 72:
        plain_password = plain_password[:72]
    return pwd_context.verify(plain_password, hashed)
