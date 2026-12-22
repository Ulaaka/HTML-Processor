from django.template.loader import render_to_string
from django.core.mail import EmailMessage
from decouple import config
import random, re
from flask import session
from queries.db_queries_duckdb import QueryProcessorDuck
from queries.query_connection import db

def create_id_name(page_name):
    """
    Creates id names given the page name
    """
    visual_types = [
        "date_range",
        "dropdown",
        "graph",
        "slider",
        "scroll",
        "download_button",
        "download",
        "blocks",
        "table",
        "search",
        "accordion",
    ]
    return {i: f"i_{page_name}_{i}" for i in visual_types}

def get_query():
    user_info = session.get("user_info")
    return QueryProcessorDuck(db, user_info[2])

def check_email_validity(email):
    """
    Checks the validity of the input email

    Inspired from:
    https://www.geeksforgeeks.org/python/check-if-email-address-valid-or-not-in-python/
    """
    regex = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,7}"

    if re.fullmatch(regex, email):
        return True
    return False

def check_password_safety(password):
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



# Sends random digits for verification
def generate_random_digits(digits_size):
    """
    Generates random digits for user authentication for two factor verification
    :param digits_size: the size of confirmation code
    :return: random confirmation code as a string
    """
    digits_string = ''
    for i in range(digits_size):
        number = random.randint(0, 9)
        digits_string+=str(number)

    return digits_string

# need to adjust after creating the user table
def send_reset_digits(digits_size, user_email):
    """
    Sends random confirmation code of dynamic size to the user's registered email
    Inspired from:
    https://sendlayer.com/blog/how-to-send-email-with-django/

    :param digits_size: the number of digits to send
    :return: the sent random code
    """
    try:

        number = generate_random_digits(digits_size)
        subject = "Reset Password"
        html_message = render_to_string('reset_form.html', {
            'user_email': user_email,
            'site_name': 'Youtube Watch History Analyser',
            'number': number
        })

        email = EmailMessage(
            subject=subject,
            body=html_message,
            from_email=config('EMAIL_HOST_USER'),
            to=[user_email]
        )
        email.content_subtype = 'html'
        email.send()
        return number
    except Exception as e:
        print(e)
        return None