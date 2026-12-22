import re
import bcrypt

class PasswordHelper:

    """
    Contains functions for managing password
    """

    def __init__(self, db):

        """
        Constructor for the password helper.
        """

        self.con = db.con

    # https://stackoverflow.com/questions/74932694/checking-password-validation-in-python
    # Checks the composition of the password
    # The password must be at least 8 characters and should include a combination of numbers, letters and special characters (!$@%).
    def check_password_safety(self, password):
        """
        Checks the composition of the password given the requirement

        /requirement/
        (The password must be at least 8 characters and should include a combination of numbers,
        letters and special characters (!$@%))
        """

        if len(password) >= 8 and re.search(r"\d", password) and re.search(r"[A-Za-z]", password) and re.search(r"[!$@%]", password):
            return True
        else:
            return False

    def hash_password(self, password):
        """
        :return: Hashed password
        """
        return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

    def check_password(self, plain_text_password, hashed_password):
        """
        Checks the stored hashed password with the user input password
        :return: True or False
        """
        password_byte = plain_text_password.encode('utf-8')
        hashed_password = hashed_password.encode('utf-8')

        return bcrypt.checkpw(password_byte, hashed_password)

    def change_password(self, userID, new_password):
        """
        Updates the user password in the database (hashed)

        :param new_password: new password to hash
        :result: hashed new password
        """
        hashed = self.hash_password(new_password)
        query = f"""
            UPDATE users
            SET hashed_password = %s
            WHERE userID = %s
        """
        self.cursor.execute(query, (hashed, userID))
        self.db.commit()
        print("changed the password successfully")
        return hashed

    def check_email_validity(self, email):
        """
        Checks the validity of the input email

        Inspired from:
        https://www.geeksforgeeks.org/python/check-if-email-address-valid-or-not-in-python/
        """
        regex = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,7}"

        if re.fullmatch(regex, email):
            return True
        return False