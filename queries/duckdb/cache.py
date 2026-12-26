
from functools import lru_cache, wraps
from flask import session

version = dict()
caches = list()

@lru_cache(maxsize=8)
def load(db, user_id, version):
    cursor  = db.con.cursor()
    sql = "SELECT * FROM watch_history WHERE user_id = ?"
    params = [user_id]
    return cursor.execute(sql, params).df()

def load_history(db, user_id):
    """
    Saves df cache
    """
    current_version = version.get(user_id, 0)
    return load(db, user_id, current_version)

def user_cache(func):

    @lru_cache(maxsize=64)
    def cached(user_id, version, *args):
        return func(*args)

    # Store the reference
    caches.append(cached)

    # return and save cache
    def wrapper(*args):
        user_id = session["user_info"][-1]
        current_version = version.get(user_id, 0)
        return cached(user_id, current_version, *args)

    return wrapper

def update_cache(user_id):
    """
    Creates and updates user id cache
    """
    version[user_id] = caches.get(user_id, 0) + 1

    for c in [load, *caches]:
         c.cache_clear()