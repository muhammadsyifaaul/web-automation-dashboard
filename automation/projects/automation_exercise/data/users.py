"""
Test data for AutomationExercise.com.

NOTES:
- INVALID_USER  — wrong credentials, should trigger error message (bug check: message wording)
- EXISTING_EMAIL — an already-registered email to test duplicate-signup error (TC-05 bug)
- SEARCH_TERM    — product keyword for search test
"""

INVALID_USER = {
    "email": "notreal@example.com",
    "password": "wrongpassword123",
}

# A well-known pre-existing test account on automationexercise.com used in community test suites
EXISTING_EMAIL = "test@automationexercise.com"

SIGNUP_NAME  = "Test User Automation"

# Product search keywords
SEARCH_TERM_VALID   = "dress"      # Should return multiple results
SEARCH_TERM_INVALID = "xyznonexistentproduct999"  # Should return 0 results

# Newsletter
NEWSLETTER_EMAIL = "newsletter_test@example.com"
