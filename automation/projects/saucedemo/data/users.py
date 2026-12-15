"""
SauceDemo user accounts.

standard_user       — normal, everything works
locked_out_user     — BUG: blocked at login (intentional)
problem_user        — BUG: broken images, wrong form values on checkout
performance_glitch_user — BUG: 5-second delay on login
"""

STANDARD_USER = {
    "username": "standard_user",
    "password": "secret_sauce",
}

LOCKED_OUT_USER = {
    "username": "locked_out_user",
    "password": "secret_sauce",
}

PROBLEM_USER = {
    "username": "problem_user",
    "password": "secret_sauce",
}

PERFORMANCE_GLITCH_USER = {
    "username": "performance_glitch_user",
    "password": "secret_sauce",
}

PASSWORD = "secret_sauce"
