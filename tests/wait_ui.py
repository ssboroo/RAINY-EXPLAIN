def until(page, condition, timeout=45000):
    # Playwright wait_for_function uses eval, which our offline CSP disables.
    import time
    limit=time.monotonic()+timeout/1000
    while time.monotonic()<limit:
        if page.evaluate('()=>Boolean('+condition+')'):return
        page.wait_for_timeout(150)
    raise AssertionError((condition,page.locator('#note').inner_text(),page.locator('#message').inner_text()))
