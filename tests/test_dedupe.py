from jobfeed.feed import dedupe, load, normalize_city

def job(**changes):
    base = {"company": "Acme Labs", "title": "Data Analyst", "city": "Pune", "url": "https://jobs.example.com/1"}
    return dict(base, **changes)

def test_real_data_drops_exactly_the_25_tracking_copies():
    jobs = load()
    dropped = {j["id"] for j in jobs} - {j["id"] for j in dedupe(jobs)}
    assert sorted(dropped) == [f"J{n}" for n in range(301, 326)]

def test_same_company_title_city_but_different_post_is_kept():
    # like J001 and J271 in data/jobs.json: same company, title and city, different jobs
    assert len(dedupe([job(), job(url="https://jobs.example.com/271")])) == 2

def test_different_roles_sharing_one_careers_page_url_are_kept():
    careers = "https://acme.example.com/careers"
    assert len(dedupe([job(url=careers), job(title="Backend Engineer", url=careers)])) == 2

def test_same_post_with_spacing_alias_and_url_noise_is_dropped():
    a = job(city="Bangalore")
    b = job(company=" acme  labs ", city="bengaluru", url="HTTPS://JOBS.EXAMPLE.COM/1/?utm_medium=x&fbclid=abc")
    assert len(dedupe([a, b])) == 1

def test_posts_without_url_fall_back_to_company_title_city():
    assert len(dedupe([job(url=None), job(title="DATA ANALYST", url=None)])) == 1

def test_normalize_city_collapses_extra_spaces():
    assert normalize_city("  navi   mumbai ") == "Mumbai"
