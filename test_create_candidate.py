import time

from pages.candidate_page import CandidatePage


def test_create_candidate(logged_in_driver):
    candidates = CandidatePage(logged_in_driver)
    suffix = str(int(time.time()))
    candidates.create_candidate(
        first_name="Auto",
        last_name=f"Test{suffix}",
        email=f"candidate_{suffix}@example.com",
    )
    assert candidates.is_create_successful()
