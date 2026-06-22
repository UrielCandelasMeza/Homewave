"""Hash functions"""
import bcrypt


def hash_text(text: str):
    """Function to hash some text"""
    text_bytes = text.encode("utf-8")
    salt = bcrypt.gensalt()
    hashed_text = bcrypt.hashpw(text_bytes, salt)
    return hashed_text

def text_match(text: str, hashed_text: str):
    """Returns True if the text match with his hash"""
    text_encoded = text.encode("utf-8")
    hash_encoded = hashed_text.encode("utf-8")
    return bcrypt.checkpw(text_encoded, hash_encoded)


